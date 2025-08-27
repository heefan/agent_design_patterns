from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal
from enum import Enum


class BlogGenerationRequest(BaseModel):
    topic: str = Field(..., description="The main topic for the blog post")
    target_audience: Optional[str] = Field(None, description="Target audience for the blog (e.g., 'software developers')")
    style_guide: Optional[str] = Field(None, description="Writing style preference (e.g., 'professional and engaging')")
    word_count_target: Optional[int] = Field(1500, description="Target word count for the blog post", ge=500, le=5000)
    seo_keywords: Optional[List[str]] = Field(None, description="List of SEO keywords to include")


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running" 
    COMPLETED = "completed"
    FAILED = "failed"


class SSEEventType(str, Enum):
    PROGRESS = "progress"
    STEP_COMPLETE = "step_complete"
    FINAL = "final"
    ERROR = "error"


class ProgressEvent(BaseModel):
    type: Literal["progress"] = "progress"
    step: str = Field(..., description="Current step name")
    status: StepStatus = Field(..., description="Current step status")
    message: str = Field(..., description="Progress message")


class StepCompleteEvent(BaseModel):
    type: Literal["step_complete"] = "step_complete"
    step: str = Field(..., description="Completed step name")
    result: str = Field(..., description="Step output/result")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class FinalEvent(BaseModel):
    type: Literal["final"] = "final"
    blog_post: str = Field(..., description="Complete generated blog post")
    metadata: Dict[str, Any] = Field(..., description="Generation metadata")
    validation_results: List[Dict[str, Any]] = Field(..., description="Quality gate validation results")


class ErrorEvent(BaseModel):
    type: Literal["error"] = "error"
    error: str = Field(..., description="Error message")
    step: Optional[str] = Field(None, description="Step where error occurred")


class BlogGenerationResponse(BaseModel):
    success: bool = Field(..., description="Whether generation was successful")
    blog_post: Optional[str] = Field(None, description="Generated blog post content")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Generation metadata")
    error: Optional[str] = Field(None, description="Error message if failed")


class HealthResponse(BaseModel):
    status: Literal["healthy"] = "healthy"
    timestamp: str = Field(..., description="Current timestamp")
    version: str = Field("1.0.0", description="API version")


class ClientInfoResponse(BaseModel):
    client_type: str = Field(..., description="Type of AI client (gemini_api or vertex_ai)")
    mode: str = Field(..., description="Deployment mode (local_testing or production)")
    api_key_set: Optional[bool] = Field(None, description="Whether API key is configured")
    project_id: Optional[str] = Field(None, description="Google Cloud project ID if using Vertex AI")
    description: str = Field(..., description="Client description")


class StepTestRequest(BaseModel):
    step: str = Field(..., description="Step to test (researcher, outliner, writer, seo_optimizer, reviewer)")
    topic: str = Field(..., description="Topic for testing")
    target_audience: Optional[str] = Field("general tech audience", description="Target audience")


class StepTestResponse(BaseModel):
    success: bool = Field(..., description="Whether step execution was successful")
    step: str = Field(..., description="Step that was tested")
    result: Optional[str] = Field(None, description="Step output")
    error: Optional[str] = Field(None, description="Error message if failed")
    execution_time: float = Field(..., description="Execution time in seconds")