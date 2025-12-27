class DataAnalyzer:
    def __init__(self):
        pass
    
    def analyze_productivity(self, todos):
        """Analyze productivity patterns"""
        completed = sum(1 for t in todos if t.get('completed'))
        total = len(todos)
        return {'completed': completed, 'total': total}
    
    def get_insights(self, data):
        """Get productivity insights"""
        return "Keep up the good work!"