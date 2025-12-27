from datetime import datetime
import json
import os

class TodoManager:
    def __init__(self, routines_file):
        self.routines_file = routines_file
        self.todos = self.load_todos()
    
    def load_todos(self):
        try:
            if os.path.exists(self.routines_file):
                with open(self.routines_file, 'r') as f:
                    return json.load(f)
        except:
            pass
        return []
    
    def add_todo(self, task, category, deadline, priority='medium'):
        todo = {
            'id': len(self.todos) + 1,
            'task': task,
            'category': category,
            'deadline': deadline,
            'priority': priority,
            'completed': False,
            'created_at': datetime.now().isoformat()
        }
        self.todos.append(todo)
        self.save_todos()
        return todo
    
    def mark_completed(self, todo_id):
        for todo in self.todos:
            if todo['id'] == todo_id:
                todo['completed'] = True
        self.save_todos()
    
    def get_pending_todos(self):
        return [t for t in self.todos if not t['completed']]
    
    def save_todos(self):
        with open(self.routines_file, 'w') as f:
            json.dump(self.todos, f, indent=2)