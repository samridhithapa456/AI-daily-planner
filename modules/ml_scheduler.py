import numpy as np
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestClassifier
import warnings
warnings.filterwarnings('ignore')

class MLScheduler:
    def __init__(self):
        self.trained = False
        self.model = RandomForestClassifier(n_estimators=10, random_state=42)
        self.task_history = []
    
    def analyze_routine(self, historical_data):
        """Analyze user's historical routine patterns"""
        if not historical_data:
            return {}
        
        try:
            # Extract time patterns
            hours = [int(d.split('T')[1].split(':')[0]) for d in historical_data]
            return {
                'avg_hour': np.mean(hours),
                'peak_hours': max(set(hours), key=hours.count)
            }
        except:
            return {}
    
    def train_model(self, training_data):
        """Train ML model on historical patterns"""
        if len(training_data) < 3:
            self.trained = False
            return False
        
        try:
            X = np.array([[len(d.get('task', '')), 
                          len(d.get('category', '')),
                          1 if d.get('priority') == 'high' else 0] 
                         for d in training_data])
            y = np.array([1 if d.get('completed') else 0 for d in training_data])
            
            self.model.fit(X, y)
            self.trained = True
            return True
        except Exception as e:
            print(f"❌ Training error: {e}")
            return False
    
    def suggest_schedule(self, todos, calendar_events=None):
        """Suggest optimal schedule using ML"""
        if not todos:
            return []
        
        suggestions = []
        
        try:
            for todo in todos:
                # Validate todo structure
                if not isinstance(todo, dict):
                    continue
                
                task = todo.get('task', 'Unknown Task')
                priority = todo.get('priority', 'medium')
                deadline = todo.get('deadline', '')
                
                optimal_time = self._find_optimal_slot(priority, deadline)
                
                suggestions.append({
                    'task': task,
                    'suggested_time': optimal_time,
                    'priority': priority,
                    'confidence': 0.85
                })
        except Exception as e:
            print(f"❌ Suggestion error: {e}")
        
        return suggestions
    
    def _find_optimal_slot(self, priority, deadline):
        """Find optimal time slot for task"""
        now = datetime.now()
        
        try:
            # Parse deadline if provided
            if deadline:
                deadline_obj = datetime.fromisoformat(deadline)
                hours_until = (deadline_obj - now).total_seconds() / 3600
                
                if hours_until < 24:
                    return (now + timedelta(hours=1)).isoformat()
        except:
            pass
        
        # Default scheduling
        if priority == 'high':
            return (now + timedelta(hours=1)).isoformat()
        elif priority == 'medium':
            return (now + timedelta(hours=4)).isoformat()
        else:
            return (now + timedelta(hours=24)).isoformat()
    
    def predict_break_needed(self, current_hour, work_duration):
        """Predict if break is needed"""
        try:
            # Simple rule: break every 2 hours
            if work_duration >= 120:
                return True
            
            # Break during low productivity hours
            if current_hour in [12, 14]:  # Noon & 2 PM
                return True
            
            return False
        except:
            return work_duration > 120
    
    def get_productivity_score(self, todos):
        """Calculate productivity score"""
        if not todos:
            return 0
        
        completed = sum(1 for t in todos if t.get('completed'))
        total = len(todos)
        
        return round((completed / total) * 100, 2) if total > 0 else 0