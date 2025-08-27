import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from api.routes import blog, test

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Tech Blog Writer Agent API",
    description="""
    A sophisticated AI-powered blog writing system using Google's Gemini models and the chain design pattern.
    
    ## Features
    
    * **Chain Design Pattern** - Sequential 5-step workflow with quality gates
    * **Real-time Streaming** - Server-Sent Events for live progress updates
    * **Dual AI Support** - Local testing with Gemini API or production with Vertex AI
    * **Quality Validation** - Automated checks between each step
    * **SEO Optimization** - Built-in search engine optimization
    
    ## Chain Steps
    
    1. **Topic Research & Analysis** - Analyzes topic relevance and audience
    2. **Content Outline Generation** - Creates structured blog outline
    3. **Content Writing** - Writes engaging, well-structured content
    4. **SEO Optimization** - Optimizes for search engines and readability
    5. **Final Review & Polish** - Grammar, quality check, and final polish
    
    ## Usage
    
    ### For Next.js Integration:
    ```javascript
    // Server-side API call in Next.js
    const response = await fetch('http://localhost:8000/api/generate-blog-sync', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            topic: "Docker Containers",
            target_audience: "developers",
            word_count_target: 1500
        })
    });
    ```
    
    ### For Real-time Streaming:
    ```javascript
    const eventSource = new EventSource('/api/generate-blog');
    eventSource.onmessage = function(event) {
        const data = JSON.parse(event.data);
        // Handle progress updates, step completions, and final result
    };
    ```
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(blog.router)
app.include_router(test.router)


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Tech Blog Writer Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "generate_blog_stream": "/api/generate-blog",
            "generate_blog_sync": "/api/generate-blog-sync",
            "health": "/api/health",
            "client_info": "/api/test/client-info",
            "test_step": "/api/test/generate-step"
        }
    }


@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    print("🚀 Tech Blog Writer Agent API is starting up...")
    
    # Check environment configuration
    use_gemini = os.getenv("USE_GEMINI_API", "false").lower() == "true"
    
    if use_gemini:
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            print("🔑 Using Gemini API for local testing")
        else:
            print("⚠️  GEMINI_API_KEY not found!")
    else:
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        if project_id:
            print(f"☁️  Using Vertex AI with project: {project_id}")
        else:
            print("⚠️  GOOGLE_CLOUD_PROJECT not found!")
    
    print("✅ API is ready to serve requests!")


if __name__ == "__main__":
    import uvicorn
    
    # Get configuration from environment
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "true").lower() == "true"
    
    print(f"🌐 Starting server at http://{host}:{port}")
    print(f"📖 API Documentation: http://{host}:{port}/docs")
    
    uvicorn.run(
        "api.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )