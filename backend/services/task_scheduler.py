"""
JARVIS AI - Phase 3: Task Scheduler Service
Handles reminders, alarms, scheduled tasks, and recurring events.
"""

import json
import os
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable


class TaskScheduler:
    """Task scheduling system with reminders and recurring tasks."""

    def __init__(self, storage_dir: str = None):
        self.storage_dir = storage_dir or os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data"
        )
        os.makedirs(self.storage_dir, exist_ok=True)
        self.tasks_file = os.path.join(self.storage_dir, "scheduled_tasks.json")
        self.tasks = self._load_tasks()
        self._callbacks: List[Callable] = []
        self._timer = None

    def _load_tasks(self) -> dict:
        try:
            if os.path.exists(self.tasks_file):
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception:
            pass
        return {"pending": [], "completed": [], "recurring": []}

    def _save_tasks(self):
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self.tasks, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def schedule_task(self, title: str, description: str = "",
                      due_time: str = "", category: str = "reminder",
                      recurring: str = "") -> dict:
        """Schedule a new task/reminder."""
        task = {
            "id": self._next_id(),
            "title": title,
            "description": description,
            "due_time": due_time,
            "category": category,
            "recurring": recurring,  # "daily", "weekly", "monthly", ""
            "created_at": datetime.now().isoformat(),
            "status": "pending",
            "notified": False
        }

        if recurring:
            self.tasks["recurring"].append(task)
        else:
            self.tasks["pending"].append(task)

        self._save_tasks()
        return task

    def get_pending_tasks(self) -> List[dict]:
        return self.tasks["pending"]

    def get_recurring_tasks(self) -> List[dict]:
        return self.tasks["recurring"]

    def complete_task(self, task_id: int) -> Optional[dict]:
        for i, task in enumerate(self.tasks["pending"]):
            if task["id"] == task_id:
                task["status"] = "completed"
                task["completed_at"] = datetime.now().isoformat()
                self.tasks["completed"].append(task)
                self.tasks["pending"].pop(i)
                self._save_tasks()
                return task
        return None

    def delete_task(self, task_id: int) -> bool:
        for lst in [self.tasks["pending"], self.tasks["recurring"]]:
            for i, task in enumerate(lst):
                if task["id"] == task_id:
                    lst.pop(i)
                    self._save_tasks()
                    return True
        return False

    def get_due_tasks(self) -> List[dict]:
        """Get tasks that are due now or overdue."""
        now = datetime.now()
        due = []
        for task in self.tasks["pending"]:
            if task.get("due_time") and not task.get("notified"):
                try:
                    due_dt = datetime.fromisoformat(task["due_time"])
                    if due_dt <= now:
                        due.append(task)
                except ValueError:
                    pass
        return due

    def format_tasks(self) -> str:
        pending = self.tasks["pending"]
        if not pending:
            return "No pending tasks or reminders."
        
        result = "**Your Tasks & Reminders:**\n\n"
        for task in pending:
            status = "[ ]" if task["status"] == "pending" else "[x]"
            time_str = f" (Due: {task['due_time']})" if task.get("due_time") else ""
            result += f"{status} **{task['title']}**{time_str}\n"

        recurring = self.tasks["recurring"]
        if recurring:
            result += "\n**Recurring:**\n"
            for task in recurring:
                result += f"   {task['title']} ({task['recurring']})\n"

        return result

    def _next_id(self) -> int:
        all_ids = []
        for lst in self.tasks.values():
            for task in lst:
                all_ids.append(task.get("id", 0))
        return max(all_ids, default=0) + 1

    def get_stats(self) -> dict:
        return {
            "pending": len(self.tasks["pending"]),
            "completed": len(self.tasks["completed"]),
            "recurring": len(self.tasks["recurring"])
        }
