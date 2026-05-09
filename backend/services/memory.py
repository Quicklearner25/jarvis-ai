"""
JARVIS AI - Phase 3: Conversational Memory Service
Stores conversation history, user preferences, and contextual memory.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional


class MemoryService:
    """Persistent memory system for JARVIS conversations and user data."""

    def __init__(self, storage_dir: str = None):
        self.storage_dir = storage_dir or os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data"
        )
        os.makedirs(self.storage_dir, exist_ok=True)

        self.memory_file = os.path.join(self.storage_dir, "memory.json")
        self.preferences_file = os.path.join(self.storage_dir, "preferences.json")
        self.reminders_file = os.path.join(self.storage_dir, "reminders.json")

        self.memory = self._load_json(self.memory_file, {
            "conversations": [],
            "facts": {},
            "context": {},
            "summary": ""
        })
        self.preferences = self._load_json(self.preferences_file, {
            "name": "Sir",
            "location": "Delhi",
            "language": "en",
            "voice_speed": 1.0,
            "theme": "dark",
            "wake_word": "Hey Jarvis",
            "interests": [],
            "frequent_commands": {}
        })
        self.reminders = self._load_json(self.reminders_file, {"active": [], "completed": []})

    def _load_json(self, filepath: str, default: dict) -> dict:
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception:
            pass
        return default

    def _save_json(self, filepath: str, data: dict):
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[WARN] Failed to save {filepath}: {e}")

    # --- Conversation Memory ---
    def store_conversation(self, user_msg: str, jarvis_reply: str, cmd_type: str = "chat"):
        """Store a conversation exchange."""
        entry = {
            "user": user_msg,
            "jarvis": jarvis_reply,
            "type": cmd_type,
            "timestamp": datetime.now().isoformat()
        }
        self.memory["conversations"].append(entry)
        # Keep last 200 conversations
        if len(self.memory["conversations"]) > 200:
            self.memory["conversations"] = self.memory["conversations"][-200:]

        # Track frequent commands
        cmd_lower = user_msg.lower().strip()
        self.preferences["frequent_commands"][cmd_lower] = \
            self.preferences.get("frequent_commands", {}).get(cmd_lower, 0) + 1

        self._save_json(self.memory_file, self.memory)
        self._save_json(self.preferences_file, self.preferences)

    def get_recent_context(self, count: int = 5) -> str:
        """Get recent conversation context for AI."""
        recent = self.memory["conversations"][-count:]
        if not recent:
            return "No previous conversation."
        lines = []
        for c in recent:
            lines.append(f"User: {c['user']}")
            lines.append(f"Jarvis: {c['jarvis'][:100]}")
        return "\n".join(lines)

    def store_fact(self, key: str, value: str):
        """Store a learned fact about the user."""
        self.memory["facts"][key] = {
            "value": value,
            "learned_at": datetime.now().isoformat()
        }
        self._save_json(self.memory_file, self.memory)

    def get_fact(self, key: str) -> Optional[str]:
        fact = self.memory["facts"].get(key)
        return fact["value"] if fact else None

    def get_all_facts(self) -> Dict[str, str]:
        return {k: v["value"] for k, v in self.memory["facts"].items()}

    # --- User Preferences ---
    def set_preference(self, key: str, value: Any):
        self.preferences[key] = value
        self._save_json(self.preferences_file, self.preferences)

    def get_preference(self, key: str, default: Any = None) -> Any:
        return self.preferences.get(key, default)

    def get_user_name(self) -> str:
        return self.preferences.get("name", "Sir")

    # --- Reminders ---
    def add_reminder(self, task: str, due_time: str = "", priority: str = "normal") -> dict:
        reminder = {
            "id": len(self.reminders["active"]) + len(self.reminders["completed"]) + 1,
            "task": task,
            "due_time": due_time,
            "priority": priority,
            "created_at": datetime.now().isoformat(),
            "completed": False
        }
        self.reminders["active"].append(reminder)
        self._save_json(self.reminders_file, self.reminders)
        return reminder

    def get_active_reminders(self) -> List[dict]:
        return self.reminders["active"]

    def complete_reminder(self, reminder_id: int) -> bool:
        for i, r in enumerate(self.reminders["active"]):
            if r["id"] == reminder_id:
                r["completed"] = True
                r["completed_at"] = datetime.now().isoformat()
                self.reminders["completed"].append(r)
                self.reminders["active"].pop(i)
                self._save_json(self.reminders_file, self.reminders)
                return True
        return False

    def get_stats(self) -> dict:
        return {
            "total_conversations": len(self.memory["conversations"]),
            "facts_learned": len(self.memory["facts"]),
            "active_reminders": len(self.reminders["active"]),
            "completed_reminders": len(self.reminders["completed"]),
            "top_commands": sorted(
                self.preferences.get("frequent_commands", {}).items(),
                key=lambda x: x[1], reverse=True
            )[:5]
        }
