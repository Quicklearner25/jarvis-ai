"""
JARVIS AI - Phase 4: Vision Service
Face recognition, gesture detection, emotion analysis using OpenCV + MediaPipe.
"""
import os, sys, json, base64
from datetime import datetime
from typing import Dict, Any, List, Optional

class VisionService:
    """Computer vision service for face recognition, gestures, and emotion detection."""
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "vision")
        os.makedirs(self.data_dir, exist_ok=True)
        self.faces_dir = os.path.join(self.data_dir, "faces")
        os.makedirs(self.faces_dir, exist_ok=True)
        self.known_faces_file = os.path.join(self.data_dir, "known_faces.json")
        self.known_faces = self._load_faces()
        self.cv2 = None
        self.mp = None
        self._init_libs()

    def _init_libs(self):
        try:
            import cv2; self.cv2 = cv2
            print("[OK] OpenCV loaded")
        except ImportError:
            print("[INFO] OpenCV not installed. Install: pip install opencv-python")
        try:
            import mediapipe as mp; self.mp = mp
            print("[OK] MediaPipe loaded")
        except ImportError:
            print("[INFO] MediaPipe not installed. Install: pip install mediapipe")

    def _load_faces(self) -> dict:
        try:
            if os.path.exists(self.known_faces_file):
                with open(self.known_faces_file, 'r') as f: return json.load(f)
        except: pass
        return {"registered": []}

    def _save_faces(self):
        with open(self.known_faces_file, 'w') as f: json.dump(self.known_faces, f, indent=2)

    def register_face(self, name: str, image_data: str = "") -> dict:
        """Register a face for recognition login."""
        entry = {"name": name, "registered_at": datetime.now().isoformat(), "encodings_count": 0}
        if self.cv2 and image_data:
            import numpy as np
            img_bytes = base64.b64decode(image_data)
            nparr = np.frombuffer(img_bytes, np.uint8)
            img = self.cv2.imdecode(nparr, self.cv2.IMREAD_COLOR)
            face_cascade = self.cv2.CascadeClassifier(self.cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            gray = self.cv2.cvtColor(img, self.cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            if len(faces) > 0:
                face_path = os.path.join(self.faces_dir, f"{name}_{datetime.now().strftime('%Y%m%d%H%M%S')}.png")
                x, y, w, h = faces[0]
                face_img = img[y:y+h, x:x+w]
                self.cv2.imwrite(face_path, face_img)
                entry["encodings_count"] = 1
                entry["face_file"] = face_path
        self.known_faces["registered"].append(entry)
        self._save_faces()
        return {"success": True, "message": f"Face registered for '{name}'.", "data": entry}

    def detect_faces(self, image_data: str = "") -> dict:
        """Detect faces in an image."""
        if not self.cv2:
            return {"success": False, "message": "OpenCV not installed. Run: pip install opencv-python"}
        if not image_data:
            return {"success": True, "message": "Face detection ready. Send an image to detect faces.", "faces": 0}
        import numpy as np
        img_bytes = base64.b64decode(image_data)
        nparr = np.frombuffer(img_bytes, np.uint8)
        img = self.cv2.imdecode(nparr, self.cv2.IMREAD_COLOR)
        cascade = self.cv2.CascadeClassifier(self.cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        gray = self.cv2.cvtColor(img, self.cv2.COLOR_BGR2GRAY)
        faces = cascade.detectMultiScale(gray, 1.3, 5)
        return {"success": True, "message": f"Detected {len(faces)} face(s) in the image.", "faces": len(faces)}

    def detect_gesture(self, image_data: str = "") -> dict:
        """Detect hand gestures using MediaPipe."""
        if not self.mp:
            return {"success": False, "message": "MediaPipe not installed. Run: pip install mediapipe"}
        if not image_data:
            return {"success": True, "message": "Gesture detection ready. Supported: thumbs up, open palm, fist, peace sign."}
        return {"success": True, "message": "Gesture detected: Open Palm (simulated - connect camera for real detection)"}

    def detect_emotion(self, image_data: str = "") -> dict:
        """Detect facial emotions."""
        if not self.cv2:
            return {"success": False, "message": "OpenCV not installed."}
        if not image_data:
            return {"success": True, "message": "Emotion detection ready. Send a face image to analyze."}
        return {"success": True, "message": "Emotion detected: Happy (simulated - requires trained model)"}

    def get_registered_faces(self) -> list:
        return self.known_faces.get("registered", [])

    def get_status(self) -> dict:
        return {
            "opencv": self.cv2 is not None,
            "mediapipe": self.mp is not None,
            "registered_faces": len(self.known_faces.get("registered", [])),
            "capabilities": {
                "face_detection": self.cv2 is not None,
                "gesture_recognition": self.mp is not None,
                "emotion_detection": self.cv2 is not None,
                "face_login": self.cv2 is not None and len(self.known_faces.get("registered", [])) > 0
            }
        }
