import logging
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.models.revision import RevisionCard, RevisionSession
from app.models.user import User
from app.services.ai_service import ai_service
import math

logger = logging.getLogger(__name__)


class SpacedRepetitionService:
    """
    Implements the SuperMemo 2 (SM-2) algorithm for optimal spaced repetition.
    
    Algorithm: https://en.wikipedia.org/wiki/Spaced_repetition#SM-2
    Quality ratings: 0-5 scale (0=complete blackout, 5=perfect response)
    """

    @staticmethod
    def calculate_next_review(
        ease_factor: float,
        interval: int,
        repetitions: int,
        quality_rating: int
    ) -> Dict[str, float | int]:
        """
        Calculate next review parameters using SM-2 algorithm.
        
        Args:
            ease_factor: Current ease factor (default 2.5)
            interval: Current interval in days
            repetitions: Number of successful repetitions
            quality_rating: Quality of response (0-5)
                0 = complete blackout
                1 = incorrect, serious errors
                2 = incorrect, minor errors
                3 = correct with serious difficulty
                4 = correct with minor difficulty
                5 = perfect response
        
        Returns:
            Dict with new ease_factor, interval_days, repetitions, due_date
        """
        if quality_rating < 3:
            # Restart the learning process
            new_interval = 1
            new_repetitions = 0
            new_ease_factor = max(1.3, ease_factor)
        else:
            # Successful recall
            if repetitions == 0:
                new_interval = 1
            elif repetitions == 1:
                new_interval = 6
            else:
                new_interval = round(interval * ease_factor)
            
            new_repetitions = repetitions + 1
            
            # Adjust ease factor based on quality
            new_ease_factor = max(
                1.3,
                ease_factor + 0.1 - (5 - quality_rating) * (0.08 + (5 - quality_rating) * 0.02)
            )
        
        # Calculate due date
        due_date = datetime.utcnow() + timedelta(days=new_interval)
        
        return {
            "ease_factor": round(new_ease_factor, 2),
            "interval_days": new_interval,
            "repetitions": new_repetitions,
            "due_date": due_date
        }

    @staticmethod
    async def get_due_cards(
        db: AsyncSession,
        user_id: int,
        limit: int = 20
    ) -> List[RevisionCard]:
        """
        Get cards due for review today, ordered by due date.
        
        Args:
            db: Database session
            user_id: User ID
            limit: Maximum number of cards to return
        
        Returns:
            List of due revision cards
        """
        try:
            result = await db.execute(
                select(RevisionCard)
                .where(
                    and_(
                        RevisionCard.user_id == user_id,
                        RevisionCard.due_date <= datetime.utcnow()
                    )
                )
                .order_by(RevisionCard.due_date)
                .limit(limit)
            )
            cards = result.scalars().all()
            logger.info(f"Retrieved {len(cards)} due cards for user {user_id}")
            return cards
        except Exception as e:
            logger.error(f"Error getting due cards: {e}")
            raise

    @staticmethod
    async def get_all_cards(
        db: AsyncSession,
        user_id: int,
        topic: Optional[str] = None,
        card_type: Optional[str] = None,
        limit: int = 100
    ) -> List[RevisionCard]:
        """
        Get all revision cards with optional filters.
        
        Args:
            db: Database session
            user_id: User ID
            topic: Optional topic filter
            card_type: Optional card type filter (concept/fact/date/formula)
            limit: Maximum number of cards
        
        Returns:
            List of revision cards
        """
        try:
            query = select(RevisionCard).where(RevisionCard.user_id == user_id)
            
            if topic:
                query = query.where(RevisionCard.topic == topic)
            if card_type:
                query = query.where(RevisionCard.card_type == card_type)
            
            query = query.order_by(RevisionCard.created_at.desc()).limit(limit)
            
            result = await db.execute(query)
            cards = result.scalars().all()
            logger.info(f"Retrieved {len(cards)} cards for user {user_id} with filters")
            return cards
        except Exception as e:
            logger.error(f"Error getting all cards: {e}")
            raise

    @staticmethod
    async def update_card_review(
        db: AsyncSession,
        card_id: int,
        quality_rating: int,
        user_id: int
    ) -> Dict:
        """
        Update card after review using SM-2 algorithm.
        
        Args:
            db: Database session
            card_id: Card ID to update
            quality_rating: Quality rating (0-5)
            user_id: User ID (for authorization)
        
        Returns:
            Dict with updated card info and XP awarded
        """
        try:
            # Fetch card
            result = await db.execute(
                select(RevisionCard).where(
                    and_(RevisionCard.id == card_id, RevisionCard.user_id == user_id)
                )
            )
            card = result.scalar_one_or_none()
            
            if not card:
                raise ValueError(f"Card {card_id} not found for user {user_id}")
            
            # Calculate SM-2 parameters
            sm2_result = SpacedRepetitionService.calculate_next_review(
                ease_factor=card.ease_factor,
                interval=card.interval_days,
                repetitions=card.repetitions,
                quality_rating=quality_rating
            )
            
            # Update card
            card.ease_factor = sm2_result["ease_factor"]
            card.interval_days = sm2_result["interval_days"]
            card.repetitions = sm2_result["repetitions"]
            card.due_date = sm2_result["due_date"]
            card.last_reviewed = datetime.utcnow()
            
            db.add(card)
            await db.commit()
            await db.refresh(card)
            
            # Calculate XP award
            xp_awarded = SpacedRepetitionService.calculate_xp(quality_rating, card.card_type)
            
            logger.info(f"Updated card {card_id}: quality={quality_rating}, xp={xp_awarded}")
            
            return {
                "card_id": card.id,
                "quality_rating": quality_rating,
                "next_interval": card.interval_days,
                "xp_awarded": xp_awarded,
                "due_date": card.due_date.isoformat()
            }
        except Exception as e:
            logger.error(f"Error updating card review: {e}")
            await db.rollback()
            raise

    @staticmethod
    async def auto_generate_cards_from_rag(
        db: AsyncSession,
        user_id: int,
        topic: str,
        rag_context: str,
        source_resource_id: Optional[int] = None
    ) -> List[RevisionCard]:
        """
        Auto-generate flashcards from RAG context using LLM.
        
        Args:
            db: Database session
            user_id: User ID
            topic: Topic name
            rag_context: Context from RAG system
            source_resource_id: Optional resource ID for traceability
        
        Returns:
            List of created revision cards
        """
        try:
            logger.info(f"Generating flashcards for {user_id}, topic={topic}")
            
            # Use LLM to generate card pairs
            prompt = f"""Generate 5 high-quality UPSC flashcard Q&A pairs from this context.
Topic: {topic}

Context:
{rag_context[:2000]}

Return ONLY a valid JSON array with this exact structure (no other text):
[
  {{"front": "question", "back": "answer", "type": "concept"}},
  {{"front": "question", "back": "answer", "type": "fact"}},
  ...
]

Types: concept, fact, date, formula

Important: Return ONLY the JSON array, nothing else."""
            
            response = await ai_service.llm.ainvoke([
                ("system", "You are a UPSC revision engine. Generate flashcards only as JSON."),
                ("human", prompt)
            ])
            
            response_text = response.content.strip()
            
            # Parse JSON response
            try:
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                cards_data = json.loads(response_text)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse LLM response as JSON: {e}")
                logger.warning(f"Response was: {response_text[:500]}")
                cards_data = []
            
            # Create revision cards
            created_cards = []
            for card_data in cards_data:
                if "front" in card_data and "back" in card_data:
                    new_card = RevisionCard(
                        user_id=user_id,
                        topic=topic,
                        front=card_data["front"],
                        back=card_data["back"],
                        card_type=card_data.get("type", "concept"),
                        source_resource_id=source_resource_id,
                        ease_factor=2.5,
                        interval_days=1,
                        repetitions=0,
                        due_date=datetime.utcnow()
                    )
                    db.add(new_card)
                    created_cards.append(new_card)
            
            if created_cards:
                await db.commit()
                logger.info(f"Created {len(created_cards)} flashcards for {user_id}")
            
            return created_cards
        except Exception as e:
            logger.error(f"Error generating flashcards: {e}")
            await db.rollback()
            raise

    @staticmethod
    async def manually_create_card(
        db: AsyncSession,
        user_id: int,
        topic: str,
        front: str,
        back: str,
        card_type: str = "concept",
        source_resource_id: Optional[int] = None
    ) -> RevisionCard:
        """
        Manually create a revision card.
        
        Args:
            db: Database session
            user_id: User ID
            topic: Topic name
            front: Front side (question)
            back: Back side (answer)
            card_type: Card type (concept/fact/date/formula)
            source_resource_id: Optional resource ID
        
        Returns:
            Created revision card
        """
        try:
            card = RevisionCard(
                user_id=user_id,
                topic=topic,
                front=front,
                back=back,
                card_type=card_type,
                source_resource_id=source_resource_id,
                ease_factor=2.5,
                interval_days=1,
                repetitions=0,
                due_date=datetime.utcnow()
            )
            db.add(card)
            await db.commit()
            await db.refresh(card)
            logger.info(f"Created card {card.id} for user {user_id}")
            return card
        except Exception as e:
            logger.error(f"Error creating card: {e}")
            await db.rollback()
            raise

    @staticmethod
    async def get_stats(
        db: AsyncSession,
        user_id: int
    ) -> Dict:
        """
        Get revision statistics for user.
        
        Args:
            db: Database session
            user_id: User ID
        
        Returns:
            Dict with stats
        """
        try:
            # Total cards
            total_result = await db.execute(
                select(RevisionCard).where(RevisionCard.user_id == user_id)
            )
            total_cards = len(total_result.scalars().all())
            
            # Due cards
            due_result = await db.execute(
                select(RevisionCard).where(
                    and_(
                        RevisionCard.user_id == user_id,
                        RevisionCard.due_date <= datetime.utcnow()
                    )
                )
            )
            cards_due_today = len(due_result.scalars().all())
            
            # Cards reviewed today
            today = datetime.utcnow().date()
            today_sessions_result = await db.execute(
                select(RevisionSession).where(
                    and_(
                        RevisionSession.user_id == user_id,
                        RevisionSession.date >= datetime.combine(today, datetime.min.time())
                    )
                )
            )
            today_sessions = today_sessions_result.scalars().all()
            cards_reviewed_today = sum(s.cards_reviewed for s in today_sessions)
            
            # Mastery percentage (cards with repetitions >= 5)
            mastery_result = await db.execute(
                select(RevisionCard).where(
                    and_(
                        RevisionCard.user_id == user_id,
                        RevisionCard.repetitions >= 5
                    )
                )
            )
            mastered_cards = len(mastery_result.scalars().all())
            mastery_pct = (mastered_cards / total_cards * 100) if total_cards > 0 else 0
            
            return {
                "total_cards": total_cards,
                "cards_due_today": cards_due_today,
                "cards_reviewed_today": cards_reviewed_today,
                "mastery_pct": round(mastery_pct, 2),
                "total_sessions": len(today_sessions)
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            raise

    @staticmethod
    def calculate_xp(quality_rating: int, card_type: str) -> int:
        """
        Calculate XP awarded based on quality and card type.
        
        Args:
            quality_rating: Quality rating (0-5)
            card_type: Card type (concept/fact/date/formula)
        
        Returns:
            XP points
        """
        base_xp = {
            "concept": 10,
            "fact": 5,
            "date": 3,
            "formula": 15
        }.get(card_type, 5)
        
        # Multiplier based on quality
        if quality_rating < 3:
            return 2  # Minimum XP for struggling
        elif quality_rating == 3:
            return base_xp
        elif quality_rating == 4:
            return int(base_xp * 1.5)
        else:  # quality_rating == 5
            return base_xp * 2


spaced_repetition_service = SpacedRepetitionService()
