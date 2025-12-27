from datetime import datetime, timedelta
import json
import os

class CalendarManager:
    def __init__(self, schedule_file):
        self.schedule_file = schedule_file
        self.events = self.load_schedule()
    
    def load_schedule(self):
        try:
            if os.path.exists(self.schedule_file):
                with open(self.schedule_file, 'r') as f:
                    return json.load(f)
        except:
            pass
        return []
    
    def add_event(self, title, start_time, end_time, priority='medium'):
        event = {
            'id': len(self.events) + 1,
            'title': title,
            'start_time': start_time,
            'end_time': end_time,
            'priority': priority,
            'created_date': datetime.now().isoformat()
        }
        self.events.append(event)
        self.save_schedule()
        return event
    
    def get_events_today(self):
        today = str(datetime.now().date())
        return [e for e in self.events if e['start_time'].startswith(today)]
    
    def save_schedule(self):
        with open(self.schedule_file, 'w') as f:
            json.dump(self.events, f, indent=2)