from flask import Flask, render_template, request, jsonify
from modules.calendar_manager import CalendarManager
from modules.todo_manager import TodoManager
from modules.ml_scheduler import MLScheduler
from modules.notification_system import NotificationSystem
import config
import os
from datetime import datetime

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Initialize modules and data directory
os.makedirs(config.DATA_DIR, exist_ok=True)

calendar = CalendarManager(config.SCHEDULE_FILE)
todos = TodoManager(config.ROUTINES_FILE)
ml_scheduler = MLScheduler()
notifications = NotificationSystem(config.USER_NAME)

modules = {
    'calendar': calendar,
    'todos': todos,
    'ml_scheduler': ml_scheduler,
    'notifications': notifications
}

def choose_template(base_name):
    t1 = os.path.join(app.template_folder or "templates", base_name + ".html")
    t2 = os.path.join(app.template_folder or "templates", "calendar.html")  # Fixed: was "calender.html"
    if os.path.exists(t1):
        return base_name + ".html"
    if os.path.exists(t2):
        return "calendar.html"  # Fixed: was "calender.html"
    return base_name + ".html"

@app.route('/')
def index():
    pending_todos = todos.get_pending_todos()
    total_todos = len(todos.todos)
    completed = sum(1 for t in todos.todos if t.get('completed'))
    score = ml_scheduler.get_productivity_score(todos.todos)
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return render_template('dashboard.html',
                           user_name=getattr(config, 'USER_NAME', 'User'),
                           pending_todos=len(pending_todos),
                           total_todos=total_todos,
                           completed=completed,
                           score=score,
                           current_time=current_time)

@app.route('/todos')
def view_todos():
    all_todos = todos.todos
    pending = todos.get_pending_todos()
    return render_template('todos.html', todos=all_todos, pending_count=len(pending))

@app.route('/api/add-todo', methods=['POST'])
def add_todo_api():
    data = request.get_json() or {}
    task = data.get('task') or data.get('title') or 'Untitled Task'
    category = data.get('category', 'Personal')
    deadline = data.get('deadline', '')
    priority = (data.get('priority') or 'medium').lower()
    if priority not in ('high','medium','low'):
        priority = 'medium'
    todo = todos.add_todo(task, category, deadline, priority)
    notifications.send_notification("New Todo Added", f"Task: {task} (Priority: {priority})")
    return jsonify({'success': True, 'todo': todo})

@app.route('/api/mark-completed/<int:todo_id>', methods=['POST'])
def mark_completed_api(todo_id):
    todos.mark_completed(todo_id)
    notifications.send_notification("Task Completed", f"You completed task #{todo_id}")
    return jsonify({'success': True})

@app.route('/api/delete-todo/<int:todo_id>', methods=['DELETE'])
def delete_todo_api(todo_id):
    todos.todos = [t for t in todos.todos if t.get('id') != todo_id]
    todos.save_todos()
    return jsonify({'success': True})

@app.route('/calendar')
def view_calendar():
    events = calendar.events
    template_name = choose_template('calendar')
    return render_template(template_name, events=events, today=datetime.now().strftime("%Y-%m-%d"))

@app.route('/api/add-event', methods=['POST'])
def add_event_api():
    data = request.get_json() or {}
    title = data.get('title', 'Event')
    start_time = data.get('start_time', '')
    end_time = data.get('end_time', '')
    priority = data.get('priority', 'medium')
    event = calendar.add_event(title, start_time, end_time, priority)
    notifications.send_notification("Event Scheduled", f"Event: {title} at {start_time}")
    return jsonify({'success': True, 'event': event})

@app.route('/suggestions')
def get_suggestions():
    pending = todos.get_pending_todos()
    suggestions = ml_scheduler.suggest_schedule(pending, calendar.events)
    return render_template('suggestions.html', suggestions=suggestions)

@app.route('/notifications')
def view_notif():
    notif_list = notifications.notification_log
    return render_template('notifications.html', notifications=notif_list)

@app.route('/api/clear-notifications', methods=['POST'])
def clear_notif_api():
    notifications.clear_notifications()
    return jsonify({'success': True})

@app.route('/api/send-notification', methods=['POST'])
def send_notif_api():
    data = request.get_json() or {}
    title = data.get('title', 'Notification')
    message = data.get('message', '')
    notifications.send_notification(title, message)
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(host='0.0.0.0',debug=False, port=5000)