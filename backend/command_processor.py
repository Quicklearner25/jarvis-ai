"""
JARVIS AI - Command Processor
Parses natural language input and routes to appropriate service handlers.
"""

import re
from datetime import datetime
from typing import Dict, Any, Optional, Tuple


class CommandProcessor:
    """Processes natural language commands and routes them to appropriate handlers."""

    def __init__(self):
        self.command_patterns = self._build_patterns()

    def _build_patterns(self) -> list:
        """Build regex patterns for command matching."""
        return [
            # App Control
            {
                "pattern": r"(?:open|launch|start)\s+(.+)",
                "category": "app_control",
                "action": "open_app",
                "extract": "app_name"
            },
            {
                "pattern": r"(?:close|exit|quit|stop)\s+(.+)",
                "category": "app_control",
                "action": "close_app",
                "extract": "app_name"
            },

            # Communication
            {
                "pattern": r"(?:call|dial|phone)\s+(.+)",
                "category": "communication",
                "action": "make_call",
                "extract": "contact"
            },
            {
                "pattern": r"(?:send\s+(?:a\s+)?(?:whatsapp|wa)\s+(?:message|msg)\s+to)\s+(.+?)(?:\s+saying\s+(.+))?$",
                "category": "communication",
                "action": "whatsapp_message",
                "extract": "contact_and_message"
            },
            {
                "pattern": r"(?:send\s+(?:a\s+)?(?:message|msg|sms|text)\s+to)\s+(.+?)(?:\s+saying\s+(.+))?$",
                "category": "communication",
                "action": "send_sms",
                "extract": "contact_and_message"
            },

            # Device Control
            {
                "pattern": r"(?:turn\s+on|enable|switch\s+on)\s+(?:the\s+)?(?:flashlight|torch|flash)",
                "category": "device_control",
                "action": "flashlight_on",
                "extract": None
            },
            {
                "pattern": r"(?:turn\s+off|disable|switch\s+off)\s+(?:the\s+)?(?:flashlight|torch|flash)",
                "category": "device_control",
                "action": "flashlight_off",
                "extract": None
            },
            {
                "pattern": r"(?:open|start|launch)\s+(?:the\s+)?camera",
                "category": "device_control",
                "action": "open_camera",
                "extract": None
            },
            {
                "pattern": r"(?:take\s+(?:a\s+)?(?:photo|picture|selfie|screenshot))",
                "category": "device_control",
                "action": "take_photo",
                "extract": None
            },
            {
                "pattern": r"(?:set|change)\s+(?:the\s+)?(?:volume|sound)\s+(?:to\s+)?(\d+)",
                "category": "device_control",
                "action": "set_volume",
                "extract": "value"
            },
            {
                "pattern": r"(?:increase|raise|up)\s+(?:the\s+)?(?:volume|sound)",
                "category": "device_control",
                "action": "volume_up",
                "extract": None
            },
            {
                "pattern": r"(?:decrease|lower|down|reduce)\s+(?:the\s+)?(?:volume|sound)",
                "category": "device_control",
                "action": "volume_down",
                "extract": None
            },
            {
                "pattern": r"(?:set|change)\s+(?:the\s+)?brightness\s+(?:to\s+)?(\d+)",
                "category": "device_control",
                "action": "set_brightness",
                "extract": "value"
            },

            # Information
            {
                "pattern": r"(?:what(?:'s| is)\s+the\s+)?(?:time|current time)",
                "category": "info",
                "action": "get_time",
                "extract": None
            },
            {
                "pattern": r"(?:what(?:'s| is)\s+(?:the\s+|today(?:'s)?\s+)?)?date|today(?:'s)?\s+date",
                "category": "info",
                "action": "get_date",
                "extract": None
            },
            {
                "pattern": r"(?:what(?:'s| is)\s+the\s+)?weather(?:\s+(?:in|at|for)\s+(.+))?",
                "category": "info",
                "action": "get_weather",
                "extract": "location"
            },
            {
                "pattern": r"(?:show|get|tell|read)\s+(?:me\s+)?(?:the\s+)?(?:latest\s+|top\s+|today(?:'s)?\s+)?news(?:\s+(?:about|on|for)\s+(.+))?",
                "category": "info",
                "action": "get_news",
                "extract": "topic"
            },

            # Search
            {
                "pattern": r"(?:search|google|look\s+up|find)\s+(?:for\s+)?(.+)",
                "category": "search",
                "action": "web_search",
                "extract": "query"
            },

            # Media
            {
                "pattern": r"(?:play|start playing)\s+(.+?)(?:\s+on\s+(?:youtube|spotify))?$",
                "category": "media",
                "action": "play_media",
                "extract": "query"
            },

            # Reminders & Tasks
            {
                "pattern": r"(?:remind\s+me\s+(?:to\s+)?|set\s+(?:a\s+)?reminder\s+(?:to\s+)?)(.+?)(?:\s+(?:at|in|on|tomorrow|tonight)\s+(.+))?$",
                "category": "task",
                "action": "set_reminder",
                "extract": "task_and_time"
            },
            {
                "pattern": r"(?:set\s+(?:a\s+|an\s+)?(?:alarm|timer)\s+(?:for|at)\s+)(.+)",
                "category": "task",
                "action": "set_alarm",
                "extract": "time"
            },

            # System
            {
                "pattern": r"(?:battery|charge)\s*(?:level|status|percentage)?",
                "category": "system",
                "action": "battery_status",
                "extract": None
            },
            {
                "pattern": r"(?:turn\s+on|enable)\s+(?:wifi|wi-fi|wireless)",
                "category": "system",
                "action": "wifi_on",
                "extract": None
            },
            {
                "pattern": r"(?:turn\s+off|disable)\s+(?:wifi|wi-fi|wireless)",
                "category": "system",
                "action": "wifi_off",
                "extract": None
            },
            {
                "pattern": r"(?:turn\s+on|enable)\s+bluetooth",
                "category": "system",
                "action": "bluetooth_on",
                "extract": None
            },
            {
                "pattern": r"(?:turn\s+off|disable)\s+bluetooth",
                "category": "system",
                "action": "bluetooth_off",
                "extract": None
            },

            # PC Control
            {
                "pattern": r"(?:shutdown|shut\s+down|turn\s+off)\s+(?:the\s+)?(?:pc|computer|laptop)",
                "category": "pc_control",
                "action": "shutdown_pc",
                "extract": None
            },
            {
                "pattern": r"(?:lock)\s+(?:the\s+)?(?:pc|computer|laptop|screen)",
                "category": "pc_control",
                "action": "lock_pc",
                "extract": None
            },
            {
                "pattern": r"(?:screenshot|screen\s*shot|capture\s+screen)\s*(?:of\s+)?(?:the\s+)?(?:pc|computer)?",
                "category": "pc_control",
                "action": "screenshot_pc",
                "extract": None
            },
        ]

    def process(self, text: str) -> Dict[str, Any]:
        """
        Process a text command and return structured command data.
        
        Returns:
            Dict with keys: category, action, params, raw_text, is_command
        """
        if not text or not text.strip():
            return {
                "category": "chat",
                "action": "general_chat",
                "params": {},
                "raw_text": text or "",
                "is_command": False
            }

        cleaned = text.strip().lower()
        # Remove wake words
        for wake in ["hey jarvis", "jarvis", "ok jarvis", "yo jarvis"]:
            if cleaned.startswith(wake):
                cleaned = cleaned[len(wake):].strip()
                # Remove trailing comma or period
                cleaned = cleaned.lstrip(",. ")

        if not cleaned:
            return {
                "category": "greeting",
                "action": "wake_response",
                "params": {},
                "raw_text": text,
                "is_command": True
            }

        # Try matching against all patterns
        for cmd in self.command_patterns:
            match = re.search(cmd["pattern"], cleaned, re.IGNORECASE)
            if match:
                params = self._extract_params(match, cmd)
                return {
                    "category": cmd["category"],
                    "action": cmd["action"],
                    "params": params,
                    "raw_text": text,
                    "is_command": True
                }

        # No command matched — treat as chat/AI conversation
        return {
            "category": "chat",
            "action": "general_chat",
            "params": {"message": cleaned},
            "raw_text": text,
            "is_command": False
        }

    def _extract_params(self, match, cmd) -> Dict[str, Any]:
        """Extract parameters from regex match groups."""
        params = {}
        extract_type = cmd.get("extract")

        if extract_type == "app_name" and match.groups():
            params["app_name"] = match.group(1).strip()
        elif extract_type == "contact" and match.groups():
            params["contact"] = match.group(1).strip()
        elif extract_type == "contact_and_message" and match.groups():
            params["contact"] = match.group(1).strip() if match.group(1) else ""
            params["message"] = match.group(2).strip() if len(match.groups()) > 1 and match.group(2) else ""
        elif extract_type == "location" and match.groups():
            params["location"] = match.group(1).strip() if match.group(1) else "auto"
        elif extract_type == "topic" and match.groups():
            params["topic"] = match.group(1).strip() if match.group(1) else "general"
        elif extract_type == "query" and match.groups():
            params["query"] = match.group(1).strip()
        elif extract_type == "value" and match.groups():
            params["value"] = int(match.group(1))
        elif extract_type == "task_and_time" and match.groups():
            params["task"] = match.group(1).strip() if match.group(1) else ""
            params["time"] = match.group(2).strip() if len(match.groups()) > 1 and match.group(2) else ""
        elif extract_type == "time" and match.groups():
            params["time"] = match.group(1).strip()

        return params

    def get_time_response(self) -> str:
        """Get current time formatted nicely."""
        now = datetime.now()
        return f"The current time is {now.strftime('%I:%M %p')}"

    def get_date_response(self) -> str:
        """Get current date formatted nicely."""
        now = datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}"
