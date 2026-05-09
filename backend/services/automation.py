"""
JARVIS AI - Phase 5: Auto-Reply & Smart Home Service
Handles automated responses and smart home device integration.
"""
import json, os
from datetime import datetime
from typing import Dict, Any, List

class AutoReplyService:
    """Manages auto-reply rules and smart home integration."""
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        os.makedirs(self.data_dir, exist_ok=True)
        self.rules_file = os.path.join(self.data_dir, "auto_reply_rules.json")
        self.smart_home_file = os.path.join(self.data_dir, "smart_home.json")
        self.rules = self._load(self.rules_file, {"rules": [], "enabled": False})
        self.smart_home = self._load(self.smart_home_file, {"devices": [], "routines": []})

    def _load(self, fp, default):
        try:
            if os.path.exists(fp):
                with open(fp, 'r') as f: return json.load(f)
        except: pass
        return default

    def _save(self, fp, data):
        with open(fp, 'w') as f: json.dump(data, f, indent=2)

    # --- Auto Reply ---
    def add_rule(self, trigger: str, response: str, platform: str = "all") -> dict:
        rule = {"id": len(self.rules["rules"])+1, "trigger": trigger.lower(),
                "response": response, "platform": platform,
                "created_at": datetime.now().isoformat(), "times_used": 0}
        self.rules["rules"].append(rule)
        self._save(self.rules_file, self.rules)
        return {"success": True, "message": f"Auto-reply rule added: '{trigger}' -> '{response}'", "rule": rule}

    def check_auto_reply(self, message: str) -> str:
        if not self.rules["enabled"]: return ""
        msg = message.lower()
        for rule in self.rules["rules"]:
            if rule["trigger"] in msg:
                rule["times_used"] += 1
                self._save(self.rules_file, self.rules)
                return rule["response"]
        return ""

    def toggle_auto_reply(self, enabled: bool) -> dict:
        self.rules["enabled"] = enabled
        self._save(self.rules_file, self.rules)
        return {"success": True, "message": f"Auto-reply {'enabled' if enabled else 'disabled'}."}

    def get_rules(self) -> list:
        return self.rules["rules"]

    def delete_rule(self, rule_id: int) -> bool:
        for i, r in enumerate(self.rules["rules"]):
            if r["id"] == rule_id:
                self.rules["rules"].pop(i)
                self._save(self.rules_file, self.rules)
                return True
        return False

    # --- Smart Home ---
    def add_device(self, name: str, device_type: str, ip: str = "", protocol: str = "http") -> dict:
        device = {"id": len(self.smart_home["devices"])+1, "name": name,
                  "type": device_type, "ip": ip, "protocol": protocol,
                  "state": "off", "added_at": datetime.now().isoformat()}
        self.smart_home["devices"].append(device)
        self._save(self.smart_home_file, self.smart_home)
        return {"success": True, "message": f"Smart home device '{name}' added.", "device": device}

    def control_device(self, device_name: str, action: str) -> dict:
        for dev in self.smart_home["devices"]:
            if dev["name"].lower() == device_name.lower():
                dev["state"] = action
                self._save(self.smart_home_file, self.smart_home)
                return {"success": True, "message": f"{dev['name']} turned {action}."}
        return {"success": False, "message": f"Device '{device_name}' not found."}

    def add_routine(self, name: str, actions: list, trigger_time: str = "") -> dict:
        routine = {"id": len(self.smart_home["routines"])+1, "name": name,
                   "actions": actions, "trigger_time": trigger_time,
                   "enabled": True, "created_at": datetime.now().isoformat()}
        self.smart_home["routines"].append(routine)
        self._save(self.smart_home_file, self.smart_home)
        return {"success": True, "message": f"Routine '{name}' created with {len(actions)} actions."}

    def get_devices(self) -> list: return self.smart_home["devices"]
    def get_routines(self) -> list: return self.smart_home["routines"]
