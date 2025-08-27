import asyncio
from typing import Optional, Union
from chains.base import ChainOrchestrator, ChainContext, ChainStepStatus
from agents.vertex_ai_client import VertexAIClient
from agents.gemini_api_client import GeminiAPIClient
from agents.researcher import TopicResearchAgent
from agents.outliner import ContentOutlinerAgent
from agents.writer import ContentWriterAgent
from agents.seo_optimizer import SEOOptimizerAgent
from agents.reviewer import FinalReviewerAgent
from validators.quality_gates import QualityGateValidator


class BlogWriterChain:
    def __init__(self, ai_client: Union[VertexAIClient, GeminiAPIClient]):
        self.ai_client = ai_client
        self.quality_validator = QualityGateValidator()
        
        self.agents = [
            TopicResearchAgent(ai_client),
            ContentOutlinerAgent(ai_client),
            ContentWriterAgent(ai_client),
            SEOOptimizerAgent(ai_client),
            FinalReviewerAgent(ai_client)
        ]
        
        self.orchestrator = ChainOrchestrator(self.agents)
    
    async def generate_blog_post(
        self,
        topic: str,
        target_audience: Optional[str] = None,
        style_guide: Optional[str] = None,
        word_count_target: Optional[int] = 1500,
        seo_keywords: Optional[list[str]] = None
    ) -> dict:
        print(f"🚀 Starting blog generation for topic: '{topic}'")
        print(f"📊 Target: {word_count_target} words | Audience: {target_audience or 'general'}")
        print("=" * 60)
        
        context = ChainContext(
            topic=topic,
            target_audience=target_audience,
            style_guide=style_guide,
            word_count_target=word_count_target,
            seo_keywords=seo_keywords or []
        )
        
        try:
            final_context = await self.orchestrator.execute_chain(context)
            
            print("\n" + "=" * 60)
            print("🔍 Running Quality Validation Gates...")
            
            validation_results = self.quality_validator.get_all_validations(final_context)
            
            for validation in validation_results:
                status = "✅" if validation["valid"] else "❌"
                print(f"{status} {validation['gate']}: {validation['message']}")
            
            failed_validations = [v for v in validation_results if not v["valid"]]
            
            if failed_validations:
                print(f"\n⚠️  {len(failed_validations)} quality gate(s) failed!")
                return {
                    "success": False,
                    "error": "Quality validation failed",
                    "failed_gates": failed_validations,
                    "context": final_context
                }
            
            print("\n🎉 Blog post generation completed successfully!")
            
            return {
                "success": True,
                "blog_post": final_context.step_outputs.get("final_blog_post"),
                "metadata": {
                    "topic": topic,
                    "word_count": len(final_context.step_outputs.get("final_blog_post", "").split()),
                    "steps_completed": len([k for k in final_context.step_outputs.keys() if k != "step_name"]),
                    "validation_results": validation_results
                },
                "context": final_context
            }
            
        except Exception as e:
            print(f"❌ Blog generation failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "context": context
            }
    
    def get_chain_status(self, context: ChainContext) -> dict:
        completed_steps = []
        pending_steps = []
        
        agent_names = [agent.name.lower().replace(" ", "_") for agent in self.agents]
        
        for i, agent in enumerate(self.agents):
            step_key = agent_names[i]
            if step_key in context.step_outputs:
                completed_steps.append(agent.name)
            else:
                pending_steps.append(agent.name)
        
        return {
            "completed": completed_steps,
            "pending": pending_steps,
            "progress": len(completed_steps) / len(self.agents)
        }
    
    async def regenerate_step(self, context: ChainContext, step_name: str) -> ChainContext:
        print(f"🔄 Regenerating step: {step_name}")
        
        agent_map = {
            "researcher": TopicResearchAgent(self.ai_client),
            "outliner": ContentOutlinerAgent(self.ai_client), 
            "writer": ContentWriterAgent(self.ai_client),
            "seo_optimizer": SEOOptimizerAgent(self.ai_client),
            "reviewer": FinalReviewerAgent(self.ai_client)
        }
        
        if step_name not in agent_map:
            print(f"❌ Unknown step: {step_name}")
            return context
        
        agent = agent_map[step_name]
        
        if not agent.validate_input(context):
            print(f"❌ Input validation failed for {step_name}")
            return context
        
        try:
            result = await agent.execute(context)
            
            if result.status == ChainStepStatus.COMPLETED:
                print(f"✅ Step '{step_name}' regenerated successfully")
                if result.output:
                    context.step_outputs.update(result.output)
            else:
                print(f"❌ Step '{step_name}' regeneration failed: {result.error}")
                
        except Exception as e:
            print(f"❌ Error regenerating {step_name}: {str(e)}")
        
        return context