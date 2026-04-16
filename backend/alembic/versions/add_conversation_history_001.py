"""Add conversation history and indexes.

Revision ID: add_conversation_history_001
Revises: 3137ab2392ab
Create Date: 2026-04-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'add_conversation_history_001'
down_revision = '3137ab2392ab'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create conversation_history table
    op.create_table(
        'conversation_history',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('query', sa.Text(), nullable=False),
        sa.Column('response', sa.Text(), nullable=False),
        sa.Column('sources', sa.String(), nullable=True),
        sa.Column('related_topics', sa.String(), nullable=True),
        sa.Column('confidence_score', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes on conversation_history
    op.create_index('ix_conversation_history_id', 'conversation_history', ['id'], unique=False)
    op.create_index('ix_conversation_history_user_id', 'conversation_history', ['user_id'], unique=False)
    op.create_index('ix_conversation_history_created_at', 'conversation_history', ['created_at'], unique=False)
    
    # Add error_message column to resource table
    op.add_column('resource', sa.Column('error_message', sa.Text(), nullable=True))
    
    # Add indexes to resource table for better query performance
    op.create_index('idx_resource_owner_status', 'resource', ['owner_id', 'status'], unique=False)
    op.create_index('idx_resource_created_at_status', 'resource', ['created_at', 'status'], unique=False)
    op.create_index('idx_resource_status', 'resource', ['status'], unique=False)
    op.create_index('idx_resource_created_at', 'resource', ['created_at'], unique=False)
    
    # Ensure resource.status is indexed
    op.create_index('ix_resource_status', 'resource', ['status'], unique=False, if_not_exists=True)


def downgrade() -> None:
    # Drop indexes
    op.drop_index('ix_resource_status', table_name='resource')
    op.drop_index('idx_resource_created_at', table_name='resource')
    op.drop_index('idx_resource_status', table_name='resource')
    op.drop_index('idx_resource_created_at_status', table_name='resource')
    op.drop_index('idx_resource_owner_status', table_name='resource')
    
    # Drop error_message column from resource
    op.drop_column('resource', 'error_message')
    
    # Drop conversation_history table
    op.drop_index('ix_conversation_history_created_at', table_name='conversation_history')
    op.drop_index('ix_conversation_history_user_id', table_name='conversation_history')
    op.drop_index('ix_conversation_history_id', table_name='conversation_history')
    op.drop_table('conversation_history')
