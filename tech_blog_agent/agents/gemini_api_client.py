import os
from typing import Optional
import google.generativeai as genai


class GeminiAPIClient:
    """Direct Google Gemini API client for local testing without cloud setup"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        
        if not self.api_key:
            raise ValueError(
                "Gemini API key is required. Set GEMINI_API_KEY environment variable "
                "or get one from https://makersuite.google.com/app/apikey"
            )
        
        genai.configure(api_key=self.api_key)
    
    def get_model(self, model_name: str = "gemini-1.5-pro") -> genai.GenerativeModel:
        # Map Vertex AI model names to Gemini API model names
        model_mapping = {
            "gemini-1.5-pro": "gemini-1.5-pro",
            "gemini-1.5-flash": "gemini-1.5-flash",
            "gemini-pro": "gemini-1.5-pro"
        }
        
        api_model_name = model_mapping.get(model_name, model_name)
        return genai.GenerativeModel(api_model_name)
    
    async def generate_content(self, model_name: str, prompt: str, **kwargs) -> str:
        model = self.get_model(model_name)
        
        generation_config = genai.types.GenerationConfig(
            temperature=kwargs.get("temperature", 0.7),
            max_output_tokens=kwargs.get("max_tokens", 2048),
            top_p=kwargs.get("top_p", 0.8),
            top_k=kwargs.get("top_k", 40)
        )
        
        try:
            response = await model.generate_content_async(
                prompt,
                generation_config=generation_config
            )
            
            return response.text
            
        except Exception as e:
            if "API_KEY" in str(e):
                raise ValueError(
                    f"API key error: {e}\n"
                    "Get your API key from https://makersuite.google.com/app/apikey"
                )
            raise e