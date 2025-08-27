import os
from typing import Optional
import vertexai
from vertexai.generative_models import GenerativeModel
from google.cloud import aiplatform


class VertexAIClient:
    def __init__(self, project_id: Optional[str] = None, location: str = "us-central1"):
        self.project_id = project_id or os.getenv("GOOGLE_CLOUD_PROJECT")
        self.location = location
        
        if not self.project_id:
            raise ValueError("Google Cloud Project ID is required. Set GOOGLE_CLOUD_PROJECT environment variable.")
        
        vertexai.init(project=self.project_id, location=self.location)
        aiplatform.init(project=self.project_id, location=self.location)
    
    def get_model(self, model_name: str = "gemini-1.5-pro") -> GenerativeModel:
        return GenerativeModel(model_name)
    
    async def generate_content(self, model_name: str, prompt: str, **kwargs) -> str:
        model = self.get_model(model_name)
        
        generation_config = {
            "temperature": kwargs.get("temperature", 0.7),
            "max_output_tokens": kwargs.get("max_tokens", 2048),
            "top_p": kwargs.get("top_p", 0.8),
            "top_k": kwargs.get("top_k", 40)
        }
        
        response = await model.generate_content_async(
            prompt,
            generation_config=generation_config
        )
        
        return response.text