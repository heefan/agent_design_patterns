from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from pydantic import BaseModel
from enum import Enum


class ChainStepStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class ChainStepResult(BaseModel):
    status: ChainStepStatus
    output: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = {}


class ChainContext(BaseModel):
    topic: str
    target_audience: Optional[str] = None
    style_guide: Optional[str] = None
    seo_keywords: Optional[list[str]] = None
    word_count_target: Optional[int] = 1500
    step_outputs: Dict[str, Any] = {}


class BaseChainStep(ABC):
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    @abstractmethod
    async def execute(self, context: ChainContext) -> ChainStepResult:
        pass
    
    @abstractmethod
    def validate_input(self, context: ChainContext) -> bool:
        pass


class BaseAgent(BaseChainStep):
    def __init__(self, name: str, description: str, model_name: str = "gemini-1.5-pro"):
        super().__init__(name, description)
        self.model_name = model_name
    
    def _build_prompt(self, context: ChainContext, template: str) -> str:
        return template.format(
            topic=context.topic,
            target_audience=context.target_audience or "general tech audience",
            style_guide=context.style_guide or "professional and engaging",
            word_count=context.word_count_target,
            **context.step_outputs
        )


class ChainOrchestrator:
    def __init__(self, steps: list[BaseChainStep]):
        self.steps = steps
        self.current_step_index = 0
    
    async def execute_chain(self, context: ChainContext) -> ChainContext:
        for i, step in enumerate(self.steps):
            self.current_step_index = i
            
            if not step.validate_input(context):
                result = ChainStepResult(
                    status=ChainStepStatus.FAILED,
                    error=f"Input validation failed for step: {step.name}"
                )
            else:
                try:
                    result = await step.execute(context)
                except Exception as e:
                    result = ChainStepResult(
                        status=ChainStepStatus.FAILED,
                        error=str(e)
                    )
            
            if result.status == ChainStepStatus.FAILED:
                print(f"❌ Step '{step.name}' failed: {result.error}")
                break
            elif result.status == ChainStepStatus.COMPLETED:
                print(f"✅ Step '{step.name}' completed successfully")
                if result.output:
                    context.step_outputs.update(result.output)
            
        return context