"""Add UPSC Revision Engine features

Revision ID: add_revision_engine_features
Revises: 3137ab2392ab
Create Date: 2026-04-15 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_revision_engine_features'
down_revision = '3137ab2392ab'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create revision_card table
    op.create_table(
        'revision_card',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('topic', sa.String(), nullable=False),
        sa.Column('front', sa.Text(), nullable=False),
        sa.Column('back', sa.Text(), nullable=False),
        sa.Column('card_type', sa.String(), nullable=False),
        sa.Column('ease_factor', sa.Float(), nullable=False, server_default='2.5'),
        sa.Column('interval_days', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('repetitions', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('due_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_reviewed', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('source_resource_id', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['source_resource_id'], ['resource.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_revision_card_id', 'id'),
        sa.Index('ix_revision_card_user_id', 'user_id'),
        sa.Index('ix_revision_card_topic', 'topic'),
        sa.Index('ix_revision_card_due_date', 'due_date')
    )

    # Create revision_session table
    op.create_table(
        'revision_session',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('date', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('cards_reviewed', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('correct_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('duration_seconds', sa.Integer(), nullable=False, server_default='0'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_revision_session_id', 'id'),
        sa.Index('ix_revision_session_user_id', 'user_id')
    )

    # Create pyq table
    op.create_table(
        'pyq',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('year', sa.Integer(), nullable=False),
        sa.Column('paper', sa.String(), nullable=False),
        sa.Column('question_text', sa.Text(), nullable=False),
        sa.Column('answer_hint', sa.Text(), nullable=True),
        sa.Column('topic_tags', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('difficulty', sa.Integer(), nullable=False, server_default='3'),
        sa.Column('times_appeared', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('linked_syllabus_nodes', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_pyq_id', 'id'),
        sa.Index('ix_pyq_year', 'year'),
        sa.Index('ix_pyq_paper', 'paper')
    )

    # Create user_pyq_attempt table
    op.create_table(
        'user_pyq_attempt',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('pyq_id', sa.Integer(), nullable=False),
        sa.Column('user_answer', sa.Text(), nullable=True),
        sa.Column('ai_score', sa.Float(), nullable=True),
        sa.Column('ai_feedback', sa.Text(), nullable=True),
        sa.Column('evaluation_metadata', postgresql.JSON(), nullable=True),
        sa.Column('attempted_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['pyq_id'], ['pyq.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_user_pyq_attempt_id', 'id'),
        sa.Index('ix_user_pyq_attempt_user_id', 'user_id'),
        sa.Index('ix_user_pyq_attempt_attempted_at', 'attempted_at')
    )

    # Create study_preference table
    op.create_table(
        'study_preference',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('exam_date', sa.Date(), nullable=True),
        sa.Column('daily_hours', sa.Float(), nullable=False, server_default='4.0'),
        sa.Column('target_rank', sa.Integer(), nullable=True),
        sa.Column('weak_subjects', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('strong_subjects', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('preferences_metadata', postgresql.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )

    # Create daily_plan table
    op.create_table(
        'daily_plan',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('topics_planned', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('topics_completed', postgresql.ARRAY(sa.String()), nullable=False, server_default='{}'),
        sa.Column('revision_minutes_target', sa.Integer(), nullable=False, server_default='240'),
        sa.Column('revision_minutes_actual', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('score_for_day', sa.Float(), nullable=True),
        sa.Column('plan_structure', postgresql.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_daily_plan_id', 'id'),
        sa.Index('ix_daily_plan_user_id', 'user_id')
    )

    # Create weak_area_profile table
    op.create_table(
        'weak_area_profile',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('subject', sa.String(), nullable=False),
        sa.Column('topic', sa.String(), nullable=False),
        sa.Column('weakness_score', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('last_assessed', sa.DateTime(timezone=True), nullable=True),
        sa.Column('assessment_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('performance_metadata', postgresql.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_weak_area_profile_id', 'id'),
        sa.Index('ix_weak_area_profile_user_id', 'user_id'),
        sa.Index('ix_weak_area_profile_topic', 'topic')
    )

    # Create user_stats table
    op.create_table(
        'user_stats',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('current_streak', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('longest_streak', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_xp', sa.Integer(), nullable=False, server_default='0', index=True),
        sa.Column('level', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('total_cards_reviewed', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_mcqs_attempted', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_pyqs_attempted', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('last_active_date', sa.Date(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )

    # Create achievement table
    op.create_table(
        'achievement',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('stats_id', sa.Integer(), nullable=False),
        sa.Column('badge_type', sa.String(), nullable=False, index=True),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('icon_emoji', sa.String(), nullable=False, server_default='🏆'),
        sa.Column('badge_metadata', postgresql.JSON(), nullable=True),
        sa.Column('earned_at', sa.DateTime(timezone=True), server_default=sa.func.now(), index=True),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['stats_id'], ['user_stats.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_achievement_id', 'id'),
        sa.Index('ix_achievement_user_id', 'user_id')
    )

    # Create daily_xp table
    op.create_table(
        'daily_xp',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('xp_earned', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('breakdown', postgresql.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_daily_xp_id', 'id'),
        sa.Index('ix_daily_xp_user_id', 'user_id')
    )

    # Create chat_session table
    op.create_table(
        'chat_session',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(), nullable=True),
        sa.Column('topic_focus', sa.String(), nullable=True),
        sa.Column('message_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), index=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.Column('last_message_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_chat_session_id', 'id'),
        sa.Index('ix_chat_session_user_id', 'user_id')
    )

    # Create chat_message table
    op.create_table(
        'chat_message',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('session_id', sa.Integer(), nullable=False),
        sa.Column('role', sa.String(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('message_metadata', postgresql.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), index=True),
        sa.ForeignKeyConstraint(['session_id'], ['chat_session.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.Index('ix_chat_message_id', 'id'),
        sa.Index('ix_chat_message_session_id', 'session_id')
    )


def downgrade() -> None:
    # Drop all new tables
    op.drop_table('chat_message')
    op.drop_table('chat_session')
    op.drop_table('daily_xp')
    op.drop_table('achievement')
    op.drop_table('user_stats')
    op.drop_table('weak_area_profile')
    op.drop_table('daily_plan')
    op.drop_table('study_preference')
    op.drop_table('user_pyq_attempt')
    op.drop_table('pyq')
    op.drop_table('revision_session')
    op.drop_table('revision_card')
