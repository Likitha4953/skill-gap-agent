import os
from google import genai
from google.genai import types
from config.settings import settings
import json

class LLMService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.client = None
        if self.api_key and self.api_key != "your_gemini_api_key_here":
            self.client = genai.Client(api_key=self.api_key)
            
    def is_available(self):
        return self.client is not None

    def generate_json(self, prompt: str, schema: dict = None) -> dict:
        if not self.is_available():
            raise Exception("Gemini API key is not configured.")
        
        config_kwargs = {
            "response_mime_type": "application/json",
            "temperature": 0.1
        }
        if schema:
            config_kwargs["response_schema"] = schema

        config = types.GenerateContentConfig(**config_kwargs)

        response = self.client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=config,
        )
        
        try:
            return json.loads(response.text)
        except json.JSONDecodeError:
            print("Failed to parse JSON response from LLM.")
            return {}

llm_service = LLMService()
