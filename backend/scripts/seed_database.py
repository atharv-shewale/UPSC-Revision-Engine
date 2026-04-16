"""
Database seeding script for UPSC Revision Engine.
Populates all 10 features with realistic mock data for testing.
"""

import asyncio
from datetime import datetime, timedelta
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

import sys
sys.path.append('..')

from app.db.base import Base
from app.models.user import User
from app.models.flashcard import Flashcard, UserFlashcardProgress
from app.models.pyq import PYQ, UserPYQAttempt
from app.models.mcq import MCQ, UserMCQAnswer
from app.models.answer_writing import AnswerWriting, UserAnswerWriting
from app.models.current_affairs import CurrentAffair, UserCurrentAffairNote
from app.models.mock_test import MockTest, MockTestQuestion, UserMockTestAttempt, UserMockTestAnswer
from app.models.knowledge_graph import KnowledgeTopic, UserTopicProgress
from app.core.config import settings

DATABASE_URL = settings.DATABASE_URL


async def get_session():
    """Create async database session"""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    return async_session


async def create_test_users(session: AsyncSession):
    """Create 5 test user accounts"""
    users = [
        User(
            email="user1@example.com",
            full_name="Arjun Sharma",
            hashed_password="$2b$12$U9sP9C5.1L2l2lB9d8d0ueb5P5P5P5P5P5P5P5P5P5P5P5P5P5P5P",
            is_active=True,
        ),
        User(
            email="user2@example.com",
            full_name="Priya Patel",
            hashed_password="$2b$12$U9sP9C5.1L2l2lB9d8d0ueb5P5P5P5P5P5P5P5P5P5P5P5P5P5P5P",
            is_active=True,
        ),
        User(
            email="user3@example.com",
            full_name="Ravi Verma",
            hashed_password="$2b$12$U9sP9C5.1L2l2lB9d8d0ueb5P5P5P5P5P5P5P5P5P5P5P5P5P5P5P",
            is_active=True,
        ),
        User(
            email="user4@example.com",
            full_name="Anjali Singh",
            hashed_password="$2b$12$U9sP9C5.1L2l2lB9d8d0ueb5P5P5P5P5P5P5P5P5P5P5P5P5P5P5P",
            is_active=True,
        ),
        User(
            email="user5@example.com",
            full_name="Deepak Kumar",
            hashed_password="$2b$12$U9sP9C5.1L2l2lB9d8d0ueb5P5P5P5P5P5P5P5P5P5P5P5P5P5P5P",
            is_active=True,
        ),
    ]

    for user in users:
        session.add(user)

    await session.flush()
    print(f"✓ Created {len(users)} test users")
    return users


async def create_current_affairs(session: AsyncSession):
    """Create 100+ Current Affairs entries"""
    affairs = []
    categories = [1, 2, 3, 4, 5]  # 1-5 star rating
    papers = ["GS1", "GS2", "GS3", "GS4"]
    keywords_list = [
        ["India", "China", "Border"],
        ["Parliament", "Legislation", "Bill"],
        ["Technology", "AI", "Cybersecurity"],
        ["Climate", "Environment", "COP"],
        ["Economy", "RBI", "Inflation"],
        ["Defense", "Military", "NATO"],
        ["Health", "COVID", "Vaccine"],
        ["Education", "NEP", "Research"],
    ]

    for i in range(100):
        affairs.append(
            CurrentAffair(
                title=f"Current Affair #{i+1}: {'International' if i % 3 == 0 else 'National'} Development",
                description=f"Detailed description of current affair {i+1}. This covers important recent developments in UPSC exam context.",
                source=f"The {'Hindu' if i % 2 == 0 else 'Indian Express'}" if i < 50 else f"{'Reuters' if i % 2 == 0 else 'BBC'}",
                published_date=datetime.utcnow() - timedelta(days=i % 30),
                category=categories[i % 5],
                syllabus_papers=[papers[i % 4]],
                linked_topics=["Topic1", f"Topic{i % 20}"],
                keywords=keywords_list[i % len(keywords_list)],
                key_points=[
                    f"Key point 1 about affair {i+1}",
                    f"Key point 2 about affair {i+1}",
                    f"UPSC relevance for affair {i+1}",
                ],
            )
        )

    for affair in affairs:
        session.add(affair)

    await session.flush()
    print(f"✓ Created {len(affairs)} Current Affairs entries")
    return affairs


async def create_mock_tests(session: AsyncSession, users: list):
    """Create 10 full mock tests with 80+ questions each"""
    tests = []
    test_types = ["Full Length", "Part Test", "Section Test"]

    for i in range(10):
        questions_per_section = {
            "GS1": 20 + (i % 5),
            "GS2": 20 + (i % 5),
            "GS3": 20 + (i % 5),
            "GS4": 20 + (i % 5),
        }

        test = MockTest(
            title=f"Full Length Test {i+1}",
            description=f"Complete mock test #{i+1} covering all GS papers with detailed solutions.",
            test_type=test_types[i % 3],
            total_questions=80 + (i % 10),
            total_marks=250,
            duration_minutes=120,
            difficulty=["Easy", "Medium", "Hard"][i % 3],
            questions_per_section=questions_per_section,
            created_by=users[i % len(users)].id if users else 1,
            published_at=datetime.utcnow() - timedelta(days=30 - i),
            is_published=True,
        )
        tests.append(test)
        session.add(test)

    await session.flush()
    print(f"✓ Created {len(tests)} Mock Tests")

    # Create questions for each test
    questions = []
    options_set = [
        ("Option A", "Option B", "Option C", "Option D"),
        ("The First", "The Second", "The Third", "The Fourth"),
        ("Correct: Union", "State", "Center", "Private"),
        ("2012", "2015", "2018", "2020"),
    ]
    correct_options = ["A", "B", "C", "D"]
    sections = ["GS1", "GS2", "GS3", "GS4"]
    difficulties = ["Easy", "Medium", "Hard"]

    q_num = 1
    for test in tests:
        for section_idx in range(4):
            q_in_section = 20 + (q_num % 5)
            for j in range(q_in_section):
                opts = options_set[j % len(options_set)]
                question = MockTestQuestion(
                    test_id=test.id,
                    question_text=f"Question {q_num}: Consider the following about {sections[section_idx]}. Which of these is correct?",
                    question_number=q_num,
                    option_a=opts[0],
                    option_b=opts[1],
                    option_c=opts[2],
                    option_d=opts[3],
                    correct_option=correct_options[j % 4],
                    marks=2,
                    section=sections[section_idx],
                    difficulty=difficulties[j % 3],
                    topic_tags=[f"Topic{j % 20}", "Important"],
                    explanation=f"Detailed explanation for Q{q_num}. The answer is {correct_options[j % 4]} because...",
                    reference=f"Source: Standard textbook, Chapter {j % 10 + 1}",
                )
                questions.append(question)
                session.add(question)
                q_num += 1

    await session.flush()
    print(f"✓ Created {len(questions)} Mock Test Questions")
    return tests, questions


async def create_knowledge_topics(session: AsyncSession):
    """Create 50+ interconnected knowledge topics"""
    topics = []
    categories = ["History", "Geography", "Polity", "Economics", "Science", "Environment"]
    papers = ["GS1", "GS2", "GS3"]

    # Create main topics
    for i in range(50):
        topic = KnowledgeTopic(
            name=f"Knowledge Topic {i+1}: {categories[i % len(categories)]}",
            description=f"Comprehensive topic covering {categories[i % len(categories)]} concepts for UPSC exam.",
            category=categories[i % len(categories)],
            gs_papers=[papers[i % len(papers)]],
            prelims_relevant=i % 2 == 0,
            related_topic_ids=[j for j in range(max(0, i-2), min(50, i+3)) if j != i],
            flashcard_count=20 + (i % 30),
            pyq_count=10 + (i % 20),
            avg_accuracy=65 + (i % 30),
            users_studying=10 + (i % 40),
        )
        topics.append(topic)
        session.add(topic)

    await session.flush()
    print(f"✓ Created {len(topics)} Knowledge Topics")
    return topics


async def create_flashcards(session: AsyncSession, users: list, topics: list):
    """Create 200+ flashcards with user progress"""
    cards = []
    for i in range(200):
        card = Flashcard(
            topic_id=topics[i % len(topics)].id if topics else 1,
            front_text=f"Flashcard {i+1} - Question: What is the key concept?",
            back_text=f"Answer: This is a comprehensive answer to flashcard {i+1} with important details.",
            difficulty=["Easy", "Medium", "Hard"][i % 3],
            created_by=users[i % len(users)].id if users else 1,
            tags=["Important", f"Tag{i % 10}"],
        )
        cards.append(card)
        session.add(card)

    await session.flush()
    print(f"✓ Created {len(cards)} Flashcards")

    # Create user progress for flashcards
    progress = []
    for user in users:
        for i in range(50):
            card_idx = (user.id * 50 + i) % len(cards)
            p = UserFlashcardProgress(
                user_id=user.id,
                flashcard_id=cards[card_idx].id,
                easiness_factor=2.5,
                interval_days=1 + (i % 30),
                repetitions=i % 10,
                next_review_date=datetime.utcnow() + timedelta(days=i % 7),
                times_correct=i % 5,
                times_wrong=i % 3,
                last_reviewed_at=datetime.utcnow() - timedelta(hours=i),
            )
            progress.append(p)
            session.add(p)

    await session.flush()
    print(f"✓ Created {len(progress)} Flashcard Progress records")
    return cards


async def create_pyqs(session: AsyncSession, users: list):
    """Create 100+ Past Year Questions"""
    pyqs = []
    papers = ["GS1", "GS2", "GS3", "GS4"]
    years = list(range(2015, 2024))

    for i in range(100):
        pyq = PYQ(
            question_text=f"PYQ {i+1} ({years[i % len(years)]}): What is the significance of this historical/political event?",
            paper=papers[i % len(papers)],
            year=years[i % len(years)],
            marks=2 if i % 2 == 0 else 4,
            difficulty=["Easy", "Medium", "Hard"][i % 3],
            answer_key=f"Expected answer for PYQ {i+1}. Key points: Point 1, Point 2, Point 3.",
            topics=["Topic1", f"Topic{i % 20}"],
            source=f"UPSC CSE Prelims {years[i % len(years)]}",
        )
        pyqs.append(pyq)
        session.add(pyq)

    await session.flush()
    print(f"✓ Created {len(pyqs)} Past Year Questions")

    # Create user attempts
    attempts = []
    for user in users:
        for i in range(25):
            pyq_idx = (user.id * 25 + i) % len(pyqs)
            attempt = UserPYQAttempt(
                user_id=user.id,
                pyq_id=pyqs[pyq_idx].id,
                user_answer=f"User's answer attempt {i+1} with relevant points and analysis.",
                is_correct=i % 2 == 0,
                attempted_at=datetime.utcnow() - timedelta(hours=i * 2),
                time_spent_seconds=300 + (i * 30),
            )
            attempts.append(attempt)
            session.add(attempt)

    await session.flush()
    print(f"✓ Created {len(attempts)} PYQ Attempts")
    return pyqs


async def create_mcqs(session: AsyncSession, users: list):
    """Create 150+ MCQ questions"""
    mcqs = []
    topics = ["Polity", "History", "Geography", "Economics", "Science"]
    difficulties = ["Easy", "Medium", "Hard"]

    for i in range(150):
        mcq = MCQ(
            question_text=f"MCQ Question {i+1}: Which of the following is correct about {topics[i % len(topics)]}?",
            option_a=f"Incorrect option A for Q{i+1}",
            option_b=f"Correct option B for Q{i+1}",
            option_c=f"Incorrect option C for Q{i+1}",
            option_d=f"Incorrect option D for Q{i+1}",
            correct_option="B",
            marks=2,
            difficulty=difficulties[i % 3],
            topic=topics[i % len(topics)],
            exam_type="Prelims",
            explanation=f"Detailed explanation for MCQ {i+1}. The correct answer is B because...",
            has_hint=i % 3 == 0,
            hint_text=f"Hint for Q{i+1}: Think about..." if i % 3 == 0 else None,
        )
        mcqs.append(mcq)
        session.add(mcq)

    await session.flush()
    print(f"✓ Created {len(mcqs)} MCQ Questions")

    # Create user answers
    answers = []
    for user in users:
        for i in range(50):
            mcq_idx = (user.id * 50 + i) % len(mcqs)
            answer = UserMCQAnswer(
                user_id=user.id,
                mcq_id=mcqs[mcq_idx].id,
                selected_option=["A", "B", "C", "D"][i % 4],
                is_correct=i % 2 == 0,
                time_spent_seconds=60 + (i % 60),
                used_hint=i % 3 == 0,
                was_flagged=i % 5 == 0,
                answered_at=datetime.utcnow() - timedelta(hours=i),
            )
            answers.append(answer)
            session.add(answer)

    await session.flush()
    print(f"✓ Created {len(answers)} MCQ Answers")
    return mcqs


async def create_answer_writings(session: AsyncSession, users: list):
    """Create 50+ Answer Writing questions and evaluations"""
    writings = []
    papers = ["GS1", "GS2", "GS3"]

    for i in range(50):
        writing = AnswerWriting(
            question_text=f"Answer Writing Q{i+1}: Analyze the impact of {papers[i % len(papers)]} topic on India's development.",
            paper=papers[i % len(papers)],
            marks=15 if i % 2 == 0 else 20,
            time_limit_minutes=30,
            sample_answer=f"Sample answer for Q{i+1}. Introduction: Define the topic. Body: Discuss main points with examples. Conclusion: Summarize key takeaways.",
            topic_tags=[f"Topic{i % 20}", "Important"],
            difficulty=["Medium", "Hard"][i % 2],
        )
        writings.append(writing)
        session.add(writing)

    await session.flush()
    print(f"✓ Created {len(writings)} Answer Writing Questions")

    # Create user submissions
    submissions = []
    for user in users:
        for i in range(15):
            writing_idx = (user.id * 15 + i) % len(writings)
            submission = UserAnswerWriting(
                user_id=user.id,
                question_id=writings[writing_idx].id,
                user_answer=f"User's answer to Q{writing_idx+1}. Intro: Context about the topic. Body: Main arguments with examples. Conclusion: Final thoughts.",
                marks_obtained=10 + (i % 15),
                total_marks=writings[writing_idx].marks,
                ai_feedback=f"AI Feedback for answer {i+1}: Good structure but needs more examples.",
                submitted_at=datetime.utcnow() - timedelta(days=i),
                time_taken_minutes=25 + (i % 10),
            )
            submissions.append(submission)
            session.add(submission)

    await session.flush()
    print(f"✓ Created {len(submissions)} Answer Writing Submissions")
    return writings


async def create_user_progress(session: AsyncSession, users: list, topics: list):
    """Create user learning progress for Knowledge Graph"""
    progress_records = []

    for user in users:
        for i, topic in enumerate(topics[:20]):  # Create progress for first 20 topics
            progress = UserTopicProgress(
                user_id=user.id,
                topic_id=topic.id,
                flashcards_learned=10 + (i % 15),
                flashcards_mastered=5 + (i % 10),
                pyq_attempted=8 + (i % 12),
                pyq_correct=4 + (i % 8),
                overall_accuracy=60 + (i % 35),
                last_accuracy=55 + (i % 40),
                status=["not_started", "in_progress", "mastered"][i % 3],
                completion_percentage=30 + (i % 70),
                started_at=datetime.utcnow() - timedelta(days=30 - i),
                last_studied_at=datetime.utcnow() - timedelta(hours=i * 2),
                mastered_at=datetime.utcnow() - timedelta(days=15 - i) if i % 2 == 0 else None,
            )
            progress_records.append(progress)
            session.add(progress)

    await session.flush()
    print(f"✓ Created {len(progress_records)} User Topic Progress records")


async def seed_database():
    """Main seeding function"""
    print("🌱 Starting database seeding...\n")

    AsyncSessionLocal = await get_session()

    try:
        async with AsyncSessionLocal() as session:
            async with session.begin():
                # Create users
                users = await create_test_users(session)

                # Create all features
                affairs = await create_current_affairs(session)
                tests, test_questions = await create_mock_tests(session, users)
                topics = await create_knowledge_topics(session)
                cards = await create_flashcards(session, users, topics)
                pyqs = await create_pyqs(session, users)
                mcqs = await create_mcqs(session, users)
                writings = await create_answer_writings(session, users)
                await create_user_progress(session, users, topics)

                await session.commit()

        print("\n✅ Database seeding completed successfully!")
        print(f"\n📊 Summary:")
        print(f"   Users: {len(users)}")
        print(f"   Current Affairs: {len(affairs)}")
        print(f"   Mock Tests: {len(tests)} (with {len(test_questions)} questions)")
        print(f"   Knowledge Topics: {len(topics)}")
        print(f"   Flashcards: {len(cards)}")
        print(f"   Past Year Questions: {len(pyqs)}")
        print(f"   MCQ Questions: {len(mcqs)}")
        print(f"   Answer Writing Questions: {len(writings)}")

    except Exception as e:
        print(f"❌ Error during seeding: {str(e)}")
        raise
    finally:
        await AsyncSessionLocal.remove()


if __name__ == "__main__":
    asyncio.run(seed_database())
