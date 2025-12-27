import threading
from datetime import datetime, timedelta

class NotificationSystem:
    def __init__(self, user_name, interval_minutes=30):
        self.user_name = user_name
        self.interval = interval_minutes * 60
        self.running = False
        self.notification_log = []  # Initialize the log
    
    def send_notification(self, title, message):
        """Send system notification to user"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Log notification
        self.notification_log.append({
            'title': title,
            'message': message,
            'time': timestamp
        })
        
        # Display in console
        print(f"\n" + "="*50)
        print(f"📬 NOTIFICATION [{timestamp}]")
        print("="*50)
        print(f"📌 Title: {title}")
        print(f"💬 Message: {message}")
        print("="*50 + "\n")
    
    def suggest_break(self):
        """Send personalized break suggestion"""
        message = f"Namaste {self.user_name}, ab tumhe 30 min break lena chahiye!"
        self.send_notification("🕐 Break Time", message)
    
    def task_reminder(self, task_name, deadline):
        """Remind about upcoming task"""
        message = f"{task_name} ka deadline {deadline} hai"
        self.send_notification("⏰ Task Reminder", message)
    
    def start_notifications(self, ml_scheduler, work_start=9, work_end=18):
        """Start periodic notification system"""
        self.running = True
        print("✅ Notifications started!")
    
    def stop_notifications(self):
        self.running = False
    
    def get_notification_count(self):
        """Get total notifications sent"""
        return len(self.notification_log)
    
    def get_notifications(self):
        """Get all notifications"""
        return self.notification_log