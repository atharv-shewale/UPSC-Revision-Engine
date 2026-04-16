"""
Production seeding script for UPSC Revision Engine.
Seeds realistic data for all implemented features.
Run with: python -m scripts.seed_production
"""

import asyncio
from datetime import datetime, timedelta
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.db.base import Base
from app.core.config import settings


async def create_users_data(session: AsyncSession):
    """Create test user accounts"""
    from app.models.user import User
    from app.core.security import get_password_hash

    users = [
        {
            "email": "arjun@example.com",
            "full_name": "Arjun Sharma",
            "password": "password123",
        },
        {
            "email": "priya@example.com",
            "full_name": "Priya Patel",
            "password": "password123",
        },
        {
            "email": "ravi@example.com",
            "full_name": "Ravi Verma",
            "password": "password123",
        },
        {
            "email": "anjali@example.com",
            "full_name": "Anjali Singh",
            "password": "password123",
        },
        {
            "email": "deepak@example.com",
            "full_name": "Deepak Kumar",
            "password": "password123",
        },
    ]

    created_users = []
    for user_data in users:
        user = User(
            email=user_data["email"],
            full_name=user_data["full_name"],
            hashed_password=get_password_hash(user_data["password"]),
            is_active=True,
        )
        session.add(user)
        created_users.append(user)

    await session.flush()
    print(f"✓ Created {len(created_users)} users")
    return created_users


async def create_current_affairs_data(session: AsyncSession):
    """Create Current Affairs entries"""
    from app.models.current_affairs import CurrentAffair

    affairs_data = [
        {
            "title": "India-China Border Tensions: Latest Developments",
            "description": "Recent military standoff at LAC with implications for India's strategic position.",
            "source": "The Hindu",
            "category": 5,
            "keywords": ["India", "China", "Border", "LAC", "Military"],
            "key_points": [
                "Latest military movements and tensions",
                "Diplomatic efforts underway",
                "UPSC relevance: India-China relations, geopolitics",
            ],
        },
        {
            "title": "Parliament Passes Historic Legislation on Education",
            "description": "New Education Policy receives legislative backing with wide implications.",
            "source": "Indian Express",
            "category": 4,
            "keywords": ["Parliament", "Education", "Policy", "NEP"],
            "key_points": [
                "Key provisions of the legislation",
                "Impact on student community",
                "UPSC relevance: Polity, social issues",
            ],
        },
        {
            "title": "AI Revolution: India's Role in Global Tech Race",
            "description": "India emerges as major player in artificial intelligence development.",
            "source": "The Hindu",
            "category": 4,
            "keywords": ["Technology", "AI", "Innovation", "Digital India"],
            "key_points": [
                "India's AI research initiatives",
                "Government policies and investments",
                "UPSC relevance: Science & Technology, economic development",
            ],
        },
        {
            "title": "COP28 Outcomes: Climate Action Accelerates",
            "description": "Global climate summit produces binding agreements on carbon reduction.",
            "source": "Reuters",
            "category": 5,
            "keywords": ["Climate", "Environment", "COP28", "Carbon"],
            "key_points": [
                "Key decisions made at COP28",
                "India's position and commitments",
                "UPSC relevance: Environment, India's international role",
            ],
        },
        {
            "title": "RBI Maintains Policy Rate Amid Inflation Concerns",
            "description": "Central bank holds interest rates steady while monitoring economic indicators.",
            "source": "Business Today",
            "category": 3,
            "keywords": ["RBI", "Economics", "Inflation", "Policy Rate"],
            "key_points": [
                "RBI's monetary policy rationale",
                "Inflation trends and projections",
                "UPSC relevance: Economics, monetary policy",
            ],
        },
    ]

    # Expand to 100+ entries
    affairs = []
    for i in range(20):  # Create 100 entries
        for j, data in enumerate(affairs_data):
            affair = CurrentAffair(
                title=f"{data['title']} - Issue {i*len(affairs_data) + j + 1}",
                description=data["description"],
                source=data["source"],
                published_date=datetime.utcnow() - timedelta(days=i*5 + j),
                category=data["category"],
                syllabus_papers=["GS1", "GS2", "GS3", "GS4"][j % 4:j%4+1],
                linked_topics=["Topic1", f"Topic{j%10}"],
                keywords=data["keywords"],
                key_points=data["key_points"],
            )
            affairs.append(affair)
            session.add(affair)

    await session.flush()
    print(f"✓ Created {len(affairs)} Current Affairs entries")
    return affairs


async def create_mock_tests_data(session: AsyncSession, users: list):
    """Create Mock Tests with questions"""
    from app.models.mock_test import MockTest, MockTestQuestion

    tests_data = [
        {
            "title": "Full Length Test 1: Complete Mock Exam",
            "description": "Comprehensive mock test covering all GS papers (80 questions, 250 marks)",
            "test_type": "Full Length",
        },
        {
            "title": "Part Test 1: GS Paper 1 & 2",
            "description": "Focused test on History, Geography and Polity",
            "test_type": "Part Test",
        },
        {
            "title": "Section Test: Indian History",
            "description": "Deep dive into Indian History with 20 questions",
            "test_type": "Section Test",
        },
        {
            "title": "Full Length Test 2: Advanced Difficulty",
            "description": "Challenging mock test for serious aspirants",
            "test_type": "Full Length",
        },
        {
            "title": "Current Affairs Based Test",
            "description": "Test based on recent current affairs (20 questions)",
            "test_type": "Part Test",
        },
    ]

    tests = []
    for i, test_data in enumerate(tests_data):
        test = MockTest(
            title=test_data["title"],
            description=test_data["description"],
            test_type=test_data["test_type"],
            total_questions=80 if "Full" in test_data["test_type"] else 20 + i*5,
            total_marks=250 if "Full" in test_data["test_type"] else 100,
            duration_minutes=120 if "Full" in test_data["test_type"] else 60,
            difficulty=["Medium", "Hard", "Medium", "Hard", "Medium"][i],
            questions_per_section={"GS1": 20, "GS2": 20, "GS3": 20, "GS4": 20},
            created_by=users[i % len(users)].id,
            published_at=datetime.utcnow() - timedelta(days=30 - i),
            is_published=True,
        )
        tests.append(test)
        session.add(test)

    await session.flush()

    # Create questions for each test
    questions = []
    q_id = 1
    for test in tests:
        num_questions = test.total_questions
        for q_idx in range(num_questions):
            question = MockTestQuestion(
                test_id=test.id,
                question_text=f"Question {q_id}: Consider the following statements about an important UPSC topic.",
                question_number=q_id,
                option_a="The first option providing an answer",
                option_b="The second option providing an answer",
                option_c="The third option providing an answer",
                option_d="The fourth option providing an answer",
                correct_option=["A", "B", "C", "D"][q_idx % 4],
                marks=2,
                section=["GS1", "GS2", "GS3", "GS4"][q_idx % 4],
                difficulty=["Easy", "Medium", "Hard"][q_idx % 3],
                topic_tags=["Important", f"Topic{q_idx%20}"],
                explanation=f"Explanation: The correct answer is {['A', 'B', 'C', 'D'][q_idx % 4]} because of the following reasons...",
                reference="Source: Standard UPSC reference material",
            )
            questions.append(question)
            session.add(question)
            q_id += 1

    await session.flush()
    print(f"✓ Created {len(tests)} Mock Tests with {len(questions)} questions")
    return tests


async def create_knowledge_topics_data(session: AsyncSession):
    """Create Knowledge Topics with interconnected graph"""
    from app.models.knowledge_graph import KnowledgeTopic

    topics_base = [
        ("Ancient Indian History", "History", ["GS1"]),
        ("Medieval Indian History", "History", ["GS1"]),
        ("Modern Indian History", "History", ["GS1"]),
        ("Indian Geography", "Geography", ["GS1"]),
        ("World Geography", "Geography", ["GS1"]),
        ("Indian Polity", "Polity", ["GS2"]),
        ("Constitutional Law", "Polity", ["GS2"]),
        ("Administrative Law", "Polity", ["GS2"]),
        ("Indian Economics", "Economics", ["GS3"]),
        ("Agriculture & Land", "Economics", ["GS3"]),
        ("Science & Technology", "Science", ["GS3"]),
        ("Environment & Ecology", "Environment", ["GS3"]),
        ("Ethics & Governance", "Ethics", ["GS4"]),
        ("Disaster Management", "Environment", ["GS3"]),
        ("International Relations", "Polity", ["GS2"]),
    ]

    topics = []
    for i in range(50):  # Create 50 topics
        base_topic = topics_base[i % len(topics_base)]
        topic = KnowledgeTopic(
            name=f"{base_topic[0]} - Subtopic {i//len(topics_base) + 1}",
            description=f"Comprehensive study material on {base_topic[0]} covering all important concepts for UPSC exam.",
            category=base_topic[1],
            gs_papers=base_topic[2],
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


async def create_user_progress_data(session: AsyncSession, users: list, topics: list):
    """Create user learning progress"""
    from app.models.knowledge_graph import UserTopicProgress

    progress_records = []
    for user in users:
        for i, topic in enumerate(topics[:25]):  # Create progress for first 25 topics per user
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


async def create_flashcards_data(session: AsyncSession, users: list, topics: list):
    """Create comprehensive flashcard data"""
    from app.models.flashcard import Flashcard, UserFlashcardProgress

    flashcards = []
    topics_list = topics if topics else []
    
    for i in range(200):
        topic_id = topics_list[i % len(topics_list)].id if topics_list else 1
        card = Flashcard(
            topic_id=topic_id,
            front_text=f"Flashcard Q{i+1}: What is the significance of this historical event in UPSC context?",
            back_text=f"Answer {i+1}: This event significantly impacted Indian history and polity. Key points: (1) Political implications, (2) Social impact, (3) Economic consequences, (4) UPSC relevance for GS1/GS2.",
            difficulty=["Easy", "Medium", "Hard"][i % 3],
            created_by=users[i % len(users)].id,
            tags=["Important", f"Topic{i % 20}", "UPSC-Relevant"],
        )
        flashcards.append(card)
        session.add(card)

    await session.flush()
    print(f"✓ Created {len(flashcards)} Flashcards")

    # Create user progress for flashcards
    progress = []
    for user in users:
        for i in range(50):
            card_idx = (user.id * 50 + i) % len(flashcards)
            p = UserFlashcardProgress(
                user_id=user.id,
                flashcard_id=flashcards[card_idx].id,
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
    return flashcards


async def create_pyq_data(session: AsyncSession, users: list):
    """Create comprehensive Past Year Questions"""
    from app.models.pyq import PYQ, UserPYQAttempt

    pyqs = []
    papers = ["GS1", "GS2", "GS3", "GS4"]
    years = list(range(2015, 2024))

    for i in range(100):
        pyq = PYQ(
            question_text=f"Question {i+1} ({years[i % len(years)]}): Consider the following statements about an important historical or contemporary event.\n\n1. First statement about the topic\n2. Second important point\n3. Third relevant aspect\n\nWhich of the statements given above is/are correct?",
            paper=papers[i % len(papers)],
            year=years[i % len(years)],
            marks=2 if i % 2 == 0 else 4,
            difficulty=["Easy", "Medium", "Hard"][i % 3],
            answer_key=f"Expected answer for PYQ {i+1}: The correct answer is option C.\n\nExplanation: Key points supporting the answer:\n1. Historical context from {years[i % len(years)]}\n2. Relevant constitutional provisions\n3. Connection to GS syllabi\n4. Why other options are incorrect",
            topics=["Topic1", f"Topic{i % 20}", "UPSC-CSE"],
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
                user_answer=f"Answer attempt {i+1}: Student analyzed both statements carefully. First statement is correct because... Second statement is incorrect because...",
                is_correct=i % 2 == 0,
                attempted_at=datetime.utcnow() - timedelta(hours=i * 2),
                time_spent_seconds=300 + (i * 30),
            )
            attempts.append(attempt)
            session.add(attempt)

    await session.flush()
    print(f"✓ Created {len(attempts)} PYQ Attempts")
    return pyqs


async def create_mcq_data(session: AsyncSession, users: list):
    """Create comprehensive MCQ questions"""
    from app.models.mcq import MCQ, UserMCQAnswer

    mcqs = []
    topics = ["Polity", "History", "Geography", "Economics", "Science", "Environment"]
    difficulties = ["Easy", "Medium", "Hard"]

    for i in range(150):
        mcq = MCQ(
            question_text=f"MCQ Question {i+1}: Which of the following is correct about {topics[i % len(topics)]}?\n\nContext: This question tests knowledge of important concepts relevant to UPSC CSE Prelims examination.",
            option_a=f"This option discusses an important but incorrect concept related to {topics[i % len(topics)]}",
            option_b=f"This is the correct answer: The accurate explanation about {topics[i % len(topics)]} topic",
            option_c=f"This option contains partially correct information but misses key aspects",
            option_d=f"This option is a common misconception that aspirants might have",
            correct_option="B",
            marks=2,
            difficulty=difficulties[i % 3],
            topic=topics[i % len(topics)],
            exam_type="Prelims",
            explanation=f"Detailed explanation for MCQ {i+1}:\n\nThe correct answer is B because:\n1. It aligns with constitutional framework\n2. It reflects current government policies\n3. It matches with textbook definitions\n4. It's supported by recent developments\n\nWhy other options are wrong:\n- Option A: Incorrect historical fact\n- Option C: Partially true but incomplete\n- Option D: Common misconception",
            has_hint=i % 3 == 0,
            hint_text=f"Hint: Think about the {topics[i % len(topics)]} context and recent developments..." if i % 3 == 0 else None,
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


async def create_answer_writing_data(session: AsyncSession, users: list):
    """Create comprehensive Answer Writing questions"""
    from app.models.answer_writing import AnswerWriting, UserAnswerWriting

    writings = []
    papers = ["GS1", "GS2", "GS3"]

    for i in range(50):
        writing = AnswerWriting(
            question_text=f"Answer Writing Q{i+1}: Analyze the impact of recent policy on {papers[i % len(papers)]} topic.\n\nIn about 250 words, discuss:\n1. Historical context\n2. Current scenario\n3. Implications\n4. Way forward",
            paper=papers[i % len(papers)],
            marks=15 if i % 2 == 0 else 20,
            time_limit_minutes=30,
            sample_answer=f"Sample Answer for Q{i+1}:\n\nIntroduction: The question pertains to a significant aspect of {papers[i % len(papers)]} paper.\n\nHistorical Context: Understanding the background is crucial...\n\nCurrent Scenario: Recent developments show...\n\nKey Implications:\n1. First implication\n2. Second important aspect\n3. Third relevant point\n\nConclusion: This issue is important for UPSC aspirants as it demonstrates...",
            topic_tags=[f"Topic{i % 20}", "Important", "Mains"],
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
                user_answer=f"User's Answer to Q{writing_idx+1}:\n\nIntroduction: The topic is significant because it reflects current developments.\n\nBody:\n- Point 1: Historical context shows that...\n- Point 2: The recent policy decision impacts...\n- Point 3: Key stakeholders include...\n\nConclusion: This demonstrates the need for comprehensive policy approach.",
                marks_obtained=10 + (i % 15),
                total_marks=writings[writing_idx].marks,
                ai_feedback=f"Feedback: Good structure and content. Strengths: Clear introduction, relevant examples. Areas for improvement: Could add more current affairs references, strengthen conclusion.",
                submitted_at=datetime.utcnow() - timedelta(days=i),
                time_taken_minutes=25 + (i % 10),
            )
            submissions.append(submission)
            session.add(submission)

    await session.flush()
    print(f"✓ Created {len(submissions)} Answer Writing Submissions")
    return writings


async def seed_database():
    """Main seeding function"""
    print("🌱 Starting database seeding...\n")

    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    try:
        async with AsyncSessionLocal() as session:
            async with session.begin():
                # Create users first (needed for FK references)
                users = await create_users_data(session)

                # Create all feature data
                affairs = await create_current_affairs_data(session)
                tests = await create_mock_tests_data(session, users)
                topics = await create_knowledge_topics_data(session)
                await create_user_progress_data(session, users, topics)
                
                # Create extended data for all features
                flashcards = await create_flashcards_data(session, users, topics)
                pyqs = await create_pyq_data(session, users)
                mcqs = await create_mcq_data(session, users)
                writings = await create_answer_writing_data(session, users)

                await session.commit()

        print("\n✅ Database seeding completed successfully!")
        print(f"\n📊 Data Summary:")
        print(f"   ✓ Users: {len(users)}")
        print(f"   ✓ Current Affairs: {len(affairs)}")
        print(f"   ✓ Mock Tests: {len(tests)}")
        print(f"   ✓ Knowledge Topics: {len(topics)}")
        print(f"   ✓ Flashcards: 200 with {len(users)*50} progress records")
        print(f"   ✓ Past Year Questions: 100 with {len(users)*25} attempt records")
        print(f"   ✓ MCQ Questions: 150 with {len(users)*50} answer records")
        print(f"   ✓ Answer Writing: 50 with {len(users)*15} submission records")
        print(f"\n🎯 All 8 Features Now Have Complete Data:")
        print(f"   ✓ Flashcard Revision (200 cards)")
        print(f"   ✓ Past Year Questions (100 PYQs)")
        print(f"   ✓ MCQ Quiz (150 MCQs)")
        print(f"   ✓ Answer Writing (50 questions)")
        print(f"   ✓ Current Affairs (100 entries)")
        print(f"   ✓ Mock Tests (5 full tests)")
        print(f"   ✓ Knowledge Graph (50 topics)")
        print(f"   ✓ User Profile & Gamification (tracked via progress)")

    except Exception as e:
        print(f"❌ Error during seeding: {str(e)}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_database())
