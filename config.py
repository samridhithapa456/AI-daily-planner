import os
from datetime import datetime

# User Configuration
USER_NAME = "Samridhi"
NOTIFICATION_INTERVAL = 30  # minutes
WORK_START_TIME = 9  # 9 AM
WORK_END_TIME = 18  # 6 PM
BREAK_DURATION = 30  # minutes

# File paths
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
ROUTINES_FILE = os.path.join(DATA_DIR, 'user_routines.json')
SCHEDULE_FILE = os.path.join(DATA_DIR, 'schedules.json')

# ML Model settings
ML_MODEL_TYPE = 'random_forest'
TRAINING_DATA_DAYS = 30