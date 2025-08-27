from chains.base import BaseAgent, ChainContext, ChainStepResult, ChainStepStatus
from typing import Union
from agents.vertex_ai_client import VertexAIClient
from agents.gemini_api_client import GeminiAPIClient


class ContentOutlinerAgent(BaseAgent):
    def __init__(self, ai_client: Union[VertexAIClient, GeminiAPIClient]):
        super().__init__(
            name="Content Outliner",
            description="Creates structured blog post outlines based on research"
        )
        self.ai_client = ai_client
    
    def validate_input(self, context: ChainContext) -> bool:
        return "research_analysis" in context.step_outputs
    
    async def execute(self, context: ChainContext) -> ChainStepResult:
        prompt_template = """
Based on the research analysis below, create a comprehensive blog post outline for "{topic}".

RESEARCH ANALYSIS:
{research_analysis}

TARGET SPECIFICATIONS:
- Target audience: {target_audience}
- Writing style: {style_guide}
- Target word count: {word_count} words

Please create a detailed outline with:

1. BLOG POST TITLE:
   - Compelling, SEO-friendly title
   - Alternative title options

2. META DESCRIPTION:
   - 150-160 character meta description
   - Include primary keywords

3. DETAILED OUTLINE:
   - Introduction (hook, problem statement, preview)
   - Main sections with subsections
   - Key points to cover in each section
   - Examples, case studies, or data to include
   - Conclusion (summary, call-to-action)

4. CONTENT STRATEGY:
   - Primary and secondary keywords to target
   - Internal linking opportunities
   - Visual content suggestions (charts, images, code examples)

5. ENGAGEMENT ELEMENTS:
   - Questions to ask readers
   - Interactive elements
   - Social sharing hooks

Make the outline actionable and specific. Each section should have clear objectives and key points to cover.
"""
        
        prompt = self._build_prompt(context, prompt_template)
        
        try:
            outline_output = await self.ai_client.generate_content(
                model_name=self.model_name,
                prompt=prompt,
                temperature=0.4,
                max_tokens=2000
            )
            
            return ChainStepResult(
                status=ChainStepStatus.COMPLETED,
                output={
                    "content_outline": outline_output,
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
                error=f"Outline generation failed: {str(e)}"
            )