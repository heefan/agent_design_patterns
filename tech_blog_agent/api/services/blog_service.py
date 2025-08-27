import asyncio
import json
from typing import AsyncGenerator, Dict, Any
from datetime import datetime

from agents.client_factory import ClientFactory
from chains.blog_writer_chain import BlogWriterChain
from chains.base import ChainContext, ChainStepStatus
from validators.quality_gates import QualityGateValidator
from api.models.schemas import (
    BlogGenerationRequest,
    ProgressEvent,
    StepCompleteEvent,
    FinalEvent,
    ErrorEvent,
    SSEEventType
)


class BlogGenerationService:
    def __init__(self):
        self.ai_client = None
        self.blog_chain = None
        self.quality_validator = QualityGateValidator()
    
    def _initialize_client(self):
        """Initialize AI client and blog chain if not already done"""
        if self.ai_client is None:
            self.ai_client = ClientFactory.create_client()
            self.blog_chain = BlogWriterChain(self.ai_client)
    
    def _format_sse_event(self, event_type: str, data: Dict[str, Any]) -> str:
        """Format data as Server-Sent Event"""
        return f"event: {event_type}\ndata: {json.dumps(data)}\n\n"
    
    async def generate_blog_stream(
        self, request: BlogGenerationRequest
    ) -> AsyncGenerator[str, None]:
        """Generate blog post with SSE streaming updates"""
        
        try:
            # Initialize client
            self._initialize_client()
            
            # Send initial progress
            yield self._format_sse_event("progress", {
                "type": "progress",
                "step": "initialization",
                "status": "running",
                "message": "Initializing blog generation..."
            })
            
            # Create context
            context = ChainContext(
                topic=request.topic,
                target_audience=request.target_audience,
                style_guide=request.style_guide,
                word_count_target=request.word_count_target,
                seo_keywords=request.seo_keywords or []
            )
            
            # Execute each step with streaming updates
            step_names = [
                ("researcher", "Topic Research & Analysis"),
                ("outliner", "Content Outline Generation"),
                ("writer", "Content Writing"),
                ("seo_optimizer", "SEO Optimization"),
                ("reviewer", "Final Review & Polish")
            ]
            
            for i, (step_key, step_display_name) in enumerate(step_names):
                # Send step start notification
                yield self._format_sse_event("progress", {
                    "type": "progress",
                    "step": step_key,
                    "status": "running",
                    "message": f"Running {step_display_name}..."
                })
                
                # Execute the step
                agent = self.blog_chain.agents[i]
                
                if not agent.validate_input(context):
                    error_msg = f"Input validation failed for {step_display_name}"
                    yield self._format_sse_event("error", {
                        "type": "error",
                        "error": error_msg,
                        "step": step_key
                    })
                    return
                
                try:
                    result = await agent.execute(context)
                    
                    if result.status == ChainStepStatus.COMPLETED:
                        # Update context with results
                        if result.output:
                            context.step_outputs.update(result.output)
                        
                        # Send step completion
                        yield self._format_sse_event("step_complete", {
                            "type": "step_complete", 
                            "step": step_key,
                            "result": f"{step_display_name} completed successfully",
                            "metadata": result.metadata
                        })
                        
                        # Run quality gate validation
                        is_valid, message = self.quality_validator.validate_step(
                            step_key, context, result.output or {}
                        )
                        
                        if not is_valid:
                            yield self._format_sse_event("progress", {
                                "type": "progress",
                                "step": step_key,
                                "status": "completed",
                                "message": f"⚠️ Quality gate warning: {message}"
                            })
                        else:
                            yield self._format_sse_event("progress", {
                                "type": "progress",
                                "step": step_key,
                                "status": "completed",
                                "message": f"✅ {step_display_name} passed quality validation"
                            })
                    
                    else:
                        error_msg = f"{step_display_name} failed: {result.error}"
                        yield self._format_sse_event("error", {
                            "type": "error",
                            "error": error_msg,
                            "step": step_key
                        })
                        return
                        
                except Exception as e:
                    error_msg = f"Error in {step_display_name}: {str(e)}"
                    yield self._format_sse_event("error", {
                        "type": "error",
                        "error": error_msg,
                        "step": step_key
                    })
                    return
            
            # Run final quality validation
            yield self._format_sse_event("progress", {
                "type": "progress",
                "step": "validation",
                "status": "running",
                "message": "Running final quality validation..."
            })
            
            validation_results = self.quality_validator.get_all_validations(context)
            failed_validations = [v for v in validation_results if not v["valid"]]
            
            # Prepare final response
            final_blog_post = context.step_outputs.get("final_blog_post", "")
            
            metadata = {
                "topic": request.topic,
                "word_count": len(final_blog_post.split()) if final_blog_post else 0,
                "steps_completed": len([k for k in context.step_outputs.keys() if k != "step_name"]),
                "generation_timestamp": datetime.now().isoformat(),
                "client_info": ClientFactory.get_client_info()
            }
            
            if failed_validations:
                yield self._format_sse_event("progress", {
                    "type": "progress", 
                    "step": "validation",
                    "status": "completed",
                    "message": f"⚠️ {len(failed_validations)} quality gate(s) failed, but generation completed"
                })
            else:
                yield self._format_sse_event("progress", {
                    "type": "progress",
                    "step": "validation", 
                    "status": "completed",
                    "message": "✅ All quality gates passed!"
                })
            
            # Send final result
            yield self._format_sse_event("final", {
                "type": "final",
                "blog_post": final_blog_post,
                "metadata": metadata,
                "validation_results": validation_results
            })
            
        except Exception as e:
            yield self._format_sse_event("error", {
                "type": "error",
                "error": f"Blog generation failed: {str(e)}",
                "step": None
            })
    
    async def generate_blog(self, request: BlogGenerationRequest) -> Dict[str, Any]:
        """Generate blog post without streaming (for non-SSE requests)"""
        
        try:
            self._initialize_client()
            
            result = await self.blog_chain.generate_blog_post(
                topic=request.topic,
                target_audience=request.target_audience,
                style_guide=request.style_guide,
                word_count_target=request.word_count_target,
                seo_keywords=request.seo_keywords
            )
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "blog_post": None,
                "metadata": None
            }