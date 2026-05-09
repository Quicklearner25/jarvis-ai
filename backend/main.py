"""
╔══════════════════════════════════════════════════════════════╗
║                    JARVIS AI ASSISTANT                       ║
║              Just A Rather Very Intelligent System            ║
║                                                              ║
║  FastAPI Backend Server                                      ║
║  Author: Ashish                                              ║
║  Version: 1.0.0                                              ║
╚══════════════════════════════════════════════════════════════╝
"""

import os
import sys
import json
import webbrowser
import subprocess
from datetime import datetime
from typing import Optional

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import Jarvis modules
from command_processor import CommandProcessor
from ai_engine import AIEngine
from services.weather import WeatherService
from services.news import NewsService
from services.device_control import DeviceControlService
from services.memory import MemoryService
from services.task_scheduler import TaskScheduler
from services.pc_control import PCControlService
from services.automation import AutoReplyService
try:
    from services.vision import VisionService
    vision_available = True
except Exception:
    vision_available = False

# ============================================================
# Initialize FastAPI App
# ============================================================
app = FastAPI(
    title="JARVIS AI Assistant",
    description="Just A Rather Very Intelligent System - Your Personal AI Assistant",
    version="2.0.0"
)

# CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve dashboard static files
dashboard_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dashboard")
if os.path.exists(dashboard_path):
    app.mount("/static", StaticFiles(directory=dashboard_path), name="static")

# ============================================================
# Initialize ALL Services (Phase 1-5)
# ============================================================
command_processor = CommandProcessor()
ai_engine = AIEngine()
weather_service = WeatherService()
news_service = NewsService()
device_control = DeviceControlService()
# Phase 3
memory_service = MemoryService()
task_scheduler = TaskScheduler()
# Phase 5
pc_control_service = PCControlService()
auto_reply_service = AutoReplyService()
# Phase 4
vision_service = VisionService() if vision_available else None

# ============================================================
# Pydantic Models
# ============================================================
class ChatMessage(BaseModel):
    message: str
    context: Optional[str] = None

class CommandRequest(BaseModel):
    command: str

class WeatherRequest(BaseModel):
    location: Optional[str] = "Delhi"

class NewsRequest(BaseModel):
    topic: Optional[str] = "general"
    count: Optional[int] = 5

# ============================================================
# Routes
# ============================================================

@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    """Serve the Jarvis Dashboard."""
    index_path = os.path.join(dashboard_path, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return HTMLResponse("<h1>JARVIS AI Backend Running</h1><p>Dashboard not found. Place dashboard files in /dashboard directory.</p>")


@app.get("/api/status")
async def get_status():
    """Health check and system status."""
    return {
        "status": "online",
        "name": "JARVIS",
        "version": "1.0.0",
        "ai_engine": "configured" if ai_engine.is_configured else "demo_mode",
        "weather_api": "configured" if weather_service.is_configured else "demo_mode",
        "news_api": "configured" if news_service.is_configured else "demo_mode",
        "uptime": datetime.now().isoformat(),
        "device_status": device_control.get_status(),
        "capabilities": [
            "voice_commands", "ai_chat", "weather", "news",
            "app_control", "device_control", "web_search",
            "reminders", "pc_control"
        ]
    }


@app.post("/api/chat")
async def chat(msg: ChatMessage):
    """Send a message to JARVIS AI and get a response."""
    if not msg.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    response = await ai_engine.chat(msg.message, msg.context)
    return {
        "response": response,
        "timestamp": datetime.now().isoformat(),
        "mode": "ai" if ai_engine.is_configured else "demo"
    }


@app.post("/api/command")
async def process_command(req: CommandRequest):
    """Process a voice/text command."""
    if not req.command.strip():
        raise HTTPException(status_code=400, detail="Command cannot be empty")

    # Parse the command
    parsed = command_processor.process(req.command)
    
    # Route to appropriate handler
    result = await _handle_command(parsed)
    
    return {
        "command": parsed,
        "result": result,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/weather")
async def get_weather(location: str = "Delhi"):
    """Get weather data."""
    data = weather_service.get_weather(location)
    formatted = weather_service.format_weather(data)
    return {
        "data": data,
        "formatted": formatted,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/news")
async def get_news(topic: str = "general", count: int = 5):
    """Get latest news."""
    data = news_service.get_news(topic, count)
    formatted = news_service.format_news(data)
    return {
        "data": data,
        "formatted": formatted,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/history")
async def get_history():
    """Get conversation history."""
    return {
        "history": ai_engine.get_history(),
        "count": len(ai_engine.get_history())
    }


@app.post("/api/history/clear")
async def clear_history():
    """Clear conversation history."""
    ai_engine.clear_history()
    return {"message": "Conversation history cleared", "success": True}


# ============================================================
# Phase 3-5 API Endpoints
# ============================================================

@app.get("/api/memory/stats")
async def memory_stats():
    """Get memory and usage statistics."""
    return {
        "memory": memory_service.get_stats(),
        "tasks": task_scheduler.get_stats(),
        "preferences": memory_service.preferences,
        "vision": vision_service.get_status() if vision_service else {"opencv": False, "mediapipe": False},
        "auto_reply": {"enabled": auto_reply_service.rules["enabled"], "rules": len(auto_reply_service.get_rules())}
    }

@app.get("/api/tasks")
async def get_tasks():
    """Get all scheduled tasks."""
    return {"pending": task_scheduler.get_pending_tasks(), "recurring": task_scheduler.get_recurring_tasks()}

@app.post("/api/tasks")
async def create_task(title: str, description: str = "", due_time: str = "", recurring: str = ""):
    task = task_scheduler.schedule_task(title, description, due_time, recurring=recurring)
    return {"success": True, "task": task}

@app.delete("/api/tasks/{task_id}")
async def delete_task(task_id: int):
    return {"success": task_scheduler.delete_task(task_id)}

@app.post("/api/tasks/{task_id}/complete")
async def complete_task(task_id: int):
    task = task_scheduler.complete_task(task_id)
    return {"success": task is not None, "task": task}

@app.get("/api/reminders")
async def get_reminders():
    return {"reminders": memory_service.get_active_reminders()}

@app.post("/api/pc/{action}")
async def pc_control(action: str):
    result = pc_control_service.execute(action)
    return result

@app.get("/api/vision/status")
async def vision_status():
    if vision_service: return vision_service.get_status()
    return {"opencv": False, "mediapipe": False, "message": "Install opencv-python and mediapipe"}

@app.post("/api/vision/detect-face")
async def detect_face(image_data: str = ""):
    if not vision_service: return {"success": False, "message": "Vision not available"}
    return vision_service.detect_faces(image_data)

@app.post("/api/vision/register-face")
async def register_face(name: str, image_data: str = ""):
    if not vision_service: return {"success": False, "message": "Vision not available"}
    return vision_service.register_face(name, image_data)

@app.post("/api/vision/gesture")
async def detect_gesture(image_data: str = ""):
    if not vision_service: return {"success": False, "message": "Vision not available"}
    return vision_service.detect_gesture(image_data)

@app.post("/api/auto-reply/rules")
async def add_auto_reply_rule(trigger: str, response: str, platform: str = "all"):
    return auto_reply_service.add_rule(trigger, response, platform)

@app.get("/api/auto-reply/rules")
async def get_auto_reply_rules():
    return {"rules": auto_reply_service.get_rules(), "enabled": auto_reply_service.rules["enabled"]}

@app.post("/api/auto-reply/toggle")
async def toggle_auto_reply(enabled: bool):
    return auto_reply_service.toggle_auto_reply(enabled)

@app.post("/api/smart-home/devices")
async def add_smart_device(name: str, device_type: str, ip: str = ""):
    return auto_reply_service.add_device(name, device_type, ip)

@app.get("/api/smart-home/devices")
async def get_smart_devices():
    return {"devices": auto_reply_service.get_devices()}

@app.post("/api/smart-home/control")
async def control_smart_device(device_name: str, action: str):
    return auto_reply_service.control_device(device_name, action)

@app.post("/api/smart-home/routines")
async def add_routine(name: str, actions: str, trigger_time: str = ""):
    import json as jmod
    acts = jmod.loads(actions) if isinstance(actions, str) else actions
    return auto_reply_service.add_routine(name, acts, trigger_time)

@app.get("/api/smart-home/routines")
async def get_routines():
    return {"routines": auto_reply_service.get_routines()}

@app.get("/api/system/full-status")
async def full_system_status():
    """Complete system status across all phases."""
    return {
        "version": "2.0.0",
        "phases": {
            "phase1_core": {"status": "active", "ai": ai_engine.is_configured, "weather": weather_service.is_configured, "news": news_service.is_configured},
            "phase3_memory": {"status": "active", "stats": memory_service.get_stats()},
            "phase3_tasks": {"status": "active", "stats": task_scheduler.get_stats()},
            "phase4_vision": {"status": "active" if vision_service else "install_required", "details": vision_service.get_status() if vision_service else {}},
            "phase5_pc": {"status": "active", "platform": pc_control_service.is_windows},
            "phase5_automation": {"status": "active", "auto_reply": auto_reply_service.rules["enabled"], "smart_devices": len(auto_reply_service.get_devices())}
        },
        "uptime": datetime.now().isoformat()
    }



# ============================================================

async def _handle_command(parsed: dict) -> dict:
    """Route parsed commands to appropriate service handlers."""
    category = parsed["category"]
    action = parsed["action"]
    params = parsed["params"]
    result = None

    # Greeting / Wake Response
    if category == "greeting":
        name = memory_service.get_user_name()
        result = {"success": True, "message": f"At your service, {name}! JARVIS is online and ready. What would you like me to do?", "type": "greeting"}

    # Time & Date
    if category == "info" and action == "get_time":
        return {
            "success": True,
            "message": command_processor.get_time_response(),
            "type": "info"
        }

    if category == "info" and action == "get_date":
        return {
            "success": True,
            "message": command_processor.get_date_response(),
            "type": "info"
        }

    # Weather
    if category == "info" and action == "get_weather":
        location = params.get("location", "Delhi")
        if location == "auto":
            location = "Delhi"  # Default; in Android version, use GPS
        data = weather_service.get_weather(location)
        return {
            "success": True,
            "message": weather_service.format_weather(data),
            "data": data,
            "type": "weather"
        }

    # News
    if category == "info" and action == "get_news":
        topic = params.get("topic", "general")
        data = news_service.get_news(topic)
        return {
            "success": True,
            "message": news_service.format_news(data),
            "data": data,
            "type": "news"
        }

    # App Control (open apps on PC for demo, Android intents later)
    if category == "app_control" and action == "open_app":
        app_name = params.get("app_name", "").lower()
        return _handle_open_app(app_name)

    if category == "app_control" and action == "close_app":
        app_name = params.get("app_name", "")
        return {
            "success": True,
            "message": f"🔴 Closing {app_name.title()}... Done!",
            "type": "app_control",
            "android_action": f"close:{app_name}"
        }

    # Communication
    if category == "communication":
        return _handle_communication(action, params)

    # Device Control
    if category == "device_control" or category == "system":
        result = device_control.execute(action, params)
        result["type"] = "device_control"
        return result

    # Search
    if category == "search":
        query = params.get("query", "")
        url = f"https://www.google.com/search?q={query}"
        return {
            "success": True,
            "message": f"🔍 Searching Google for: **{query}**",
            "url": url,
            "type": "search",
            "open_url": True
        }

    # Media
    if category == "media":
        query = params.get("query", "")
        url = f"https://www.youtube.com/results?search_query={query}"
        return {
            "success": True,
            "message": f"🎵 Playing **{query}** on YouTube...",
            "url": url,
            "type": "media",
            "open_url": True
        }

    # Reminders / Tasks (Phase 3 - uses task scheduler)
    if category == "task":
        result = _handle_task(action, params)

    # PC Control (Phase 5 - real PC control)
    if category == "pc_control":
        pc_result = pc_control_service.execute(action, params)
        pc_result["type"] = "pc_control"
        result = pc_result

    # Chat (no command matched)
    if not result and category == "chat":
        message = params.get("message", parsed["raw_text"])
        context = memory_service.get_recent_context(3)
        response = await ai_engine.chat(message, context)
        result = {"success": True, "message": response, "type": "chat"}

    if not result:
        result = {"success": False, "message": f"I'm not sure how to handle that yet.", "type": "unknown"}

    # Store in memory (Phase 3)
    memory_service.store_conversation(parsed["raw_text"], result.get("message", ""), result.get("type", "unknown"))
    return result


def _handle_open_app(app_name: str) -> dict:
    """Handle opening applications."""
    # URL-based apps (works everywhere)
    web_apps = {
        "youtube": "https://youtube.com",
        "google": "https://google.com",
        "chrome": "https://google.com",
        "gmail": "https://mail.google.com",
        "whatsapp": "https://web.whatsapp.com",
        "instagram": "https://instagram.com",
        "facebook": "https://facebook.com",
        "twitter": "https://twitter.com",
        "x": "https://x.com",
        "spotify": "https://open.spotify.com",
        "netflix": "https://netflix.com",
        "amazon": "https://amazon.in",
        "linkedin": "https://linkedin.com",
        "github": "https://github.com",
        "stackoverflow": "https://stackoverflow.com",
        "chatgpt": "https://chat.openai.com",
        "maps": "https://maps.google.com",
        "drive": "https://drive.google.com",
        "docs": "https://docs.google.com",
        "sheets": "https://sheets.google.com",
        "calendar": "https://calendar.google.com",
        "translate": "https://translate.google.com",
        "reddit": "https://reddit.com",
        "wikipedia": "https://wikipedia.org",
    }

    # Check web apps
    for key, url in web_apps.items():
        if key in app_name:
            return {
                "success": True,
                "message": f"🚀 Opening **{key.title()}**...",
                "url": url,
                "type": "app_control",
                "open_url": True
            }

    # Android package mapping (for Phase 2)
    android_apps = {
        "camera": "com.android.camera",
        "settings": "com.android.settings",
        "calculator": "com.android.calculator2",
        "clock": "com.android.deskclock",
        "contacts": "com.android.contacts",
        "files": "com.android.documentsui",
        "phone": "com.android.dialer",
        "messages": "com.android.messaging",
    }

    return {
        "success": True,
        "message": f"🚀 Opening **{app_name.title()}**... (Command sent to device)",
        "type": "app_control",
        "android_package": android_apps.get(app_name, f"com.app.{app_name}"),
        "android_action": f"open:{app_name}"
    }


def _handle_communication(action: str, params: dict) -> dict:
    """Handle communication commands."""
    if action == "make_call":
        contact = params.get("contact", "Unknown")
        return {
            "success": True,
            "message": f"📞 Calling **{contact}**... Connecting now.",
            "type": "communication",
            "android_action": f"call:{contact}"
        }
    elif action == "whatsapp_message":
        contact = params.get("contact", "Unknown")
        message = params.get("message", "")
        msg_text = f' saying "{message}"' if message else ""
        return {
            "success": True,
            "message": f"💬 Sending WhatsApp message to **{contact}**{msg_text}...",
            "type": "communication",
            "android_action": f"whatsapp:{contact}:{message}",
            "url": f"https://wa.me/?text={message}" if not contact.isdigit() else f"https://wa.me/{contact}?text={message}"
        }
    elif action == "send_sms":
        contact = params.get("contact", "Unknown")
        message = params.get("message", "")
        return {
            "success": True,
            "message": f"📱 Sending SMS to **{contact}**: {message}",
            "type": "communication",
            "android_action": f"sms:{contact}:{message}"
        }
    
    return {"success": False, "message": "Communication action not recognized", "type": "communication"}


def _handle_task(action: str, params: dict) -> dict:
    """Handle task/reminder commands."""
    if action == "set_reminder":
        task = params.get("task", "")
        time = params.get("time", "")
        time_text = f" at {time}" if time else ""
        return {
            "success": True,
            "message": f"⏰ Reminder set: **{task}**{time_text}. I'll make sure you don't forget, Sir!",
            "type": "task",
            "task": task,
            "time": time
        }
    elif action == "set_alarm":
        time = params.get("time", "")
        return {
            "success": True,
            "message": f"⏰ Alarm set for **{time}**. I'll wake you up!",
            "type": "task",
            "time": time
        }
    
    return {"success": False, "message": "Task action not recognized", "type": "task"}


def _handle_pc_control(action: str) -> dict:
    """Handle PC control commands."""
    if action == "shutdown_pc":
        return {
            "success": True,
            "message": "🖥️ PC shutdown command received. Initiating shutdown sequence... (Cancelled for safety in demo mode)",
            "type": "pc_control",
            "action": "shutdown",
            "demo_blocked": True
        }
    elif action == "lock_pc":
        return {
            "success": True,
            "message": "🔒 Locking PC screen...",
            "type": "pc_control",
            "action": "lock"
        }
    elif action == "screenshot_pc":
        return {
            "success": True,
            "message": "📸 Taking PC screenshot... Saved!",
            "type": "pc_control",
            "action": "screenshot"
        }
    
    return {"success": False, "message": "PC control action not recognized", "type": "pc_control"}


# ============================================================
# Startup
# ============================================================

@app.on_event("startup")
async def startup():
    """Server startup tasks."""
    print("\n" + "=" * 60)
    print("   JARVIS AI ASSISTANT - Server Starting...")
    print("=" * 60)
    print(f"   Dashboard: http://localhost:{os.getenv('PORT', 8000)}")
    print(f"   AI Engine: {'Gemini API [OK]' if ai_engine.is_configured else 'Demo Mode'}")
    print(f"   Weather:   {'API Ready [OK]' if weather_service.is_configured else 'Demo Mode'}")
    print(f"   News:      {'API Ready [OK]' if news_service.is_configured else 'Demo Mode'}")
    print("=" * 60 + "\n")


# ============================================================
# Run Server
# ============================================================

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "true").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )
