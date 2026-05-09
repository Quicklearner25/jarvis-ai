# 🤖 JARVIS AI — Android Assistant

> *Just A Rather Very Intelligent System*

A full-stack AI-powered Android assistant inspired by Iron Man's JARVIS, with voice commands, AI chat (Gemini API), device control, and a stunning Iron Man-themed UI.

![JARVIS AI](https://img.shields.io/badge/AI-Gemini%20Powered-00D4FF?style=for-the-badge&logo=google&logoColor=white)
![Flutter](https://img.shields.io/badge/Flutter-3.41-02569B?style=for-the-badge&logo=flutter&logoColor=white)
![Python](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=python&logoColor=white)

---

## ⚡ Features

| Feature | Status |
|---------|--------|
| 🎤 Voice commands (Speech-to-Text) | ✅ |
| 🗣️ JARVIS speaks back (TTS) | ✅ |
| 🤖 AI Chat (Gemini API) | ✅ |
| ☁️ Weather & 📰 News | ✅ |
| 📱 Open apps, make calls | ✅ |
| 💡 Flashlight, camera control | ✅ |
| 🖥️ PC remote control from phone | ✅ |
| 🧠 Conversational memory | ✅ |
| ⏰ Task scheduler & reminders | ✅ |
| 👁️ Computer vision (OpenCV) | ✅ |
| 🏠 Smart home automation | ✅ |
| 🎨 Iron Man themed UI | ✅ |

## 🏗️ Architecture

```
📱 Flutter Android App
        ↓ HTTP/REST
⚡ FastAPI Python Backend
        ↓
🧠 Gemini AI + Command Processor
        ↓
🔧 Service Layer (Weather, News, PC Control, Vision, etc.)
```

## 📁 Project Structure

```
jarvis-ai/
├── backend/                  ← Python FastAPI server
│   ├── main.py              ← Main server (20+ API endpoints)
│   ├── ai_engine.py         ← Gemini AI chat engine
│   ├── command_processor.py ← NLP command parser (30+ commands)
│   └── services/            ← 8 service modules
│       ├── weather.py       ← OpenWeatherMap integration
│       ├── news.py          ← NewsAPI integration
│       ├── device_control.py← Device hardware control
│       ├── memory.py        ← Persistent conversation memory
│       ├── task_scheduler.py← Reminders & scheduled tasks
│       ├── pc_control.py    ← Remote PC control
│       ├── vision.py        ← Face/gesture recognition
│       └── automation.py    ← Auto-reply & smart home
│
├── jarvis_app/               ← Flutter Android app
│   ├── lib/
│   │   ├── main.dart        ← App entry point
│   │   ├── theme/           ← Iron Man dark theme
│   │   ├── providers/       ← State management
│   │   ├── screens/         ← Splash + Home screens
│   │   ├── widgets/         ← ChatBubble, VoiceButton, QuickActions
│   │   └── services/        ← Backend API connector
│   └── android/             ← Android config + permissions
│
├── dashboard/                ← Web dashboard (HTML/CSS/JS)
│   ├── index.html
│   ├── css/styles.css
│   └── js/app.js
│
└── releases/                 ← Pre-built APKs
    └── jarvis-arm64-v8a-release.apk
```

## 🚀 Quick Start

### 1. Backend Setup
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Add your Gemini API key to .env
python main.py
```

### 2. Get Your Free Gemini API Key
→ [makersuite.google.com/app/apikey](https://makersuite.google.com/app/apikey)

### 3. Install the App
- Download the APK from the [Releases](releases/) folder
- Install on your Android device
- Update the backend IP in `jarvis_app/lib/services/api_service.dart`

### 4. (Optional) Build from Source
```bash
cd jarvis_app
flutter pub get
flutter build apk --release
```

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Android App | Flutter 3.41 + Dart |
| AI Brain | Google Gemini API |
| Backend | Python + FastAPI |
| Voice | SpeechToText + FlutterTTS |
| Database | JSON file storage |
| Vision | OpenCV + MediaPipe |

## 📸 Screenshots

*Arc reactor boot animation → AI-powered chat interface with Iron Man dark theme*

## 📄 License

This project is for educational purposes. Built by **Ashish** as a B.Tech portfolio project.

---

*"I am JARVIS. Just A Rather Very Intelligent System. How may I assist you today?"*
