from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from typing import Dict, Any

from api.models.schemas import (
    BlogGenerationRequest,
    BlogGenerationResponse
)
from api.services.blog_service import BlogGenerationService

router = APIRouter(prefix="/api", tags=["blog"])

# Initialize service
blog_service = BlogGenerationService()


@router.post("/generate-blog")
async def generate_blog_stream(request: BlogGenerationRequest):
    """
    Generate a blog post with Server-Sent Events streaming.
    
    This endpoint provides real-time updates on the blog generation process,
    streaming progress through each step of the chain.
    
    **Usage with curl:**
    ```bash
    curl -X POST "http://localhost:8000/api/generate-blog" \
         -H "Content-Type: application/json" \
         -H "Accept: text/event-stream" \
         -d '{"topic": "Docker Containers", "target_audience": "developers"}'
    ```
    
    **Usage with JavaScript:**
    ```javascript
    const eventSource = new EventSource('/api/generate-blog');
    eventSource.onmessage = function(event) {
        const data = JSON.parse(event.data);
        console.log(data);
    };
    ```
    """
    try:
        return StreamingResponse(
            blog_service.generate_blog_stream(request),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Cache-Control"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Blog generation failed: {str(e)}")


@router.post("/generate-blog-sync", response_model=BlogGenerationResponse)
async def generate_blog_sync(request: BlogGenerationRequest) -> BlogGenerationResponse:
    """
    Generate a blog post synchronously (without streaming).
    
    This endpoint generates a complete blog post and returns the final result
    without streaming intermediate progress updates.
    
    **Usage:**
    ```bash
    curl -X POST "http://localhost:8000/api/generate-blog-sync" \
         -H "Content-Type: application/json" \
         -d '{"topic": "Docker Containers", "target_audience": "developers"}'
    ```
    """
    try:
        result = await blog_service.generate_blog(request)
        
        return BlogGenerationResponse(
            success=result["success"],
            blog_post=result.get("blog_post"),
            metadata=result.get("metadata"),
            error=result.get("error")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Blog generation failed: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    from datetime import datetime
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }