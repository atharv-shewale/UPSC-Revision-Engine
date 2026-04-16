"""Add MCQ and Answer Writing features

Revision ID: add_mcq_and_answer_writing
Revises: add_revision_engine_features
Create Date: 2026-04-16 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_mcq_and_answer_writing'
down_revision = 'add_revision_engine_features'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create mcq_question table
    op.create_table(
        'mcq_question',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('option_a', sa.Text(), nullable=False),
        sa.Column('option_b', sa.Text(), nullable=False),
        sa.Column('option_c', sa.Text(), nullable=False),
        sa.Column('option_d', sa.Text(), nullable=False),
        sa.Column('correct_option', sa.String(), nullable=False),
        sa.Column('explanation', sa.Text(), nullable=False),
        sa.Column('eliminator_hint', sa.Text(), nullable=True),
        sa.Column('difficulty', sa.String(), nullable=False),
        sa.Column('topic_tag', sa.String(), nullable=False),
        sa.Column('subject', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_mcq_question_id', 'id'),
        sa.Index('ix_mcq_question_topic_tag', 'topic_tag'),
        sa.Index('ix_mcq_question_subject', 'subject')
    )

    # Create mcq_attempt table
    op.create_table(
        'mcq_attempt',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('question_id', sa.Integer(), nullable=False),
        sa.Column('selected_option', sa.String(), nullable=False),
        sa.Column('is_correct', sa.Boolean(), nullable=False),
        sa.Column('time_taken_seconds', sa.Integer(), nullable=True),
        sa.Column('marks_obtained', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('used_eliminator', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('was_flagged', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('attempted_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['question_id'], ['mcq_question.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_mcq_attempt_id', 'id'),
        sa.Index('ix_mcq_attempt_user_id', 'user_id'),
        sa.Index('ix_mcq_attempt_attempted_at', 'attempted_at')
    )

    # Create mcq_performance table
    op.create_table(
        'mcq_performance',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('total_attempted', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('correct_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('accuracy_percentage', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('total_marks_obtained', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('subject_performance', postgresql.JSON(), nullable=True),
        sa.Column('topic_performance', postgresql.JSON(), nullable=True),
        sa.Column('easy_accuracy', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('medium_accuracy', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('hard_accuracy', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('weak_areas', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id'),
        sa.Index('ix_mcq_performance_id', 'id')
    )

    # Create answer_writing_question table
    op.create_table(
        'answer_writing_question',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('marks', sa.Integer(), nullable=False, server_default='15'),
        sa.Column('time_limit_minutes', sa.Integer(), nullable=False, server_default='15'),
        sa.Column('difficulty', sa.String(), nullable=False),
        sa.Column('year', sa.Integer(), nullable=True),
        sa.Column('paper', sa.String(), nullable=False),
        sa.Column('topic_tags', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('syllabus_references', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('model_intro_points', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('model_body_structure', sa.Text(), nullable=True),
        sa.Column('model_conclusion', sa.Text(), nullable=True),
        sa.Column('key_dimensions', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_answer_writing_question_id', 'id'),
        sa.Index('ix_answer_writing_question_year', 'year'),
        sa.Index('ix_answer_writing_question_paper', 'paper')
    )

    # Create answer_writing_attempt table
    op.create_table(
        'answer_writing_attempt',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('question_id', sa.Integer(), nullable=False),
        sa.Column('user_answer', sa.Text(), nullable=False),
        sa.Column('word_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('ai_score', sa.Float(), nullable=True),
        sa.Column('band', sa.String(), nullable=True),
        sa.Column('evaluation_metadata', postgresql.JSON(), nullable=True),
        sa.Column('intro_score', sa.Float(), nullable=True),
        sa.Column('body_score', sa.Float(), nullable=True),
        sa.Column('conclusion_score', sa.Float(), nullable=True),
        sa.Column('language_score', sa.Float(), nullable=True),
        sa.Column('examiner_comments', sa.Text(), nullable=True),
        sa.Column('missing_dimensions', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('suggested_keywords', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('improvement_suggestions', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('is_draft', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('evaluated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['question_id'], ['answer_writing_question.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_answer_writing_attempt_id', 'id'),
        sa.Index('ix_answer_writing_attempt_user_id', 'user_id')
    )

    # Create answer_writing_performance table
    op.create_table(
        'answer_writing_performance',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('total_attempted', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_marks_obtained', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('average_score', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('average_band', sa.String(), nullable=True),
        sa.Column('paper_performance', postgresql.JSON(), nullable=True),
        sa.Column('weak_dimensions', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('common_mistakes', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('improvement_areas', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('average_word_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('average_time_taken_minutes', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_time_spent_minutes', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id'),
        sa.Index('ix_answer_writing_performance_id', 'id')
    )


def downgrade() -> None:
    op.drop_table('answer_writing_performance')
    op.drop_table('answer_writing_attempt')
    op.drop_table('answer_writing_question')
    op.drop_table('mcq_performance')
    op.drop_table('mcq_attempt')
    op.drop_table('mcq_question')
