"""add legal_cases table with pgvector

Revision ID: 6e0b4cc7e272
Revises: a7b8c9d0e1f2
Create Date: 2026-02-05 14:56:54.446574

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision: str = '6e0b4cc7e272'
down_revision: Union[str, Sequence[str], None] = 'a7b8c9d0e1f2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Check if pgvector extension exists (must be created by superuser)
    conn = op.get_bind()
    result = conn.execute(sa.text("SELECT 1 FROM pg_extension WHERE extname = 'vector'"))
    has_pgvector = result.fetchone() is not None
    
    if not has_pgvector:
        print("WARNING: pgvector extension not found. Vector similarity search will not work.")
        print("Please run as superuser: CREATE EXTENSION vector;")
    
    # Create legal_cases table
    columns = [
        sa.Column('id', sa.String(), nullable=False),
        sa.Column('case_number', sa.String(100), nullable=False),
        sa.Column('title', sa.String(500), nullable=False),
        sa.Column('court_name', sa.String(200), nullable=True),
        sa.Column('case_type', sa.String(50), nullable=True),
        sa.Column('procedure_stage', sa.String(50), nullable=True),
        sa.Column('judgment_date', sa.Date(), nullable=True),
        sa.Column('case_category_ids', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('case_category_texts', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('facts_summary', sa.Text(), nullable=True),
        sa.Column('facts_detail', sa.Text(), nullable=True),
        sa.Column('court_opinion', sa.Text(), nullable=True),
        sa.Column('judgment_result', sa.Text(), nullable=True),
        sa.Column('keywords', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('legal_provisions', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('parties', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('search_vector', postgresql.TSVECTOR(), nullable=True),
        sa.Column('raw_json', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint('id')
    ]
    
    op.create_table('legal_cases', *columns)
    
    # Add embedding column based on pgvector availability
    if has_pgvector:
        op.execute('ALTER TABLE legal_cases ADD COLUMN embedding vector(1536)')
    else:
        op.add_column('legal_cases', sa.Column('embedding', sa.Text(), nullable=True))
    
    # Create indexes
    op.create_index('ix_legal_cases_id', 'legal_cases', ['id'], unique=False)
    op.create_index('ix_legal_cases_case_number', 'legal_cases', ['case_number'], unique=True)
    op.create_index('ix_legal_cases_case_type', 'legal_cases', ['case_type'], unique=False)
    op.create_index('ix_legal_cases_search_vector', 'legal_cases', ['search_vector'], unique=False, postgresql_using='gin')
    op.create_index('ix_legal_cases_category_ids', 'legal_cases', ['case_category_ids'], unique=False, postgresql_using='gin')
    op.create_index('ix_legal_cases_keywords', 'legal_cases', ['keywords'], unique=False, postgresql_using='gin')
    
    # Create IVFFlat index for vector similarity search (after we have data)
    # This index requires data to be present, so we'll create it in application code or a separate migration
    # op.execute('CREATE INDEX IF NOT EXISTS ix_legal_cases_embedding ON legal_cases USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100)')


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index('ix_legal_cases_keywords', table_name='legal_cases')
    op.drop_index('ix_legal_cases_category_ids', table_name='legal_cases')
    op.drop_index('ix_legal_cases_search_vector', table_name='legal_cases')
    op.drop_index('ix_legal_cases_case_type', table_name='legal_cases')
    op.drop_index('ix_legal_cases_case_number', table_name='legal_cases')
    op.drop_index('ix_legal_cases_id', table_name='legal_cases')
    op.drop_table('legal_cases')
