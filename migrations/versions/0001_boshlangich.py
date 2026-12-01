"""Boshlang'ich jadvallar: mahsulotlar va foydalanuvchilar

Revision ID: 0001
Revises:
Create Date: 2026-11-30
"""
import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "mahsulotlar",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nomi", sa.String(200), nullable=False),
        sa.Column("narx", sa.Integer(), nullable=False),
    )
    op.create_table(
        "foydalanuvchilar",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("login", sa.String(50), nullable=False),
        sa.Column("parol_hash", sa.String(255), nullable=False),
        sa.Column("rol", sa.String(20), nullable=False, server_default="mijoz"),
    )
    op.create_index("ix_foydalanuvchilar_login", "foydalanuvchilar", ["login"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_foydalanuvchilar_login", table_name="foydalanuvchilar")
    op.drop_table("foydalanuvchilar")
    op.drop_table("mahsulotlar")
