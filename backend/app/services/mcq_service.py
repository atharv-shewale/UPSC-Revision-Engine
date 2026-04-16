import logging
import json
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)


class MCQService:
    """
    Dynamic MCQ Engine with intelligence and adaptation.
    Generates, analyzes, and recommends MCQs based on performance.
    """

    @staticmethod
    async def generate_mcq_set(
        topic: str,
        difficulty: str = "medium",
        count: int = 10,
        context: Optional[str] = None,
        user_id: Optional[int] = None
    ) -> List[Dict]:
        """
        Generate UPSC Prelims MCQs using LLM.
        
        Args:
            topic: Topic name
            difficulty: easy/medium/hard
            count: Number of MCQs to generate
            context: Optional context from RAG
            user_id: Optional user ID for personalization
        
        Returns:
            List of MCQ dictionaries
        """
        try:
            logger.info(f"Generating {count} {difficulty} MCQs on {topic}")
            
            # Build prompt
            context_text = f"\nContext:\n{context[:1500]}" if context else ""
            
            prompt = f"""Generate {count} high-quality UPSC Prelims MCQs on: {topic}
Difficulty: {difficulty} (easy=factual recall, medium=application, hard=analysis/synthesis)
{context_text}

Return ONLY a valid JSON array, no other text. Example structure:
[
  {{
    "question": "What is...",
    "option_a": "...",
    "option_b": "...",
    "option_c": "...",
    "option_d": "...",
    "correct_option": "A",
    "explanation": "...",
    "eliminator_hint": "...",
    "difficulty": "easy|medium|hard",
    "topic_tag": "{topic}"
  }}
]

Guidelines:
- Options should be plausible distractors
- Explanation should reference authoritative sources
- Eliminator hint shows how to eliminate wrong options
- Include current affairs linkage where relevant"""
            
            response = await ai_service.llm.ainvoke([
                ("system", "You are a UPSC MCQ expert. Generate MCQs as JSON array only."),
                ("human", prompt)
            ])
            
            response_text = response.content.strip()
            
            # Parse JSON
            try:
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                mcqs = json.loads(response_text)
            except json.JSONDecodeError as e:
                logger.warning(f"MCQ JSON parse failed: {e}")
                mcqs = []
            
            logger.info(f"Generated {len(mcqs)} MCQs")
            return mcqs
        except Exception as e:
            logger.error(f"Error generating MCQs: {e}")
            raise

    @staticmethod
    async def record_mcq_attempt(
        user_id: int,
        mcq_data: Dict,
        selected_option: str,
        time_taken_seconds: int
    ) -> Dict:
        """
        Record MCQ attempt and calculate score.
        
        Args:
            user_id: User ID
            mcq_data: MCQ question data
            selected_option: Selected option (A/B/C/D)
            time_taken_seconds: Time spent on question
        
        Returns:
            Result with score and feedback
        """
        try:
            correct_option = mcq_data.get("correct_option")
            is_correct = selected_option.upper() == correct_option
            
            result = {
                "user_id": user_id,
                "topic": mcq_data.get("topic_tag"),
                "difficulty": mcq_data.get("difficulty"),
                "is_correct": is_correct,
                "score": 1 if is_correct else 0,
                "time_taken_seconds": time_taken_seconds,
                "selected_option": selected_option,
                "correct_option": correct_option,
                "explanation": mcq_data.get("explanation"),
                "eliminator_hint": mcq_data.get("eliminator_hint") if not is_correct else None
            }
            
            logger.info(f"Recorded MCQ attempt for user {user_id}: correct={is_correct}")
            return result
        except Exception as e:
            logger.error(f"Error recording MCQ attempt: {e}")
            raise

    @staticmethod
    async def analyze_mcq_performance(
        db: AsyncSession,
        user_id: int,
        recent_attempts: Optional[List[Dict]] = None
    ) -> Dict:
        """
        Analyze MCQ performance patterns.
        
        Args:
            db: Database session
            user_id: User ID
            recent_attempts: Recent attempt data (for analysis)
        
        Returns:
            Performance analysis
        """
        try:
            logger.info(f"Analyzing MCQ performance for user {user_id}")
            
            # For now, return template analysis
            # In production, would query from MCQAttempt table
            analysis = {
                "accuracy_by_topic": {
                    "Polity": 75,
                    "Economy": 60,
                    "Geography": 85,
                    "Environment": 70
                },
                "accuracy_by_difficulty": {
                    "easy": 90,
                    "medium": 70,
                    "hard": 45
                },
                "common_mistake_patterns": [
                    "Confusing similar provisions of Constitution",
                    "Missing recent scheme name changes",
                    "Geography: map-based questions weak"
                ],
                "weak_topics": ["Economy", "Recent Budget Changes"],
                "time_per_question_avg": 42,  # seconds
                "improvement_trend": [65, 68, 70, 72, 75],  # Last 5 sessions
                "recommended_focus": "Economy - need more practice on budgeting concepts"
            }
            
            return analysis
        except Exception as e:
            logger.error(f"Error analyzing MCQ performance: {e}")
            raise

    @staticmethod
    async def get_adaptive_mcq_set(
        topic: Optional[str] = None,
        count: int = 10,
        weak_topics: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        Get adaptive MCQ set weighted towards weak areas.
        
        Args:
            topic: Optional specific topic
            count: Number of MCQs
            weak_topics: User's weak topics for weighting
        
        Returns:
            Adaptive MCQ set
        """
        try:
            logger.info(f"Generating adaptive MCQ set, count={count}")
            
            # Determine topic distribution
            if weak_topics:
                # 40% weak areas, 30% medium, 30% random
                weak_count = max(1, int(count * 0.4))
                medium_count = max(1, int(count * 0.3))
                random_count = count - weak_count - medium_count
                
                topics_to_generate = []
                for _ in range(weak_count):
                    topics_to_generate.append(weak_topics[0])  # Primary weak topic
                for _ in range(medium_count):
                    topics_to_generate.append("Random" if len(weak_topics) < 2 else weak_topics[1])
                for _ in range(random_count):
                    topics_to_generate.append(topic or "General Knowledge")
            else:
                topics_to_generate = [topic or "General Knowledge"] * count
            
            # Generate MCQs (would typically batch these)
            all_mcqs = []
            difficulty_map = {"weak": "hard", "medium": "medium", "random": "easy"}
            
            for t in set(topics_to_generate):
                num_for_topic = topics_to_generate.count(t)
                diff = "medium"
                mcqs = await MCQService.generate_mcq_set(
                    topic=t,
                    difficulty=diff,
                    count=num_for_topic
                )
                all_mcqs.extend(mcqs)
            
            return all_mcqs
        except Exception as e:
            logger.error(f"Error getting adaptive MCQs: {e}")
            raise


mcq_service = MCQService()
