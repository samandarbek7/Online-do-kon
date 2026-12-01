"""Mahsulotlarga ombor qoldig'i ustunini qo'shish

Mavjud qatorlar uchun qoldiq 0 bo'ladi (server_default), ma'lumot yo'qolmaydi.

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-30
"""
import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("mahsulotlar") as batch:
        batch.add_column(sa.Column("qoldiq", sa.Integer(), nullable=False, server_default="0"))


def downgrade() -> None:
    with op.batch_alter_table("mahsulotlar") as batch:
        batch.drop_column("qoldiq")
