import enum

from sqlalchemy import Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Category(str, enum.Enum):
    expected_good = "expected_good"
    unexpected_good = "unexpected_good"
    expected_bad = "expected_bad"
    unexpected_bad = "unexpected_bad"


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    surgical_operation: Mapped[str] = mapped_column(String, nullable=False)
    classification: Mapped[Category | None] = mapped_column(
        Enum(Category), nullable=True
    )
