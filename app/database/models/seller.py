from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Seller(Base):
    __tablename__ = "sellers"

    seller_id: Mapped[str] = mapped_column(Text, primary_key=True)
    seller_zip_code_prefix: Mapped[str] = mapped_column(Text)
    seller_city: Mapped[str] = mapped_column(Text)
    seller_state: Mapped[str] = mapped_column(Text)
