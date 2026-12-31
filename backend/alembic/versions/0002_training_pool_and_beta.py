"""training_samples and beta_feedback tables

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-31 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0002"
down_revision: Union[str, Sequence[str], None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "training_samples",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("sample_uuid", sa.String(length=36), nullable=False),
        sa.Column("source_photo_id", sa.Integer(), nullable=True),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("clean_object_key", sa.String(length=512), nullable=False),
        sa.Column("clean_sha256", sa.String(length=64), nullable=False),
        sa.Column("phash", sa.String(length=32), nullable=False),
        sa.Column("photo_type", sa.String(length=64), nullable=False),
        sa.Column("facility_class", sa.String(length=32), nullable=False),
        sa.Column("earthing_system", sa.String(length=32), nullable=False),
        sa.Column("tier", sa.String(length=24), nullable=False),
        sa.Column("ground_truth_json", sa.Text(), nullable=True),
        sa.Column("ai_prediction_json", sa.Text(), nullable=True),
        sa.Column("hitl_diff_json", sa.Text(), nullable=True),
        sa.Column("curator_user_id", sa.Integer(), nullable=True),
        sa.Column("dataset_version", sa.String(length=32), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.ForeignKeyConstraint(["source_photo_id"], ["photos.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_training_samples_sample_uuid", "training_samples", ["sample_uuid"], unique=True)
    op.create_index("ix_training_samples_user_id", "training_samples", ["user_id"], unique=False)
    op.create_index("ix_training_samples_clean_sha256", "training_samples", ["clean_sha256"], unique=False)
    op.create_index("ix_training_samples_phash", "training_samples", ["phash"], unique=False)
    op.create_index("ix_training_samples_status", "training_samples", ["status"], unique=False)

    op.create_table(
        "beta_feedback",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("category", sa.String(length=32), nullable=False),
        sa.Column("page", sa.String(length=128), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("(CURRENT_TIMESTAMP)"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_beta_feedback_user_id", "beta_feedback", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_beta_feedback_user_id", table_name="beta_feedback")
    op.drop_table("beta_feedback")
    op.drop_index("ix_training_samples_status", table_name="training_samples")
    op.drop_index("ix_training_samples_phash", table_name="training_samples")
    op.drop_index("ix_training_samples_clean_sha256", table_name="training_samples")
    op.drop_index("ix_training_samples_user_id", table_name="training_samples")
    op.drop_index("ix_training_samples_sample_uuid", table_name="training_samples")
    op.drop_table("training_samples")
