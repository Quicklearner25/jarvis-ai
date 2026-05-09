"""
JARVIS AI - Phase 5: PC Control Service
Remote PC control capabilities.
"""
import os, sys, subprocess, platform, json
from datetime import datetime
from typing import Dict, Any

class PCControlService:
    def __init__(self):
        self.is_windows = platform.system().lower() == "windows"
        self.screenshots_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "screenshots")
        os.makedirs(self.screenshots_dir, exist_ok=True)

    def execute(self, action: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        params = params or {}
        handlers = {
            "shutdown_pc": self._shutdown, "restart_pc": self._restart,
            "lock_pc": self._lock, "sleep_pc": self._sleep,
            "screenshot_pc": self._screenshot, "get_system_info": self._sysinfo,
            "open_app_pc": lambda: self._open_app(params.get("app_name", "")),
            "mute_pc": self._mute, "open_url_pc": lambda: self._open_url(params.get("url", "")),
            "file_manager": self._file_mgr,
        }
        handler = handlers.get(action)
        if handler:
            try: return handler()
            except Exception as e: return {"success": False, "message": f"Error: {e}"}
        return {"success": False, "message": f"Unknown PC action: {action}"}

    def _shutdown(self):
        if self.is_windows: subprocess.Popen(["shutdown", "/s", "/t", "60"], shell=True)
        return {"success": True, "message": "PC will shutdown in 60 seconds. Run 'shutdown /a' to cancel."}

    def _restart(self):
        if self.is_windows: subprocess.Popen(["shutdown", "/r", "/t", "60"], shell=True)
        return {"success": True, "message": "PC will restart in 60 seconds."}

    def _lock(self):
        if self.is_windows: subprocess.Popen(["rundll32.exe", "user32.dll,LockWorkStation"])
        return {"success": True, "message": "PC screen locked."}

    def _sleep(self):
        if self.is_windows: subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0", "1", "0"])
        return {"success": True, "message": "PC entering sleep mode."}

    def _screenshot(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        fp = os.path.join(self.screenshots_dir, f"screenshot_{ts}.png")
        if self.is_windows:
            ps = f"Add-Type -AssemblyName System.Windows.Forms;$s=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds;$b=New-Object System.Drawing.Bitmap($s.Width,$s.Height);$g=[System.Drawing.Graphics]::FromImage($b);$g.CopyFromScreen($s.Location,[System.Drawing.Point]::Empty,$s.Size);$b.Save('{fp}');$g.Dispose();$b.Dispose()"
            subprocess.run(["powershell", "-Command", ps], capture_output=True, timeout=10)
        return {"success": True, "message": f"Screenshot saved: {os.path.basename(fp)}"}

    def _open_app(self, name):
        apps = {"notepad":"notepad.exe","calculator":"calc.exe","paint":"mspaint.exe","cmd":"cmd.exe","terminal":"wt.exe","explorer":"explorer.exe","task manager":"taskmgr.exe","settings":"ms-settings:"}
        exe = apps.get(name.lower(), name)
        subprocess.Popen(exe, shell=True)
        return {"success": True, "message": f"Opening {name} on PC..."}

    def _sysinfo(self):
        info = f"**System Info:**\n  Platform: {platform.platform()}\n  Processor: {platform.processor()}\n  Architecture: {platform.architecture()[0]}\n  Hostname: {platform.node()}"
        return {"success": True, "message": info}

    def _mute(self):
        if self.is_windows: subprocess.Popen(["powershell","-Command","(New-Object -ComObject WScript.Shell).SendKeys([char]173)"], shell=True)
        return {"success": True, "message": "PC muted/unmuted."}

    def _open_url(self, url):
        import webbrowser; webbrowser.open(url)
        return {"success": True, "message": f"Opening {url}..."}

    def _file_mgr(self):
        if self.is_windows: subprocess.Popen(["explorer.exe"])
        return {"success": True, "message": "File Explorer opened."}
