"""Buyurtmalar va buyurtma qatorlari jadvallari

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-30
"""
import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "buyurtmalar",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("foydalanuvchi_id", sa.Integer(), sa.ForeignKey("foydalanuvchilar.id"), nullable=False),
        sa.Column("holati", sa.String(20), nullable=False, server_default="yangi"),
        sa.Column("yaratilgan", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "buyurtma_qatorlari",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "buyurtma_id",
            sa.Integer(),
            sa.ForeignKey("buyurtmalar.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("mahsulot_id", sa.Integer(), sa.ForeignKey("mahsulotlar.id"), nullable=False),
        sa.Column("miqdor", sa.Integer(), nullable=False),
        sa.Column("narx", sa.Integer(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("buyurtma_qatorlari")
    op.drop_table("buyurtmalar")
