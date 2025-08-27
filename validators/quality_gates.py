from abc import ABC, abstractmethod
from typing import Dict, Any, List
import re
from chains.base import ChainContext


class QualityGate(ABC):
    def __init__(self, name: str, description: str, threshold: float = 0.7):
        self.name = name
        self.description = description
        self.threshold = threshold
    
    @abstractmethod
    def validate(self, context: ChainContext, step_output: Dict[str, Any]) -> tuple[bool, str]:
        pass


class ResearchQualityGate(QualityGate):
    def __init__(self):
        super().__init__(
            name="Research Quality Gate",
            description="Validates research completeness and quality",
            threshold=0.8
        )
    
    def validate(self, context: ChainContext, step_output: Dict[str, Any]) -> tuple[bool, str]:
        research_content = step_output.get("research_analysis", "")
        
        if not research_content:
            return False, "No research content found"
        
        required_sections = [
            "topic analysis", "audience", "competitive", "search intent"
        ]
        
        missing_sections = []
        for section in required_sections:
            if section.lower() not in research_content.lower():
                missing_sections.append(section)
        
        if missing_sections:
            return False, f"Missing research sections: {', '.join(missing_sections)}"
        
        word_count = len(research_content.split())
        if word_count < 300:
            return False, f"Research too brief ({word_count} words). Need at least 300 words."
        
        return True, "Research quality validated"


class OutlineQualityGate(QualityGate):
    def __init__(self):
        super().__init__(
            name="Outline Quality Gate", 
            description="Validates outline structure and completeness",
            threshold=0.8
        )
    
    def validate(self, context: ChainContext, step_output: Dict[str, Any]) -> tuple[bool, str]:
        outline_content = step_output.get("content_outline", "")
        
        if not outline_content:
            return False, "No outline content found"
        
        required_elements = [
            "title", "introduction", "conclusion", "meta description"
        ]
        
        missing_elements = []
        for element in required_elements:
            if element.lower() not in outline_content.lower():
                missing_elements.append(element)
        
        if missing_elements:
            return False, f"Missing outline elements: {', '.join(missing_elements)}"
        
        heading_pattern = r'#+\s+.+'
        headings = re.findall(heading_pattern, outline_content)
        if len(headings) < 3:
            return False, f"Insufficient section headings ({len(headings)}). Need at least 3."
        
        return True, "Outline structure validated"


class ContentQualityGate(QualityGate):
    def __init__(self):
        super().__init__(
            name="Content Quality Gate",
            description="Validates blog content quality and completeness", 
            threshold=0.8
        )
    
    def validate(self, context: ChainContext, step_output: Dict[str, Any]) -> tuple[bool, str]:
        blog_content = step_output.get("blog_content", "")
        
        if not blog_content:
            return False, "No blog content found"
        
        word_count = len(blog_content.split())
        target_words = context.word_count_target or 1500
        
        if word_count < target_words * 0.7:
            return False, f"Content too short ({word_count} words). Target: {target_words}"
        
        if word_count > target_words * 1.5:
            return False, f"Content too long ({word_count} words). Target: {target_words}"
        
        heading_pattern = r'^#+\s+.+$'
        headings = re.findall(heading_pattern, blog_content, re.MULTILINE)
        if len(headings) < 3:
            return False, f"Insufficient headings ({len(headings)}). Need at least 3."
        
        paragraph_count = len([p for p in blog_content.split('\n\n') if p.strip()])
        if paragraph_count < 5:
            return False, f"Insufficient paragraphs ({paragraph_count}). Need at least 5."
        
        return True, "Content quality validated"


class SEOQualityGate(QualityGate):
    def __init__(self):
        super().__init__(
            name="SEO Quality Gate",
            description="Validates SEO optimization and metadata",
            threshold=0.8
        )
    
    def validate(self, context: ChainContext, step_output: Dict[str, Any]) -> tuple[bool, str]:
        seo_content = step_output.get("seo_optimized_content", "")
        
        if not seo_content:
            return False, "No SEO-optimized content found"
        
        required_seo_elements = [
            "meta description", "title", "keywords"
        ]
        
        missing_elements = []
        for element in required_seo_elements:
            if element.lower() not in seo_content.lower():
                missing_elements.append(element)
        
        if missing_elements:
            return False, f"Missing SEO elements: {', '.join(missing_elements)}"
        
        topic_mentions = seo_content.lower().count(context.topic.lower())
        if topic_mentions < 3:
            return False, f"Topic '{context.topic}' mentioned only {topic_mentions} times. Need at least 3."
        
        return True, "SEO optimization validated"


class FinalQualityGate(QualityGate):
    def __init__(self):
        super().__init__(
            name="Final Quality Gate",
            description="Final publication readiness check",
            threshold=0.9
        )
    
    def validate(self, context: ChainContext, step_output: Dict[str, Any]) -> tuple[bool, str]:
        final_content = step_output.get("final_blog_post", "")
        
        if not final_content:
            return False, "No final blog post found"
        
        if not step_output.get("publication_ready", False):
            return False, "Content not marked as publication ready"
        
        word_count = len(final_content.split())
        if word_count < 800:
            return False, f"Final content too short ({word_count} words)"
        
        return True, "Final content ready for publication"


class QualityGateValidator:
    def __init__(self):
        self.gates = {
            "researcher": ResearchQualityGate(),
            "outliner": OutlineQualityGate(), 
            "writer": ContentQualityGate(),
            "seo_optimizer": SEOQualityGate(),
            "reviewer": FinalQualityGate()
        }
    
    def validate_step(self, step_name: str, context: ChainContext, step_output: Dict[str, Any]) -> tuple[bool, str]:
        if step_name not in self.gates:
            return True, f"No quality gate defined for step: {step_name}"
        
        gate = self.gates[step_name]
        return gate.validate(context, step_output)
    
    def get_all_validations(self, context: ChainContext) -> List[Dict[str, Any]]:
        validations = []
        
        for step_name, gate in self.gates.items():
            if step_name in context.step_outputs:
                is_valid, message = gate.validate(context, context.step_outputs)
                validations.append({
                    "step": step_name,
                    "gate": gate.name,
                    "valid": is_valid,
                    "message": message
                })
        
        return validations