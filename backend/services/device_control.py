"""
JARVIS AI - Device Control Service
Handles device-related commands (simulated on web, real on Android).
"""

from typing import Dict, Any
from datetime import datetime


class DeviceControlService:
    """Handles device control commands with simulated responses for web demo."""

    def __init__(self):
        self.flashlight_state = False
        self.volume_level = 50
        self.brightness_level = 80
        self.wifi_state = True
        self.bluetooth_state = False

    def execute(self, action: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute a device control command.
        
        Args:
            action: The action to perform
            params: Additional parameters
            
        Returns:
            Dict with execution result
        """
        params = params or {}
        
        handlers = {
            "flashlight_on": self._flashlight_on,
            "flashlight_off": self._flashlight_off,
            "open_camera": self._open_camera,
            "take_photo": self._take_photo,
            "set_volume": lambda: self._set_volume(params.get("value", 50)),
            "volume_up": self._volume_up,
            "volume_down": self._volume_down,
            "set_brightness": lambda: self._set_brightness(params.get("value", 80)),
            "battery_status": self._battery_status,
            "wifi_on": self._wifi_on,
            "wifi_off": self._wifi_off,
            "bluetooth_on": self._bluetooth_on,
            "bluetooth_off": self._bluetooth_off,
        }

        handler = handlers.get(action)
        if handler:
            return handler()
        
        return {
            "success": False,
            "message": f"Unknown device action: {action}",
            "action": action
        }

    def _flashlight_on(self) -> Dict[str, Any]:
        self.flashlight_state = True
        return {
            "success": True,
            "message": "🔦 Flashlight turned ON. Lighting the way for you, Sir!",
            "action": "flashlight_on",
            "state": True
        }

    def _flashlight_off(self) -> Dict[str, Any]:
        self.flashlight_state = False
        return {
            "success": True,
            "message": "🔦 Flashlight turned OFF.",
            "action": "flashlight_off",
            "state": False
        }

    def _open_camera(self) -> Dict[str, Any]:
        return {
            "success": True,
            "message": "📷 Opening camera application...",
            "action": "open_camera",
            "android_intent": "android.media.action.IMAGE_CAPTURE"
        }

    def _take_photo(self) -> Dict[str, Any]:
        return {
            "success": True,
            "message": "📸 Taking a photo... Say cheese! Photo captured successfully.",
            "action": "take_photo",
            "timestamp": datetime.now().isoformat()
        }

    def _set_volume(self, level: int) -> Dict[str, Any]:
        self.volume_level = max(0, min(100, level))
        return {
            "success": True,
            "message": f"🔊 Volume set to {self.volume_level}%",
            "action": "set_volume",
            "value": self.volume_level
        }

    def _volume_up(self) -> Dict[str, Any]:
        self.volume_level = min(100, self.volume_level + 10)
        return {
            "success": True,
            "message": f"🔊 Volume increased to {self.volume_level}%",
            "action": "volume_up",
            "value": self.volume_level
        }

    def _volume_down(self) -> Dict[str, Any]:
        self.volume_level = max(0, self.volume_level - 10)
        return {
            "success": True,
            "message": f"🔉 Volume decreased to {self.volume_level}%",
            "action": "volume_down",
            "value": self.volume_level
        }

    def _set_brightness(self, level: int) -> Dict[str, Any]:
        self.brightness_level = max(0, min(100, level))
        return {
            "success": True,
            "message": f"☀️ Brightness set to {self.brightness_level}%",
            "action": "set_brightness",
            "value": self.brightness_level
        }

    def _battery_status(self) -> Dict[str, Any]:
        return {
            "success": True,
            "message": "🔋 Battery: 78% | Status: Charging ⚡ | Estimated full charge: 45 minutes",
            "action": "battery_status",
            "level": 78,
            "charging": True
        }

    def _wifi_on(self) -> Dict[str, Any]:
        self.wifi_state = True
        return {
            "success": True,
            "message": "📶 WiFi turned ON. Scanning for networks...",
            "action": "wifi_on",
            "state": True
        }

    def _wifi_off(self) -> Dict[str, Any]:
        self.wifi_state = False
        return {
            "success": True,
            "message": "📶 WiFi turned OFF.",
            "action": "wifi_off",
            "state": False
        }

    def _bluetooth_on(self) -> Dict[str, Any]:
        self.bluetooth_state = True
        return {
            "success": True,
            "message": "🔵 Bluetooth turned ON. Ready to pair.",
            "action": "bluetooth_on",
            "state": True
        }

    def _bluetooth_off(self) -> Dict[str, Any]:
        self.bluetooth_state = False
        return {
            "success": True,
            "message": "🔵 Bluetooth turned OFF.",
            "action": "bluetooth_off",
            "state": False
        }

    def get_status(self) -> Dict[str, Any]:
        """Get current device status."""
        return {
            "flashlight": self.flashlight_state,
            "volume": self.volume_level,
            "brightness": self.brightness_level,
            "wifi": self.wifi_state,
            "bluetooth": self.bluetooth_state,
            "battery": 78,
            "charging": True
        }
