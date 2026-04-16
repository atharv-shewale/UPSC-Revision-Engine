import logging
import json
from typing import List, Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, or_
from sqlalchemy.sql import text
from app.models.pyq import PYQ, UserPYQAttempt
from app.services.ai_service import ai_service
from datetime import datetime

logger = logging.getLogger(__name__)


class PYQService:
    """
    PYQ Intelligence Engine for UPSC Past Year Questions.
    Includes search, analysis, trend tracking, and seeding.
    """

    @staticmethod
    async def search_pyqs(
        db: AsyncSession,
        topic: Optional[str] = None,
        paper: Optional[str] = None,
        year_from: Optional[int] = None,
        difficulty: Optional[int] = None,
        limit: int = 20,
        offset: int = 0
    ) -> tuple[List[PYQ], int]:
        """
        Search PYQs with full-text search and filters.
        
        Args:
            db: Database session
            topic: Optional topic filter (searches topic_tags)
            paper: Optional paper filter (GS1/GS2/GS3/GS4/Prelims)
            year_from: Optional minimum year filter
            difficulty: Optional difficulty filter (1-5)
            limit: Pagination limit
            offset: Pagination offset
        
        Returns:
            Tuple of (PYQ list, total count)
        """
        try:
            query = select(PYQ)
            count_query = select(func.count(PYQ.id))
            
            # Build filters
            filters = []
            if paper:
                filters.append(PYQ.paper == paper)
            if year_from:
                filters.append(PYQ.year >= year_from)
            if difficulty:
                filters.append(PYQ.difficulty == difficulty)
            if topic:
                # Search in topic_tags array
                filters.append(PYQ.topic_tags.contains([topic]))
            
            if filters:
                query = query.where(and_(*filters))
                count_query = count_query.where(and_(*filters))
            
            # Get total count
            count_result = await db.execute(count_query)
            total_count = count_result.scalar()
            
            # Get paginated results
            query = query.order_by(PYQ.year.desc()).limit(limit).offset(offset)
            result = await db.execute(query)
            pyqs = result.scalars().all()
            
            logger.info(f"Found {total_count} PYQs with filters: topic={topic}, paper={paper}, year_from={year_from}")
            return pyqs, total_count
        except Exception as e:
            logger.error(f"Error searching PYQs: {e}")
            raise

    @staticmethod
    async def analyze_pyq_answer(
        db: AsyncSession,
        user_id: int,
        pyq_id: int,
        question: str,
        user_answer: str,
        answer_hint: str,
        marks: int = 10
    ) -> Dict:
        """
        Analyze user's PYQ answer using LLM evaluation.
        
        Args:
            db: Database session
            user_id: User ID
            pyq_id: PYQ ID
            question: Question text
            user_answer: User's answer
            answer_hint: Model answer hint
            marks: Out of marks
        
        Returns:
            Evaluation dictionary
        """
        try:
            logger.info(f"Analyzing PYQ answer for user {user_id}, pyq {pyq_id}")
            
            # LLM prompt for UPSC-style evaluation
            prompt = f"""You are a strict UPSC examiner. Evaluate this Mains answer.

Question ({marks} marks): {question}

Model Answer Hint: {answer_hint}

Student Answer: {user_answer}

Evaluate and return ONLY valid JSON (no other text):
{{
  "score": int (0 to {marks}),
  "structure_score": int (0-5),
  "content_score": int (0-5),
  "keyword_coverage": ["keyword1", "keyword2"],
  "missing_keywords": ["keyword1", "keyword2"],
  "feedback": "Brief feedback",
  "suggested_improvement": "How to improve",
  "word_count_assessment": "too_verbose|appropriate|too_short",
  "band": "Excellent|Good|Average|Poor"
}}"""
            
            response = await ai_service.llm.ainvoke([
                ("system", "You are a UPSC examiner. Return ONLY valid JSON."),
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
                logger.warning(f"Failed to parse evaluation JSON: {e}")
                evaluation = {
                    "score": 0,
                    "structure_score": 0,
                    "content_score": 0,
                    "feedback": "Unable to parse evaluation",
                    "band": "Unknown"
                }
            
            # Store attempt in database
            attempt = UserPYQAttempt(
                user_id=user_id,
                pyq_id=pyq_id,
                user_answer=user_answer,
                ai_score=float(evaluation.get("score", 0)),
                ai_feedback=evaluation.get("feedback", ""),
                evaluation_metadata=evaluation
            )
            db.add(attempt)
            await db.commit()
            await db.refresh(attempt)
            
            logger.info(f"Stored PYQ attempt {attempt.id} with score {attempt.ai_score}")
            
            return {
                "attempt_id": attempt.id,
                "score": evaluation.get("score"),
                "band": evaluation.get("band"),
                "structure_score": evaluation.get("structure_score"),
                "content_score": evaluation.get("content_score"),
                "keyword_coverage": evaluation.get("keyword_coverage", []),
                "missing_keywords": evaluation.get("missing_keywords", []),
                "feedback": evaluation.get("feedback"),
                "improvement": evaluation.get("suggested_improvement"),
                "word_assessment": evaluation.get("word_count_assessment")
            }
        except Exception as e:
            logger.error(f"Error analyzing PYQ answer: {e}")
            await db.rollback()
            raise

    @staticmethod
    async def get_pyq_trends(
        db: AsyncSession,
        topic: str
    ) -> Dict:
        """
        Get trend analysis for a topic.
        
        Args:
            db: Database session
            topic: Topic name
        
        Returns:
            Trend analysis dictionary
        """
        try:
            # Query PYQs with this topic
            result = await db.execute(
                select(PYQ).where(PYQ.topic_tags.contains([topic])).order_by(PYQ.year)
            )
            pyqs = result.scalars().all()
            
            if not pyqs:
                logger.warning(f"No PYQs found for topic: {topic}")
                return {
                    "frequency_by_year": {},
                    "papers_appeared": [],
                    "likely_repeat": False,
                    "avg_difficulty": 0,
                    "total_appearances": 0
                }
            
            # Analyze trends
            frequency_by_year = {}
            papers_set = set()
            total_difficulty = 0
            
            for pyq in pyqs:
                year = pyq.year
                frequency_by_year[year] = frequency_by_year.get(year, 0) + 1
                papers_set.add(pyq.paper)
                total_difficulty += pyq.difficulty
            
            avg_difficulty = total_difficulty / len(pyqs) if pyqs else 0
            
            # Determine if likely to repeat (appeared in last 5 years)
            current_year = datetime.utcnow().year
            recent_pyqs = [p for p in pyqs if p.year >= current_year - 5]
            likely_repeat = len(recent_pyqs) >= 2
            
            return {
                "frequency_by_year": frequency_by_year,
                "papers_appeared": list(papers_set),
                "likely_repeat": likely_repeat,
                "avg_difficulty": round(avg_difficulty, 2),
                "total_appearances": len(pyqs),
                "recent_years_count": len(recent_pyqs)
            }
        except Exception as e:
            logger.error(f"Error getting PYQ trends: {e}")
            raise

    @staticmethod
    async def get_recommended_pyqs(
        db: AsyncSession,
        user_id: int,
        limit: int = 10
    ) -> List[PYQ]:
        """
        Get recommended PYQs based on user's weak areas.
        (Placeholder - would integrate with WeakAreaProfile)
        
        Args:
            db: Database session
            user_id: User ID
            limit: Number of recommendations
        
        Returns:
            List of recommended PYQs
        """
        try:
            # For now, return random PYQs with medium difficulty
            result = await db.execute(
                select(PYQ)
                .where(PYQ.difficulty.in_([3, 4]))
                .order_by(func.random())
                .limit(limit)
            )
            pyqs = result.scalars().all()
            logger.info(f"Retrieved {len(pyqs)} recommended PYQs for user {user_id}")
            return pyqs
        except Exception as e:
            logger.error(f"Error getting recommended PYQs: {e}")
            raise

    @staticmethod
    async def seed_sample_pyqs(db: AsyncSession) -> int:
        """
        Seed sample UPSC PYQs covering major topics (2015-2023).
        
        Args:
            db: Database session
        
        Returns:
            Number of PYQs seeded
        """
        sample_pyqs = [
            # Polity
            {
                "year": 2023,
                "paper": "GS2",
                "question_text": "Explain the doctrine of Separation of Powers and discuss its application in the Indian Constitution.",
                "answer_hint": "Discuss Montesquieu's theory, application in Articles 50, 53-150, 239, limitations in Parliamentary system.",
                "topic_tags": ["Polity", "Constitution", "Separation of Powers"],
                "difficulty": 4,
                "linked_syllabus_nodes": ["Constitution", "Executive", "Legislature", "Judiciary"]
            },
            {
                "year": 2023,
                "paper": "GS1",
                "question_text": "The Fundamental Right to Equality is diluted by various exemptions. Discuss.",
                "answer_hint": "Article 14-18, State actions, Reasonable restrictions, Public sector exemptions.",
                "topic_tags": ["Polity", "Fundamental Rights", "Equality"],
                "difficulty": 3,
                "linked_syllabus_nodes": ["Fundamental Rights", "Equality"]
            },
            # Economy
            {
                "year": 2022,
                "paper": "GS3",
                "question_text": "Discuss India's approach to FDI policy and its impact on domestic industries.",
                "answer_hint": "FDI caps, sectoral restrictions, Make in India, comparative analysis.",
                "topic_tags": ["Economy", "FDI", "Trade"],
                "difficulty": 4,
                "linked_syllabus_nodes": ["Foreign Trade", "Investment"]
            },
            {
                "year": 2023,
                "paper": "GS3",
                "question_text": "Evaluate the effectiveness of Monetary Policy in combating inflation in India.",
                "answer_hint": "RBI tools, Repo rate, CRR, SLR, inflation trends, limitations.",
                "topic_tags": ["Economy", "Monetary Policy", "Inflation"],
                "difficulty": 3,
                "linked_syllabus_nodes": ["Monetary Policy", "RBI"]
            },
            # Geography
            {
                "year": 2021,
                "paper": "GS1",
                "question_text": "Explain the concept of monsoon and its significance for Indian agriculture.",
                "answer_hint": "SW/NE monsoons, mechanisms, distribution, agricultural dependence, variability.",
                "topic_tags": ["Geography", "Monsoon", "Climate"],
                "difficulty": 2,
                "linked_syllabus_nodes": ["Climate", "Weather", "Agriculture"]
            },
            {
                "year": 2022,
                "paper": "GS1",
                "question_text": "Discuss the geopolitical significance of the Indian Ocean region.",
                "answer_hint": "Strategic location, trade routes, naval presence, maritime security, island nations.",
                "topic_tags": ["Geography", "Geopolitics", "Maritime"],
                "difficulty": 4,
                "linked_syllabus_nodes": ["Geography", "Geopolitics"]
            },
            # Environment
            {
                "year": 2023,
                "paper": "GS3",
                "question_text": "Critically analyze India's Climate Action commitments and progress towards Net Zero.",
                "answer_hint": "NDCs, Paris Agreement, RE targets, carbon emissions, challenges, policy gaps.",
                "topic_tags": ["Environment", "Climate Change", "Net Zero"],
                "difficulty": 5,
                "linked_syllabus_nodes": ["Environment", "Climate Change"]
            },
            {
                "year": 2022,
                "paper": "GS3",
                "question_text": "Discuss the challenges of implementing circular economy in India.",
                "answer_hint": "Waste management, recycling, resource scarcity, behavioral change, policy framework.",
                "topic_tags": ["Environment", "Circular Economy", "Sustainability"],
                "difficulty": 4,
                "linked_syllabus_nodes": ["Environment", "Sustainability"]
            },
            # History
            {
                "year": 2021,
                "paper": "GS1",
                "question_text": "Evaluate the role of caste system in medieval Indian society.",
                "answer_hint": "Varna system, occupation, mobility, regional variations, bhakti movement impact.",
                "topic_tags": ["History", "Medieval India", "Social Structure"],
                "difficulty": 3,
                "linked_syllabus_nodes": ["Medieval History", "Society"]
            },
            # Ethics
            {
                "year": 2023,
                "paper": "GS4",
                "question_text": "Discuss the ethical dimensions of autonomous weapons and their use in warfare.",
                "answer_hint": "International humanitarian law, accountability, human judgment, deterrence, regulatory frameworks.",
                "topic_tags": ["Ethics", "Technology", "Warfare"],
                "difficulty": 5,
                "linked_syllabus_nodes": ["Ethics", "International Relations"]
            },
        ]
        
        try:
            count = 0
            for pyq_data in sample_pyqs:
                # Check if exists
                result = await db.execute(
                    select(PYQ).where(
                        and_(
                            PYQ.year == pyq_data["year"],
                            PYQ.paper == pyq_data["paper"],
                            PYQ.question_text == pyq_data["question_text"]
                        )
                    )
                )
                if not result.scalar_one_or_none():
                    pyq = PYQ(**pyq_data)
                    db.add(pyq)
                    count += 1
            
            await db.commit()
            logger.info(f"Seeded {count} sample PYQs")
            return count
        except Exception as e:
            logger.error(f"Error seeding PYQs: {e}")
            await db.rollback()
            raise


pyq_service = PYQService()
