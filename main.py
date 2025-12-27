from modules.calendar_manager import CalendarManager
from modules.todo_manager import TodoManager
from modules.ml_scheduler import MLScheduler
from modules.notification_system import NotificationSystem
import config
import os
import json
import time
from datetime import datetime

def initialize_app():
    """Initialize all modules"""
    os.makedirs(config.DATA_DIR, exist_ok=True)
    
    calendar = CalendarManager(config.SCHEDULE_FILE)
    todos = TodoManager(config.ROUTINES_FILE)
    ml_scheduler = MLScheduler()
    notifications = NotificationSystem(config.USER_NAME, config.NOTIFICATION_INTERVAL)
    
    return {
        'calendar': calendar,
        'todos': todos,
        'ml_scheduler': ml_scheduler,
        'notifications': notifications
    }

def display_menu():
    """Display main menu"""
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print("\n" + "="*50)
    print(f"⏰ {current_time}")
    print("="*50)
    print("🎯 AI DAILY PLANNER MENU")
    print("="*50)
    print("1. ➕ Add New Todo")
    print("2. 📋 View All Todos")
    print("3. ✅ Mark Todo Completed")
    print("4. 📅 Add Calendar Event")
    print("5. 📊 View Today's Schedule")
    print("6. 💡 Get AI Suggestions")
    print("7. 📈 View Productivity Score")
    print("8. ⏰ Check Break Needed")
    print("9. 🔔 View Notifications")
    print("10. 📤 Send Notification")
    print("11. ❌ Exit")
    print("="*50)
    return input("Choose option (1-11): ")

def add_todo(modules):
    """Add new todo"""
    print("\n📝 ADD NEW TODO")
    task = input("Enter task name: ")
    category = input("Enter category (Work/Personal/Health): ")
    deadline = input("Enter deadline (YYYY-MM-DD): ")
    priority = input("Enter priority (high/medium/low): ").lower()
    
    if priority not in ['high', 'medium', 'low']:
        priority = 'medium'
    
    todo = modules['todos'].add_todo(task, category, deadline, priority)
    print(f"✅ Todo added: {todo['task']}")
    
    # Send notification for new todo
    modules['notifications'].send_notification(
        "New Todo Added",
        f"Task: {task} (Priority: {priority})"
    )

def view_todos(modules):
    """View all pending todos"""
    print("\n📋 YOUR TODOS")
    todos = modules['todos'].get_pending_todos()
    
    if not todos:
        print("No pending todos!")
        return
    
    for idx, todo in enumerate(todos, 1):
        status = "✅" if todo['completed'] else "⏳"
        print(f"{idx}. {status} {todo['task']} | Priority: {todo['priority']} | Deadline: {todo['deadline']}")

def mark_completed(modules):
    """Mark todo as completed"""
    print("\n✅ MARK TODO COMPLETED")
    view_todos(modules)
    
    try:
        todo_id = int(input("Enter todo ID to mark completed: "))
        modules['todos'].mark_completed(todo_id)
        print("✅ Todo marked as completed!")
        
        # Send notification
        modules['notifications'].send_notification(
            "Task Completed",
            f"You completed task #{todo_id}! Great job!"
        )
    except:
        print("❌ Invalid input!")

def add_event(modules):
    """Add calendar event"""
    print("\n📅 ADD CALENDAR EVENT")
    title = input("Enter event title: ")
    start_time = input("Enter start time (YYYY-MM-DD HH:MM): ")
    end_time = input("Enter end time (YYYY-MM-DD HH:MM): ")
    priority = input("Enter priority (high/medium/low): ").lower()
    
    event = modules['calendar'].add_event(title, start_time, end_time, priority)
    print(f"✅ Event added: {event['title']}")
    
    # Send notification
    modules['notifications'].send_notification(
        "Event Scheduled",
        f"Event: {title} at {start_time}"
    )

def view_schedule(modules):
    """View today's schedule"""
    print("\n📊 TODAY'S SCHEDULE")
    current_date = datetime.now().strftime("%Y-%m-%d")
    print(f"📅 Date: {current_date}")
    
    events = modules['calendar'].get_events_today()
    
    if not events:
        print("No events scheduled for today!")
        return
    
    for event in events:
        print(f"📌 {event['title']} | {event['start_time']} to {event['end_time']}")

def get_suggestions(modules):
    """Get AI schedule suggestions"""
    print("\n💡 AI SUGGESTIONS")
    current_hour = datetime.now().hour
    print(f"⏰ Current Hour: {current_hour}:00")
    
    pending = modules['todos'].get_pending_todos()
    suggestions = modules['ml_scheduler'].suggest_schedule(pending, [])
    
    if not suggestions:
        print("No suggestions available!")
        return
    
    for idx, suggestion in enumerate(suggestions, 1):
        print(f"{idx}. Task: {suggestion['task']}")
        print(f"   ⏰ Suggested Time: {suggestion['suggested_time']}")
        print(f"   🎯 Priority: {suggestion['priority']}")
        print(f"   📊 Confidence: {suggestion['confidence']*100}%\n")

def view_productivity(modules):
    """View productivity score"""
    print("\n📈 PRODUCTIVITY SCORE")
    todos = modules['todos'].todos
    score = modules['ml_scheduler'].get_productivity_score(todos)
    print(f"Your productivity score: {score}%")
    
    if score >= 80:
        print("🌟 Excellent! Keep up the great work!")
    elif score >= 60:
        print("👍 Good progress! You're doing well.")
    else:
        print("💪 Keep going! You can improve your productivity.")

def check_break(modules):
    """Check if break is needed"""
    print("\n⏰ BREAK CHECK")
    current_hour = datetime.now().hour
    
    print(f"Current Hour: {current_hour}:00")
    auto_check = input("Use current time? (yes/no): ").lower()
    
    if auto_check == 'no':
        current_hour = int(input("Enter hour (0-23): "))
    
    work_duration = int(input("Enter work duration (minutes): "))
    
    needs_break = modules['ml_scheduler'].predict_break_needed(current_hour, work_duration)
    
    if needs_break:
        print("✅ You need a break! Namaste Samridhi, ab tumhe 30 min break lena chahiye!")
        modules['notifications'].suggest_break()
    else:
        print("❌ You don't need a break yet. Keep working!")

def view_notifications(modules):
    """View all notifications sent"""
    print("\n🔔 NOTIFICATION HISTORY")
    print("="*50)
    
    # Get notifications directly from notification_log
    notifications = modules['notifications'].notification_log
    
    if not notifications:
        print("No notifications sent yet!")
        print("="*50)
        return
    
    print(f"Total notifications: {len(notifications)}")
    print("="*50 + "\n")
    
    for idx, notif in enumerate(notifications, 1):
        print(f"{idx}. 📬 {notif['title']}")
        print(f"   💬 Message: {notif['message']}")
        print(f"   ⏰ Time: {notif['time']}")
        print()
    
    print("="*50)

def send_notification(modules):
    """Send custom notification"""
    print("\n📤 SEND NOTIFICATION")
    current_time = datetime.now().strftime("%H:%M:%S")
    print(f"⏰ Current Time: {current_time}")
    
    title = input("Enter notification title: ")
    message = input("Enter notification message: ")
    
    modules['notifications'].send_notification(title, message)
    print("✅ Notification sent!")

def main():
    """Main application with menu"""
    modules = initialize_app()
    
    current_date = datetime.now().strftime("%Y-%m-%d")
    print("\n" + "="*50)
    print("🎉 Welcome to AI Daily Planner!")
    print(f"👤 User: {config.USER_NAME}")
    print(f"📅 Today's Date: {current_date}")
    print("="*50)
    
    while True:
        choice = display_menu()
        
        if choice == '1':
            add_todo(modules)
        elif choice == '2':
            view_todos(modules)
        elif choice == '3':
            mark_completed(modules)
        elif choice == '4':
            add_event(modules)
        elif choice == '5':
            view_schedule(modules)
        elif choice == '6':
            get_suggestions(modules)
        elif choice == '7':
            view_productivity(modules)
        elif choice == '8':
            check_break(modules)
        elif choice == '9':
            view_notifications(modules)
        elif choice == '10':
            send_notification(modules)
        elif choice == '11':
            print("\n❌ Exiting... Goodbye!")
            break
        else:
            print("❌ Invalid choice! Please try again.")

if __name__ == "__main__":
    main()