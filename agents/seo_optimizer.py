from chains.base import BaseAgent, ChainContext, ChainStepResult, ChainStepStatus
from typing import Union
from agents.vertex_ai_client import VertexAIClient
from agents.gemini_api_client import GeminiAPIClient


class SEOOptimizerAgent(BaseAgent):
    def __init__(self, ai_client: Union[VertexAIClient, GeminiAPIClient]):
        super().__init__(
            name="SEO Optimizer",
            description="Optimizes blog content for search engines and readability"
        )
        self.ai_client = ai_client
    
    def validate_input(self, context: ChainContext) -> bool:
        return "blog_content" in context.step_outputs
    
    async def execute(self, context: ChainContext) -> ChainStepResult:
        prompt_template = """
Optimize the following blog post for SEO while maintaining readability and engagement.

ORIGINAL BLOG POST:
{blog_content}

TOPIC: {topic}
TARGET AUDIENCE: {target_audience}

SEO OPTIMIZATION TASKS:
1. KEYWORD OPTIMIZATION:
   - Identify primary and secondary keywords
   - Ensure natural keyword placement (avoid keyword stuffing)
   - Optimize title, headings, and meta description
   - Add relevant long-tail keywords

2. CONTENT STRUCTURE:
   - Improve heading hierarchy (H1, H2, H3)
   - Add internal linking suggestions
   - Enhance readability with shorter paragraphs
   - Include bullet points and numbered lists

3. META TAGS:
   - SEO-optimized title (50-60 characters)
   - Meta description (150-160 characters)
   - Suggested image alt texts
   - Schema markup recommendations

4. READABILITY IMPROVEMENTS:
   - Ensure appropriate paragraph length
   - Add transition sentences
   - Include subheadings every 200-300 words
   - Improve sentence variety

5. ENGAGEMENT FEATURES:
   - Add relevant questions to engage readers
   - Include call-to-action elements
   - Suggest related topics for internal linking

Please provide:
- The optimized blog post content
- SEO metadata (title, description, keywords)
- Technical SEO recommendations
- Content performance predictions

Maintain the original tone and value while enhancing discoverability.
"""
        
        prompt = self._build_prompt(context, prompt_template)
        
        try:
            seo_optimized_content = await self.ai_client.generate_content(
                model_name=self.model_name,
                prompt=prompt,
                temperature=0.3,
                max_tokens=4500
            )
            
            return ChainStepResult(
                status=ChainStepStatus.COMPLETED,
                output={
                    "seo_optimized_content": seo_optimized_content,
                    "step_name": self.name
                },
                metadata={
                    "model_used": self.model_name,
                    "optimization_focus": "SEO and readability",
                    "prompt_length": len(prompt)
                }
            )
            
        except Exception as e:
            return ChainStepResult(
                status=ChainStepStatus.FAILED,
                error=f"SEO optimization failed: {str(e)}"
            )