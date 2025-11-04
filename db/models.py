from datetime import datetime
from typing import Optional

class User:
    def __init__(self, user_id: int, username: str = None):
        self.user_id = user_id
        self.username = username
        self.is_premium = False
        self.premium_expiry: Optional[datetime] = None
        self.daily_usage = 0
        self.last_reset = datetime.now().date()
        self.total_tasks = 0
        self.created_at = datetime.now()

class Task:
    def __init__(self, user_id: int, task_type: str, file_name: str = None, file_size: int = 0):
        self.user_id = user_id
        self.task_type = task_type
        self.file_name = file_name
        self.file_size = file_size
        self.status = "pending"
        self.created_at = datetime.now()

class Report:
    def __init__(self, user_id: int, issue: str, file_info: str = None):
        self.user_id = user_id
        self.issue = issue
        self.file_info = file_info
        self.status = "pending"
        self.created_at = datetime.now()