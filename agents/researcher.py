from chains.base import BaseAgent, ChainContext, ChainStepResult, ChainStepStatus
from typing import Union
from agents.vertex_ai_client import VertexAIClient
from agents.gemini_api_client import GeminiAPIClient


class TopicResearchAgent(BaseAgent):
    def __init__(self, ai_client: Union[VertexAIClient, GeminiAPIClient]):
        super().__init__(
            name="Topic Researcher",
            description="Researches blog topics and analyzes target audience"
        )
        self.ai_client = ai_client
    
    def validate_input(self, context: ChainContext) -> bool:
        return bool(context.topic)
    
    async def execute(self, context: ChainContext) -> ChainStepResult:
        prompt_template = """
You are a expert tech blog researcher. Your task is to research the topic "{topic}" and provide comprehensive analysis.

Please provide:

1. TOPIC ANALYSIS:
   - Current relevance and trending status
   - Key subtopics and angles to cover
   - Common questions people have about this topic
   - Latest developments and news

2. TARGET AUDIENCE ANALYSIS:
   - Primary audience demographics
   - Their knowledge level (beginner/intermediate/advanced)
   - Pain points and interests
   - Preferred content style

3. COMPETITIVE LANDSCAPE:
   - Similar content that already exists
   - Content gaps and opportunities
   - Unique angles to pursue

4. SEARCH INTENT:
   - What people are searching for related to this topic
   - Long-tail keywords to target
   - Related topics and questions

Format your response as structured analysis with clear sections.
Focus on actionable insights for content creation.
"""
        
        prompt = self._build_prompt(context, prompt_template)
        
        try:
            research_output = await self.ai_client.generate_content(
                model_name=self.model_name,
                prompt=prompt,
                temperature=0.3,
                max_tokens=1500
            )
            
            return ChainStepResult(
                status=ChainStepStatus.COMPLETED,
                output={
                    "research_analysis": research_output,
                    "step_name": self.name
                },
                metadata={
                    "model_used": self.model_name,
                    "prompt_length": len(prompt)
                }
            )
            
        except Exception as e:
            return ChainStepResult(
                status=ChainStepStatus.FAILED,
                error=f"Research generation failed: {str(e)}"
            )