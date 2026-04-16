# Import all the models, so that Base has them before being
# imported by Alembic
from app.db.base_class import Base  # noqa
from app.models.user import User  # noqa
from app.models.resource import Resource  # noqa
from app.models.syllabus import Syllabus  # noqa
from app.models.conversation import ConversationHistory  # noqa
from app.models.revision import RevisionCard, RevisionSession  # noqa
from app.models.pyq import PYQ, UserPYQAttempt  # noqa
from app.models.study_plan import StudyPreference, DailyPlan, WeakAreaProfile  # noqa
from app.models.gamification import UserStats, Achievement, DailyXP  # noqa
from app.models.chat_session import ChatSession, ChatMessage  # noqa
from app.models.mcq import MCQQuestion, MCQAttempt, MCQPerformance  # noqa
from app.models.answer_writing import AnswerWritingQuestion, AnswerWritingAttempt, AnswerWritingPerformance  # noqa
from app.models.current_affairs import CurrentAffair, UserCurrentAffairNote  # noqa
from app.models.mock_test import MockTest, MockTestQuestion, UserMockTestAttempt, UserMockTestAnswer  # noqa
from app.models.knowledge_graph import KnowledgeTopic, UserTopicProgress  # noqa
