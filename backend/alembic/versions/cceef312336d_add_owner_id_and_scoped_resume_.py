"""add owner_id and scoped resume uniqueness

Revision ID: cceef312336d
Revises: fe0657e27c10
Create Date: 2026-12-03 16:45:15.907055

"""
from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'cceef312336d'
down_revision: str | Sequence[str] | None = 'fe0657e27c10'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('candidate_profiles', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                'owner_id',
                sa.String(length=128),
                nullable=False,
                server_default=sa.text("'local-dev-user'"),
            )
        )
        batch_op.alter_column('owner_id', server_default=None)
        batch_op.create_index(
            batch_op.f('ix_candidate_profiles_owner_id'), ['owner_id'], unique=False
        )
        batch_op.create_unique_constraint('uq_candidate_profile_owner', ['owner_id'])

    with op.batch_alter_table('resume_documents', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                'owner_id',
                sa.String(length=128),
                nullable=False,
                server_default=sa.text("'local-dev-user'"),
            )
        )
        batch_op.alter_column('owner_id', server_default=None)
        batch_op.drop_index(batch_op.f('ix_resume_documents_sha256_hash'))
        batch_op.create_index(
            batch_op.f('ix_resume_documents_sha256_hash'), ['sha256_hash'], unique=False
        )
        batch_op.create_index(
            batch_op.f('ix_resume_documents_owner_id'), ['owner_id'], unique=False
        )
        batch_op.create_unique_constraint('uq_resume_owner_sha256', ['owner_id', 'sha256_hash'])


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('resume_documents', schema=None) as batch_op:
        batch_op.drop_constraint('uq_resume_owner_sha256', type_='unique')
        batch_op.drop_index(batch_op.f('ix_resume_documents_owner_id'))
        batch_op.drop_index(batch_op.f('ix_resume_documents_sha256_hash'))
        batch_op.create_index(
            batch_op.f('ix_resume_documents_sha256_hash'), ['sha256_hash'], unique=1
        )
        batch_op.drop_column('owner_id')

    with op.batch_alter_table('candidate_profiles', schema=None) as batch_op:
        batch_op.drop_constraint('uq_candidate_profile_owner', type_='unique')
        batch_op.drop_index(batch_op.f('ix_candidate_profiles_owner_id'))
        batch_op.drop_column('owner_id')
