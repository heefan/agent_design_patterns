import os
from typing import Union
from agents.vertex_ai_client import VertexAIClient
from agents.gemini_api_client import GeminiAPIClient


class ClientFactory:
    """Factory to create the appropriate AI client based on configuration"""
    
    @staticmethod
    def create_client() -> Union[VertexAIClient, GeminiAPIClient]:
        """
        Creates the appropriate client based on environment variables:
        - If USE_GEMINI_API=true, creates GeminiAPIClient 
        - Otherwise, creates VertexAIClient (default for production)
        """
        use_gemini_api = os.getenv("USE_GEMINI_API", "false").lower() == "true"
        
        if use_gemini_api:
            print("🔑 Using Gemini API (local testing mode)")
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError(
                    "GEMINI_API_KEY is required when USE_GEMINI_API=true\n"
                    "Get your API key from: https://makersuite.google.com/app/apikey\n"
                    "Then set: export GEMINI_API_KEY=your_api_key_here"
                )
            return GeminiAPIClient(api_key=api_key)
        else:
            print("☁️  Using Vertex AI (production mode)")
            project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
            if not project_id:
                raise ValueError(
                    "GOOGLE_CLOUD_PROJECT is required for Vertex AI\n"
                    "Set: export GOOGLE_CLOUD_PROJECT=your-project-id\n"
                    "Or use local testing with: export USE_GEMINI_API=true"
                )
            return VertexAIClient(project_id=project_id)
    
    @staticmethod
    def get_client_info() -> dict:
        """Returns information about the current client configuration"""
        use_gemini_api = os.getenv("USE_GEMINI_API", "false").lower() == "true"
        
        if use_gemini_api:
            return {
                "type": "gemini_api",
                "mode": "local_testing",
                "api_key_set": bool(os.getenv("GEMINI_API_KEY")),
                "description": "Direct Gemini API access for local testing"
            }
        else:
            return {
                "type": "vertex_ai", 
                "mode": "production",
                "project_id": os.getenv("GOOGLE_CLOUD_PROJECT"),
                "description": "Google Cloud Vertex AI for production deployment"
            }