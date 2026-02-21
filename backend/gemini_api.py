import requests
import json
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

class SketchFeatures:
    def __init__(self):
        self.response_text = ""
        self.gender_age = ""
        self.head_shape = ""
        self.hair_style = ""
        self.eye_type = ""
        self.eyebrow_type = ""
        self.nose_type = ""
        self.lip_type = ""
        self.facial_hair = ""
        self.is_error = False

    def has_features(self):
        return any([
            self.head_shape, self.hair_style, self.eye_type,
            self.eyebrow_type, self.nose_type, self.lip_type,
            self.facial_hair
        ])

class GeminiAPI:
    API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
    MODEL_NAME = "google/gemini-2.0-flash-001"
    API_URL = "https://openrouter.ai/api/v1/chat/completions"

    @staticmethod
    def send_message(user_message: str, conversation_history: str) -> str:
        try:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {GeminiAPI.API_KEY}",
                "HTTP-Referer": "https://hawkeye-forensic.app",
                "X-Title": "Hawkeye Forensic Sketch"
            }

            system_prompt = (
                "You are an AI assistant helping users create forensic face sketches. "
                "Extract facial features from user descriptions and respond in JSON format with these fields: "
                "gender_age (boy/girl/man/woman), "
                "head_shape (round/oval/square/heart/diamond/long/wide), "
                "hair_style (short/long/curly/bald/wavy/straight/spiky/medium), "
                "eye_type (small/medium/large/almond/round/narrow/wide), "
                "eyebrow_type (thick/thin/arched/straight/bushy/curved), "
                "nose_type (small/medium/large/pointed/flat/wide/narrow), "
                "lip_type (thin/medium/full/wide/small/thick), "
                "facial_hair (none/mustache/beard/goatee - NOTE: only for man/boy, set to 'none' for woman/girl), "
                "response_text (friendly message to user). "
                "Respond in JSON format with extracted features and a friendly message."
            )

            full_user_message = (
                f"Conversation History:\n{conversation_history}\n\n"
                f"User: {user_message}\n\n"
                "Respond in JSON format with extracted features and a friendly message."
            )

            payload = {
                "model": GeminiAPI.MODEL_NAME,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": full_user_message}
                ]
            }

            response = requests.post(GeminiAPI.API_URL, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if "choices" in data and len(data["choices"]) > 0:
                    return data["choices"][0]["message"]["content"]
            
            return GeminiAPI.create_error_response(f"API Error: {response.status_code} - {response.text}")

        except Exception as e:
            print(f"Gemini API Exception: {e}")
            return GeminiAPI.create_error_response(f"Error: {str(e)}")

    @staticmethod
    def create_error_response(message: str) -> str:
        return json.dumps({"response_text": message, "error": True})

    @staticmethod
    def parse_response(response_str: str) -> SketchFeatures:
        features = SketchFeatures()
        try:
            clean_response = response_str.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            if clean_response.startswith("```"):
                clean_response = clean_response[3:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]
            
            clean_response = clean_response.strip()
            
            data = json.loads(clean_response)
            
            features.response_text = data.get("response_text", "")
            features.gender_age = data.get("gender_age", "")
            features.head_shape = data.get("head_shape", "")
            features.hair_style = data.get("hair_style", "")
            features.eye_type = data.get("eye_type", "")
            features.eyebrow_type = data.get("eyebrow_type", "")
            features.nose_type = data.get("nose_type", "")
            features.lip_type = data.get("lip_type", "")
            features.facial_hair = data.get("facial_hair", "")
            features.is_error = data.get("error", False)
            
        except Exception as e:
            print(f"JSON Parse Error: {e}")
            features.response_text = "I couldn't understand that. Could you describe the face features more clearly?"
            features.isError = True
            
        return features
