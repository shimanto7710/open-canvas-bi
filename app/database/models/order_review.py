from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class OrderReview(Base):
    __tablename__ = "order_reviews"

    review_id: Mapped[str] = mapped_column(Text, primary_key=True)
    order_id: Mapped[str] = mapped_column(
        Text, ForeignKey("orders.order_id"), primary_key=True
    )
    review_score: Mapped[int] = mapped_column(Integer)
    review_comment_title: Mapped[str | None] = mapped_column(Text)
    review_comment_message: Mapped[str | None] = mapped_column(Text)
    review_creation_date: Mapped[datetime] = mapped_column(DateTime)
    review_answer_timestamp: Mapped[datetime] = mapped_column(DateTime)
