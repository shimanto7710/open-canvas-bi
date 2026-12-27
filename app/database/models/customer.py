from sqlalchemy import Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id: Mapped[str] = mapped_column(Text, primary_key=True)
    customer_unique_id: Mapped[str] = mapped_column(Text)
    customer_zip_code_prefix: Mapped[str] = mapped_column(Text)
    customer_city: Mapped[str] = mapped_column(Text)
    customer_state: Mapped[str] = mapped_column(Text)
