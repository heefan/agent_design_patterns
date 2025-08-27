from chains.base import BaseAgent, ChainContext, ChainStepResult, ChainStepStatus
from typing import Union
from agents.vertex_ai_client import VertexAIClient
from agents.gemini_api_client import GeminiAPIClient


class FinalReviewerAgent(BaseAgent):
    def __init__(self, ai_client: Union[VertexAIClient, GeminiAPIClient]):
        super().__init__(
            name="Final Reviewer",
            description="Performs final quality check and polish of the blog post"
        )
        self.ai_client = ai_client
    
    def validate_input(self, context: ChainContext) -> bool:
        return "seo_optimized_content" in context.step_outputs
    
    async def execute(self, context: ChainContext) -> ChainStepResult:
        prompt_template = """
Perform a comprehensive final review and polish of this SEO-optimized blog post.

BLOG POST TO REVIEW:
{seo_optimized_content}

TOPIC: {topic}
TARGET AUDIENCE: {target_audience}
STYLE GUIDE: {style_guide}

REVIEW CHECKLIST:

1. CONTENT QUALITY:
   - Accuracy and factual correctness
   - Logical flow and coherence
   - Value proposition clarity
   - Completeness of information

2. WRITING QUALITY:
   - Grammar and spelling check
   - Sentence structure and variety
   - Tone consistency
   - Clarity and conciseness

3. ENGAGEMENT FACTORS:
   - Hook effectiveness in introduction
   - Compelling subheadings
   - Actionable takeaways
   - Strong conclusion and CTA

4. TECHNICAL REVIEW:
   - Code examples (if any) correctness
   - Technical accuracy
   - Best practices mentioned
   - Up-to-date references

5. SEO & READABILITY:
   - Keyword usage naturalness
   - Heading structure
   - Paragraph length appropriateness
   - Internal linking opportunities

6. FORMATTING:
   - Consistent markdown usage
   - Proper heading hierarchy
   - List formatting
   - Code block formatting

Please provide:
- The final, polished blog post
- Quality score (1-10) with breakdown
- List of improvements made
- Publication readiness assessment
- Suggested follow-up content ideas

Make any necessary corrections and improvements while maintaining the content's core value and SEO optimization.
"""
        
        prompt = self._build_prompt(context, prompt_template)
        
        try:
            final_blog_post = await self.ai_client.generate_content(
                model_name=self.model_name,
                prompt=prompt,
                temperature=0.2,
                max_tokens=5000
            )
            
            return ChainStepResult(
                status=ChainStepStatus.COMPLETED,
                output={
                    "final_blog_post": final_blog_post,
                    "step_name": self.name,
                    "publication_ready": True
                },
                metadata={
                    "model_used": self.model_name,
                    "review_focus": "Quality, grammar, and polish",
                    "prompt_length": len(prompt)
                }
            )
            
        except Exception as e:
            return ChainStepResult(
                status=ChainStepStatus.FAILED,
                error=f"Final review failed: {str(e)}"
            )