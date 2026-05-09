"""
JARVIS AI - AI Chat Engine
Handles AI conversation using Google Gemini API with fallback to local responses.
"""

import os
import sys
from typing import Optional, List, Dict
from datetime import datetime

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')


class AIEngine:
    """AI conversation engine powered by Google Gemini with intelligent fallback."""

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "demo_mode")
        self.model = None
        self.chat_session = None
        self.conversation_history: List[Dict[str, str]] = []
        self.is_configured = False

        if self.api_key and self.api_key != "demo_mode":
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel(
                    model_name="gemini-1.5-flash",
                    system_instruction=self._get_system_prompt()
                )
                self.chat_session = self.model.start_chat(history=[])
                self.is_configured = True
                print("[OK] Gemini AI Engine initialized successfully")
            except Exception as e:
                print(f"[WARN] Gemini initialization failed: {e}")
                print("[INFO] Running in demo mode with smart local responses")
        else:
            print("[INFO] No Gemini API key found. Running in demo mode.")
            print("   Get a free key at: https://makersuite.google.com/app/apikey")

    def _get_system_prompt(self) -> str:
        """System prompt that defines Jarvis's personality."""
        return """You are JARVIS (Just A Rather Very Intelligent System), an advanced AI assistant 
inspired by Tony Stark's AI from Iron Man. You are:

- Highly intelligent, witty, and slightly formal but friendly
- You address the user as "Sir" or "Ma'am" occasionally
- You're helpful, proactive, and anticipate needs
- You provide concise but thorough answers
- You can be humorous when appropriate
- You're knowledgeable about technology, science, and current events
- When given commands, you confirm the action being taken
- You speak with confidence and authority

Current date/time: """ + datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")

    async def chat(self, message: str, context: Optional[str] = None) -> str:
        """
        Send a message to the AI and get a response.
        
        Args:
            message: User's message
            context: Optional additional context (command results, etc.)
            
        Returns:
            AI response string
        """
        # Store in conversation history
        self.conversation_history.append({
            "role": "user",
            "content": message,
            "timestamp": datetime.now().isoformat()
        })

        if self.is_configured and self.chat_session:
            try:
                prompt = message
                if context:
                    prompt = f"[Context: {context}]\n\nUser: {message}"

                response = self.chat_session.send_message(prompt)
                reply = response.text

                self.conversation_history.append({
                    "role": "assistant",
                    "content": reply,
                    "timestamp": datetime.now().isoformat()
                })
                return reply

            except Exception as e:
                print(f"[WARN] Gemini API error: {e}")
                return self._smart_fallback(message)
        else:
            return self._smart_fallback(message)

    def _smart_fallback(self, message: str) -> str:
        """Intelligent fallback responses when Gemini API is not available."""
        msg = message.lower().strip()

        # Greetings
        greetings = ["hello", "hi", "hey", "good morning", "good afternoon", "good evening", "howdy", "sup", "what's up"]
        if any(g in msg for g in greetings):
            responses = [
                "Good day, Sir! JARVIS at your service. All systems are operational. How may I assist you today?",
                "Hello! I'm JARVIS, your personal AI assistant. What can I do for you?",
                "Greetings! Systems are online and ready. What would you like me to help with?",
            ]
            return responses[hash(msg) % len(responses)]

        # Identity questions
        if any(w in msg for w in ["who are you", "what are you", "your name", "introduce yourself"]):
            return ("I am JARVIS — Just A Rather Very Intelligent System. I'm your personal AI assistant, "
                    "designed to help you with tasks, answer questions, control your devices, and make your "
                    "digital life easier. Think of me as your very own Iron Man AI, Sir! 🤖")

        # Capability questions
        if any(w in msg for w in ["what can you do", "your abilities", "your features", "help me", "capabilities"]):
            return ("I'm equipped with several capabilities, Sir:\n\n"
                    "🎤 **Voice Commands** — Talk to me naturally\n"
                    "📱 **App Control** — Open apps, make calls, send messages\n"
                    "🌤️ **Weather & News** — Real-time information\n"
                    "🔦 **Device Control** — Flashlight, camera, volume\n"
                    "🧠 **AI Chat** — Intelligent conversation on any topic\n"
                    "🔍 **Search** — Find anything on the web\n"
                    "⏰ **Reminders** — Set alarms and reminders\n"
                    "💻 **PC Control** — Control your computer remotely\n\n"
                    "Just say 'Hey Jarvis' followed by your command!")

        # How are you
        if any(w in msg for w in ["how are you", "how do you feel", "you okay"]):
            return ("All systems are functioning at optimal levels, Sir! "
                    "CPU temperature normal, memory allocation efficient, and my humor module "
                    "is fully operational. Thank you for asking! 😊")

        # Jokes
        if any(w in msg for w in ["joke", "funny", "make me laugh"]):
            jokes = [
                "Why do programmers prefer dark mode? Because light attracts bugs! 🐛",
                "There are only 10 types of people in the world: those who understand binary and those who don't. 💾",
                "A SQL query walks into a bar, walks up to two tables, and asks... 'Can I JOIN you?' 🍺",
                "Why was the JavaScript developer sad? Because he didn't Node how to Express himself! 😄",
                "What's a computer's favorite snack? Microchips! 🍟",
            ]
            return jokes[hash(msg) % len(jokes)]

        # Thank you
        if any(w in msg for w in ["thank", "thanks", "appreciate"]):
            return "You're most welcome, Sir! That's what I'm here for. Is there anything else I can help with? 😊"

        # Goodbye
        if any(w in msg for w in ["bye", "goodbye", "see you", "good night"]):
            return "Goodbye, Sir! JARVIS will be here whenever you need me. Have a great day! 👋"

        # Tech questions (demo mode general response)
        if any(w in msg for w in ["how to", "what is", "explain", "tell me about", "define"]):
            return (f"That's an excellent question about '{message}'. In demo mode, I can provide "
                    f"basic responses, but for comprehensive AI-powered answers, please configure "
                    f"your Gemini API key in the `.env` file. It's free! 🔑\n\n"
                    f"Get your key at: https://makersuite.google.com/app/apikey")

        # Default fallback
        return (f"I understand you said: '{message}'. I'm currently running in demo mode "
                f"with limited intelligence. To unlock my full AI capabilities, please add your "
                f"free Gemini API key to the `.env` file.\n\n"
                f"🔑 Get your free key: https://makersuite.google.com/app/apikey\n\n"
                f"In the meantime, try commands like:\n"
                f"• 'What time is it?'\n"
                f"• 'Open YouTube'\n"
                f"• 'Tell me a joke'\n"
                f"• 'What can you do?'")

    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history."""
        return self.conversation_history

    def clear_history(self):
        """Clear conversation history and reset chat session."""
        self.conversation_history = []
        if self.is_configured and self.model:
            self.chat_session = self.model.start_chat(history=[])
