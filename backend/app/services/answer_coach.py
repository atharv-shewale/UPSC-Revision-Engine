import logging
import json
from typing import Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)


class AnswerCoachService:
    """
    AI Answer Writing Coach for UPSC Mains answers.
    Provides detailed evaluation, templates, and improvement suggestions.
    """

    @staticmethod
    async def evaluate_mains_answer(
        question: str,
        answer: str,
        marks: int = 15
    ) -> Dict:
        """
        Evaluate a Mains answer using UPSC examiner criteria.
        
        Args:
            question: Question text
            answer: User's answer
            marks: Total marks for question
        
        Returns:
            Comprehensive evaluation
        """
        try:
            logger.info(f"Evaluating Mains answer for {marks} marks")
            
            prompt = f"""You are a strict UPSC Mains examiner with 20+ years experience.
Evaluate this answer following UPSC evaluation guidelines.

Question ({marks} marks): {question}

Student Answer:
{answer}

Return ONLY valid JSON (no explanatory text before or after):
{{
  "total_score": int (0 to {marks}),
  "introduction_quality": {{"score": int (0-5), "feedback": "str"}},
  "body_structure": {{"score": int (0-5), "feedback": "str", "missing_dimensions": []}},
  "conclusion_quality": {{"score": int (0-5), "feedback": "str"}},
  "keyword_usage": {{"present": ["str"], "missing": ["str"], "score": int (0-5)}},
  "diagram_suggestion": "str or null",
  "constitutional_articles_missed": [],
  "current_affairs_linkage": {{"suggested": ["str"], "score": int (0-5)}},
  "word_economy": "too_verbose|appropriate|too_short",
  "word_count": int,
  "model_answer_outline": "str (3-4 key points)",
  "dimension_coverage": {{"social": bool, "economic": bool, "political": bool, "environmental": bool, "international": bool, "historical": bool}},
  "examiner_comments": "str (2-3 sentences)",
  "band": "Excellent|Good|Average|Poor|Very Poor"
}}

Evaluation Criteria:
- Introduction (0-1 point): Clear problem statement
- Body (0-7 points): Structure, dimensions, examples, current affairs
- Conclusion (0-2 points): Synthesis, forward thinking
- Language & coherence (0-5 points): Clarity and logical flow
- Use latest examples and current affairs linkage
- Flag missing constitutional provisions if relevant"""
            
            response = await ai_service.llm.ainvoke([
                ("system", "You are a UPSC Mains examiner. Return ONLY valid JSON."),
                ("human", prompt)
            ])
            
            response_text = response.content.strip()
            
            # Parse JSON
            try:
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                evaluation = json.loads(response_text)
            except json.JSONDecodeError as e:
                logger.warning(f"JSON parse failed: {e}, response: {response_text[:300]}")
                evaluation = {
                    "total_score": 0,
                    "introduction_quality": {"score": 0, "feedback": "Evaluation failed"},
                    "band": "Unknown"
                }
            
            logger.info(f"Evaluation complete: score={evaluation.get('total_score')}, band={evaluation.get('band')}")
            return evaluation
        except Exception as e:
            logger.error(f"Error evaluating answer: {e}")
            raise

    @staticmethod
    async def generate_answer_template(
        question: str,
        marks: int = 15,
        gs_paper: str = "GS2"
    ) -> Dict:
        """
        Generate a structured answer template before writing.
        
        Args:
            question: Question text
            marks: Marks allocated
            gs_paper: Which GS paper (GS1/GS2/GS3/GS4)
        
        Returns:
            Structured template with approach and resources
        """
        try:
            logger.info(f"Generating template for {marks} marks, {gs_paper}")
            
            # Calculate word distribution
            target_words = marks * 8  # Rough estimate: 8 words per mark
            intro_words = int(target_words * 0.1)
            body_words = int(target_words * 0.7)
            conclusion_words = int(target_words * 0.2)
            
            prompt = f"""You are a UPSC Mains expert. Generate a structured answer template.

Question ({marks} marks, {gs_paper}): {question}

Return ONLY valid JSON:
{{
  "approach": "str (2-3 sentences on how to tackle this question)",
  "introduction_approach": "str (how to start)",
  "body_dimensions": ["str", "str", "str", "str"],
  "key_keywords": ["str", "str", "str"],
  "constitutional_articles": ["str"],
  "government_schemes": ["str"],
  "current_affairs_angle": "str",
  "diagram_suggestions": ["str"],
  "map_reference": "str or null",
  "conclusion_approach": "str",
  "word_distribution": {{
    "introduction": {intro_words},
    "body": {body_words},
    "conclusion": {conclusion_words},
    "total": {target_words}
  }},
  "common_mistakes": ["str"],
  "time_allocation_minutes": int
}}

Provide realistic, actionable guidance based on UPSC standards."""
            
            response = await ai_service.llm.ainvoke([
                ("system", "You are a UPSC Mains expert. Return ONLY valid JSON."),
                ("human", prompt)
            ])
            
            response_text = response.content.strip()
            
            # Parse JSON
            try:
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                template = json.loads(response_text)
            except json.JSONDecodeError as e:
                logger.warning(f"Template JSON parse failed: {e}")
                template = {
                    "approach": "Structure your answer logically",
                    "body_dimensions": ["Political", "Economic", "Social", "Environmental"],
                    "word_distribution": {
                        "introduction": intro_words,
                        "body": body_words,
                        "conclusion": conclusion_words
                    }
                }
            
            return template
        except Exception as e:
            logger.error(f"Error generating template: {e}")
            raise

    @staticmethod
    async def get_improvement_suggestions(
        original_answer: str,
        evaluation: Dict,
        marks: int = 15
    ) -> Dict:
        """
        Get specific improvement suggestions for next attempt.
        
        Args:
            original_answer: The answer being evaluated
            evaluation: Previous evaluation result
            marks: Total marks
        
        Returns:
            Specific improvement plan
        """
        try:
            score = evaluation.get("total_score", 0)
            
            prompt = f"""Based on this UPSC Mains answer evaluation, provide specific improvements.

Original Score: {score}/{marks}
Band: {evaluation.get('band')}
Evaluation:
{json.dumps(evaluation, indent=2)}

Return ONLY valid JSON:
{{
  "priority_improvements": ["str (most impactful)", "str", "str"],
  "structure_fix": "str (how to restructure body)",
  "keyword_additions": ["str", "str"],
  "dimension_coverage_fix": "str (which dimensions are weak)",
  "word_economy_fix": "str (if too verbose/short)",
  "dimension_recommendations": {{"to_add": ["str"], "to_enhance": ["str"]}},
  "ca_linkage_improvement": "str",
  "next_attempt_focus": "str (3-4 sentences on what to focus on next time)",
  "estimated_score_improvement": int (how many more marks with these changes)
}}"""
            
            response = await ai_service.llm.ainvoke([
                ("system", "You are a UPSC Mains coach. Provide actionable improvement advice as JSON."),
                ("human", prompt)
            ])
            
            response_text = response.content.strip()
            
            try:
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                suggestions = json.loads(response_text)
            except json.JSONDecodeError:
                logger.warning("Failed to parse suggestions JSON")
                suggestions = {
                    "priority_improvements": ["Improve structure", "Add more keywords"],
                    "next_attempt_focus": "Focus on next attempt"
                }
            
            return suggestions
        except Exception as e:
            logger.error(f"Error generating suggestions: {e}")
            raise


answer_coach_service = AnswerCoachService()
