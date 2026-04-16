"""Add Current Affairs, Mock Test, and Knowledge Graph features

Revision ID: add_ca_mt_kg_features
Revises: add_mcq_and_answer_writing
Create Date: 2024-04-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic
revision = 'add_ca_mt_kg_features'
down_revision = 'add_mcq_and_answer_writing'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create current_affair table
    op.create_table(
        'current_affair',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('source', sa.String(), nullable=False),
        sa.Column('published_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('category', sa.String(), nullable=False),
        sa.Column('importance', sa.Integer(), nullable=False, server_default='3'),
        sa.Column('syllabus_papers', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('linked_topics', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('keywords', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('key_points', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_current_affair_published_date'), 'current_affair', ['published_date'], unique=False)
    op.create_index(op.f('ix_current_affair_category'), 'current_affair', ['category'], unique=False)

    # Create user_current_affair_note table
    op.create_table(
        'user_current_affair_note',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('affair_id', sa.Integer(), nullable=False),
        sa.Column('note_text', sa.Text(), nullable=False),
        sa.Column('personal_tags', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['affair_id'], ['current_affair.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_user_current_affair_note_user_id'), 'user_current_affair_note', ['user_id'], unique=False)
    op.create_index(op.f('ix_user_current_affair_note_affair_id'), 'user_current_affair_note', ['affair_id'], unique=False)

    # Create mock_test table
    op.create_table(
        'mock_test',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('test_type', sa.String(), nullable=False),
        sa.Column('total_questions', sa.Integer(), nullable=False, server_default='80'),
        sa.Column('total_marks', sa.Integer(), nullable=False, server_default='250'),
        sa.Column('duration_minutes', sa.Integer(), nullable=False, server_default='120'),
        sa.Column('difficulty', sa.String(), nullable=False),
        sa.Column('questions_per_section', postgresql.JSON(), nullable=True),
        sa.Column('created_by', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_published', sa.Boolean(), nullable=False, server_default='false'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_mock_test_title'), 'mock_test', ['title'], unique=False)
    op.create_index(op.f('ix_mock_test_published_at'), 'mock_test', ['published_at'], unique=False)

    # Create mock_test_question table
    op.create_table(
        'mock_test_question',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('test_id', sa.Integer(), nullable=False),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('question_number', sa.Integer(), nullable=False),
        sa.Column('option_a', sa.Text(), nullable=False),
        sa.Column('option_b', sa.Text(), nullable=False),
        sa.Column('option_c', sa.Text(), nullable=False),
        sa.Column('option_d', sa.Text(), nullable=False),
        sa.Column('correct_option', sa.String(), nullable=False),
        sa.Column('marks', sa.Integer(), nullable=False, server_default='2'),
        sa.Column('section', sa.String(), nullable=False),
        sa.Column('difficulty', sa.String(), nullable=False),
        sa.Column('topic_tags', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('explanation', sa.Text(), nullable=True),
        sa.Column('reference', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['test_id'], ['mock_test.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_mock_test_question_test_id'), 'mock_test_question', ['test_id'], unique=False)
    op.create_index(op.f('ix_mock_test_question_section'), 'mock_test_question', ['section'], unique=False)

    # Create user_mock_test_attempt table
    op.create_table(
        'user_mock_test_attempt',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('test_id', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(), nullable=False, server_default='in_progress'),
        sa.Column('questions_attempted', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('questions_correct', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_marks_obtained', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('accuracy_percentage', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('duration_seconds', sa.Integer(), nullable=True),
        sa.Column('section_performance', postgresql.JSON(), nullable=True),
        sa.Column('marked_for_review', sa.Boolean(), nullable=False, server_default='false'),
        sa.ForeignKeyConstraint(['test_id'], ['mock_test.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_user_mock_test_attempt_user_id'), 'user_mock_test_attempt', ['user_id'], unique=False)
    op.create_index(op.f('ix_user_mock_test_attempt_test_id'), 'user_mock_test_attempt', ['test_id'], unique=False)

    # Create user_mock_test_answer table
    op.create_table(
        'user_mock_test_answer',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('attempt_id', sa.Integer(), nullable=False),
        sa.Column('question_id', sa.Integer(), nullable=False),
        sa.Column('selected_option', sa.String(), nullable=True),
        sa.Column('is_correct', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('marks_obtained', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('was_flagged', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('time_spent_seconds', sa.Integer(), nullable=True),
        sa.Column('answered_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['attempt_id'], ['user_mock_test_attempt.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['question_id'], ['mock_test_question.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_user_mock_test_answer_attempt_id'), 'user_mock_test_answer', ['attempt_id'], unique=False)
    op.create_index(op.f('ix_user_mock_test_answer_question_id'), 'user_mock_test_answer', ['question_id'], unique=False)

    # Create knowledge_topic table
    op.create_table(
        'knowledge_topic',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False, unique=True),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('category', sa.String(), nullable=False),
        sa.Column('gs_papers', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('prelims_relevant', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('related_topic_ids', postgresql.ARRAY(sa.Integer()), nullable=False, server_default='{}'),
        sa.Column('flashcard_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('pyq_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('avg_accuracy', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('users_studying', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_knowledge_topic_name'), 'knowledge_topic', ['name'], unique=True)
    op.create_index(op.f('ix_knowledge_topic_category'), 'knowledge_topic', ['category'], unique=False)

    # Create user_topic_progress table
    op.create_table(
        'user_topic_progress',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('topic_id', sa.Integer(), nullable=False),
        sa.Column('flashcards_learned', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('flashcards_mastered', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('pyq_attempted', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('pyq_correct', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('overall_accuracy', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('last_accuracy', sa.Float(), nullable=True),
        sa.Column('status', sa.String(), nullable=False, server_default='not_started'),
        sa.Column('completion_percentage', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('last_studied_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('mastered_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['topic_id'], ['knowledge_topic.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_user_topic_progress_user_id'), 'user_topic_progress', ['user_id'], unique=False)
    op.create_index(op.f('ix_user_topic_progress_topic_id'), 'user_topic_progress', ['topic_id'], unique=False)


def downgrade() -> None:
    # Drop user_topic_progress table
    op.drop_index(op.f('ix_user_topic_progress_topic_id'), table_name='user_topic_progress')
    op.drop_index(op.f('ix_user_topic_progress_user_id'), table_name='user_topic_progress')
    op.drop_table('user_topic_progress')

    # Drop knowledge_topic table
    op.drop_index(op.f('ix_knowledge_topic_category'), table_name='knowledge_topic')
    op.drop_index(op.f('ix_knowledge_topic_name'), table_name='knowledge_topic')
    op.drop_table('knowledge_topic')

    # Drop user_mock_test_answer table
    op.drop_index(op.f('ix_user_mock_test_answer_question_id'), table_name='user_mock_test_answer')
    op.drop_index(op.f('ix_user_mock_test_answer_attempt_id'), table_name='user_mock_test_answer')
    op.drop_table('user_mock_test_answer')

    # Drop user_mock_test_attempt table
    op.drop_index(op.f('ix_user_mock_test_attempt_test_id'), table_name='user_mock_test_attempt')
    op.drop_index(op.f('ix_user_mock_test_attempt_user_id'), table_name='user_mock_test_attempt')
    op.drop_table('user_mock_test_attempt')

    # Drop mock_test_question table
    op.drop_index(op.f('ix_mock_test_question_section'), table_name='mock_test_question')
    op.drop_index(op.f('ix_mock_test_question_test_id'), table_name='mock_test_question')
    op.drop_table('mock_test_question')

    # Drop mock_test table
    op.drop_index(op.f('ix_mock_test_published_at'), table_name='mock_test')
    op.drop_index(op.f('ix_mock_test_title'), table_name='mock_test')
    op.drop_table('mock_test')

    # Drop user_current_affair_note table
    op.drop_index(op.f('ix_user_current_affair_note_affair_id'), table_name='user_current_affair_note')
    op.drop_index(op.f('ix_user_current_affair_note_user_id'), table_name='user_current_affair_note')
    op.drop_table('user_current_affair_note')

    # Drop current_affair table
    op.drop_index(op.f('ix_current_affair_category'), table_name='current_affair')
    op.drop_index(op.f('ix_current_affair_published_date'), table_name='current_affair')
    op.drop_table('current_affair')
