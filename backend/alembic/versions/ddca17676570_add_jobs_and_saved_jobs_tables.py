"""add jobs and saved_jobs tables

Revision ID: ddca17676570
Revises: cceef312336d
Create Date: 2026-12-03 18:45:23.304275

"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'ddca17676570'
down_revision: str | Sequence[str] | None = 'cceef312336d'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'jobs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('external_id', sa.String(length=128), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('company', sa.String(length=160), nullable=False),
        sa.Column('location', sa.String(length=160), nullable=False),
        sa.Column('work_mode', sa.String(length=32), nullable=False),
        sa.Column('employment_type', sa.String(length=40), nullable=False),
        sa.Column('role_category', sa.String(length=80), nullable=False),
        sa.Column('experience_level', sa.String(length=40), nullable=False),
        sa.Column('min_experience_years', sa.Integer(), nullable=False),
        sa.Column('max_experience_years', sa.Integer(), nullable=True),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('required_skills', sa.JSON(), nullable=False),
        sa.Column('preferred_skills', sa.JSON(), nullable=False),
        sa.Column('external_apply_url', sa.String(length=500), nullable=False),
        sa.Column('source_url', sa.String(length=500), nullable=False),
        sa.Column('verification_status', sa.String(length=32), nullable=False),
        sa.Column('verified_at', sa.Date(), nullable=True),
        sa.Column('verification_notes', sa.String(length=300), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table('jobs', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_jobs_company'), ['company'], unique=False)
        batch_op.create_index(
            batch_op.f('ix_jobs_experience_level'), ['experience_level'], unique=False
        )
        batch_op.create_index(batch_op.f('ix_jobs_external_id'), ['external_id'], unique=True)
        batch_op.create_index(batch_op.f('ix_jobs_is_active'), ['is_active'], unique=False)
        batch_op.create_index(batch_op.f('ix_jobs_location'), ['location'], unique=False)
        batch_op.create_index(
            batch_op.f('ix_jobs_role_category'), ['role_category'], unique=False
        )
        batch_op.create_index(batch_op.f('ix_jobs_title'), ['title'], unique=False)
        batch_op.create_index(
            batch_op.f('ix_jobs_verification_status'), ['verification_status'], unique=False
        )
        batch_op.create_index(batch_op.f('ix_jobs_work_mode'), ['work_mode'], unique=False)

    op.create_table(
        'saved_jobs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('owner_id', sa.String(length=128), nullable=False),
        sa.Column('job_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['job_id'], ['jobs.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('owner_id', 'job_id', name='uq_saved_job_owner_job'),
    )
    with op.batch_alter_table('saved_jobs', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_saved_jobs_job_id'), ['job_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_saved_jobs_owner_id'), ['owner_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('saved_jobs', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_saved_jobs_owner_id'))
        batch_op.drop_index(batch_op.f('ix_saved_jobs_job_id'))

    op.drop_table('saved_jobs')
    with op.batch_alter_table('jobs', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_jobs_work_mode'))
        batch_op.drop_index(batch_op.f('ix_jobs_verification_status'))
        batch_op.drop_index(batch_op.f('ix_jobs_title'))
        batch_op.drop_index(batch_op.f('ix_jobs_role_category'))
        batch_op.drop_index(batch_op.f('ix_jobs_location'))
        batch_op.drop_index(batch_op.f('ix_jobs_is_active'))
        batch_op.drop_index(batch_op.f('ix_jobs_external_id'))
        batch_op.drop_index(batch_op.f('ix_jobs_experience_level'))
        batch_op.drop_index(batch_op.f('ix_jobs_company'))

    op.drop_table('jobs')
