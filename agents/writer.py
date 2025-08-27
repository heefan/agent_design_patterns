from chains.base import BaseAgent, ChainContext, ChainStepResult, ChainStepStatus
from typing import Union
from agents.vertex_ai_client import VertexAIClient
from agents.gemini_api_client import GeminiAPIClient


class ContentWriterAgent(BaseAgent):
    def __init__(self, ai_client: Union[VertexAIClient, GeminiAPIClient]):
        super().__init__(
            name="Content Writer",
            description="Writes engaging blog content based on the approved outline"
        )
        self.ai_client = ai_client
    
    def validate_input(self, context: ChainContext) -> bool:
        return "content_outline" in context.step_outputs
    
    async def execute(self, context: ChainContext) -> ChainStepResult:
        prompt_template = """
Write a comprehensive, engaging blog post about "{topic}" based on the outline below.

CONTENT OUTLINE:
{content_outline}

WRITING GUIDELINES:
- Target audience: {target_audience}
- Writing style: {style_guide}
- Target length: {word_count} words
- Tone: Professional yet approachable
- Include practical examples and actionable insights

CONTENT REQUIREMENTS:
1. Compelling introduction that hooks the reader
2. Well-structured sections with clear headings
3. Use bullet points and numbered lists for readability
4. Include relevant examples, code snippets, or case studies
5. Add transitional sentences between sections
6. Strong conclusion with clear next steps or call-to-action

FORMATTING:
- Use markdown formatting
- Include proper heading hierarchy (H1, H2, H3)
- Bold important concepts
- Use code blocks for technical examples
- Add line breaks for readability

SEO CONSIDERATIONS:
- Naturally integrate keywords from the research
- Use descriptive subheadings
- Include relevant internal linking suggestions [Link: topic name]

Write the complete blog post now. Make it informative, engaging, and valuable to the target audience.
"""
        
        prompt = self._build_prompt(context, prompt_template)
        
        try:
            blog_content = await self.ai_client.generate_content(
                model_name=self.model_name,
                prompt=prompt,
                temperature=0.6,
                max_tokens=4000
            )
            
            return ChainStepResult(
                status=ChainStepStatus.COMPLETED,
                output={
                    "blog_content": blog_content,
                    "step_name": self.name
                },
                metadata={
                    "model_used": self.model_name,
                    "content_length": len(blog_content),
                    "prompt_length": len(prompt)
                }
            )
            
        except Exception as e:
            return ChainStepResult(
                status=ChainStepStatus.FAILED,
                error=f"Content writing failed: {str(e)}"
            )