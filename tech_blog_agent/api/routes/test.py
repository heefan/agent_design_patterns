import time
import asyncio
from fastapi import APIRouter, HTTPException
from typing import Dict, Any

from agents.client_factory import ClientFactory
from agents.researcher import TopicResearchAgent
from agents.outliner import ContentOutlinerAgent
from agents.writer import ContentWriterAgent
from agents.seo_optimizer import SEOOptimizerAgent
from agents.reviewer import FinalReviewerAgent
from chains.base import ChainContext
from api.models.schemas import (
    ClientInfoResponse,
    StepTestRequest,
    StepTestResponse
)

router = APIRouter(prefix="/api/test", tags=["testing"])


@router.get("/client-info", response_model=ClientInfoResponse)
async def get_client_info():
    """
    Get information about the current AI client configuration.
    
    Useful for debugging and confirming which API is being used.
    """
    try:
        info = ClientFactory.get_client_info()
        
        return ClientInfoResponse(
            client_type=info["type"],
            mode=info["mode"],
            api_key_set=info.get("api_key_set"),
            project_id=info.get("project_id"),
            description=info["description"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get client info: {str(e)}")


@router.post("/generate-step", response_model=StepTestResponse)
async def test_individual_step(request: StepTestRequest):
    """
    Test an individual chain step for debugging.
    
    **Available steps:**
    - `researcher` - Topic research and analysis
    - `outliner` - Content outline generation
    - `writer` - Content writing
    - `seo_optimizer` - SEO optimization
    - `reviewer` - Final review and polish
    
    **Usage:**
    ```bash
    curl -X POST "http://localhost:8000/api/test/generate-step" \
         -H "Content-Type: application/json" \
         -d '{
           "step": "researcher",
           "topic": "Docker Containers",
           "target_audience": "developers"
         }'
    ```
    """
    start_time = time.time()
    
    try:
        # Initialize client
        client = ClientFactory.create_client()
        
        # Create context
        context = ChainContext(
            topic=request.topic,
            target_audience=request.target_audience,
            style_guide="professional and engaging",
            word_count_target=1500,
            seo_keywords=[]
        )
        
        # Map step names to agent classes
        agent_map = {
            "researcher": TopicResearchAgent,
            "outliner": ContentOutlinerAgent,
            "writer": ContentWriterAgent,
            "seo_optimizer": SEOOptimizerAgent,
            "reviewer": FinalReviewerAgent
        }
        
        if request.step not in agent_map:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid step '{request.step}'. Available steps: {list(agent_map.keys())}"
            )
        
        # Create and execute agent
        agent_class = agent_map[request.step]
        agent = agent_class(client)
        
        # For non-research steps, we need to add mock previous step outputs
        if request.step != "researcher":
            context.step_outputs = _get_mock_context_for_step(request.step)
        
        if not agent.validate_input(context):
            raise HTTPException(
                status_code=400,
                detail=f"Input validation failed for step '{request.step}'"
            )
        
        # Execute the step
        result = await agent.execute(context)
        execution_time = time.time() - start_time
        
        if result.status.value == "completed":
            return StepTestResponse(
                success=True,
                step=request.step,
                result=result.output.get("research_analysis") if request.step == "researcher" 
                       else result.output.get("content_outline") if request.step == "outliner"
                       else result.output.get("blog_content") if request.step == "writer"
                       else result.output.get("seo_optimized_content") if request.step == "seo_optimizer"
                       else result.output.get("final_blog_post") if request.step == "reviewer"
                       else str(result.output),
                execution_time=execution_time
            )
        else:
            return StepTestResponse(
                success=False,
                step=request.step,
                error=result.error,
                execution_time=execution_time
            )
            
    except HTTPException:
        raise
    except Exception as e:
        execution_time = time.time() - start_time
        return StepTestResponse(
            success=False,
            step=request.step,
            error=str(e),
            execution_time=execution_time
        )


@router.get("/ping")
async def ping():
    """Simple ping endpoint for testing API connectivity"""
    return {"message": "pong", "timestamp": time.time()}


@router.get("/simulate-sse")
async def simulate_sse():
    """
    Simulate Server-Sent Events for testing SSE connectivity.
    
    **Usage:**
    ```bash
    curl -H "Accept: text/event-stream" "http://localhost:8000/api/test/simulate-sse"
    ```
    """
    from fastapi.responses import StreamingResponse
    import json
    
    async def generate_events():
        for i in range(5):
            event_data = {
                "type": "test",
                "message": f"Test event {i + 1}",
                "timestamp": time.time()
            }
            yield f"data: {json.dumps(event_data)}\n\n"
            await asyncio.sleep(1)
        
        # Final event
        final_data = {
            "type": "complete",
            "message": "SSE test completed",
            "timestamp": time.time()
        }
        yield f"data: {json.dumps(final_data)}\n\n"
    
    return StreamingResponse(
        generate_events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive"
        }
    )


def _get_mock_context_for_step(step: str) -> Dict[str, Any]:
    """Generate mock context data for testing individual steps"""
    
    mock_data = {
        "outliner": {
            "research_analysis": """
            TOPIC ANALYSIS:
            - Docker containers are highly relevant for modern software development
            - Key subtopics: containerization basics, Docker commands, best practices
            - Common questions: What are containers? How do they differ from VMs?
            
            TARGET AUDIENCE ANALYSIS:
            - Primary audience: Software developers (beginner to intermediate)
            - Knowledge level: Basic understanding of software development
            - Pain points: Deployment complexity, environment consistency
            
            COMPETITIVE LANDSCAPE:
            - Many Docker tutorials exist but often too technical for beginners
            - Opportunity: Create practical, step-by-step guide
            
            SEARCH INTENT:
            - People search for "docker tutorial", "what is docker", "docker vs vm"
            - Long-tail keywords: "docker for beginners", "docker container tutorial"
            """
        },
        "writer": {
            "research_analysis": "Mock research analysis...",
            "content_outline": """
            # Docker Containers: A Beginner's Guide
            
            ## Introduction
            - Hook: Docker has revolutionized software deployment
            - Problem: Development environment inconsistencies
            - Preview: Learn containers, basic commands, best practices
            
            ## What Are Docker Containers?
            - Definition and core concepts
            - Containers vs Virtual Machines
            - Benefits: portability, efficiency, scalability
            
            ## Getting Started with Docker
            - Installation process
            - Basic Docker commands
            - Your first container
            
            ## Best Practices
            - Container design principles
            - Security considerations
            - Performance optimization
            
            ## Conclusion
            - Summary of key benefits
            - Next steps for learning
            - Call-to-action: Try Docker today
            """
        },
        "seo_optimizer": {
            "research_analysis": "Mock research analysis...",
            "content_outline": "Mock content outline...",
            "blog_content": """
            # Docker Containers: A Beginner's Guide
            
            Docker has revolutionized how we develop and deploy applications...
            
            ## What Are Docker Containers?
            
            Docker containers are lightweight, portable units that package applications...
            
            ## Getting Started with Docker
            
            To get started with Docker, you'll need to install it on your system...
            
            ## Best Practices
            
            When working with Docker containers, follow these best practices...
            
            ## Conclusion
            
            Docker containers offer a powerful solution for modern application deployment...
            """
        },
        "reviewer": {
            "research_analysis": "Mock research analysis...",
            "content_outline": "Mock content outline...",
            "blog_content": "Mock blog content...",
            "seo_optimized_content": """
            # Docker Containers: A Complete Beginner's Guide to Containerization
            
            Meta Description: Learn Docker containers from scratch. Discover what containers are, how they work, and why they're essential for modern software development.
            
            Docker has revolutionized how we develop, ship, and run applications...
            
            ## What Are Docker Containers? Understanding Containerization
            
            Docker containers are lightweight, portable units that package applications...
            
            ## Getting Started with Docker: Installation and First Steps
            
            To get started with Docker containerization, you'll need to install it...
            
            ## Docker Best Practices for Production
            
            When working with Docker containers in production environments...
            
            ## Conclusion: Why Docker Containers Matter
            
            Docker containers offer a powerful solution for modern application deployment...
            
            **Keywords used**: docker, containers, containerization, docker tutorial
            **Internal links**: [Container orchestration], [Docker security]
            """
        }
    }
    
    return mock_data.get(step, {})