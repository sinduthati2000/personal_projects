import uuid
from datetime import datetime, timedelta

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import relationship

from database import Base


def generate_library_card() -> str:
    return "LIB-" + uuid.uuid4().hex[:10].upper()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(120), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    library_card = Column(String(20), unique=True, default=generate_library_card)
    created_at = Column(DateTime, default=datetime.utcnow)

    checkouts = relationship("Checkout", back_populates="user")
    ratings = relationship("Rating", back_populates="user")


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    author = Column(String(255), nullable=False)
    genre = Column(String(80), nullable=False, index=True)
    description = Column(Text, nullable=True)
    isbn = Column(String(20), unique=True, nullable=False)
    copies_available = Column(Integer, default=1)
    total_copies = Column(Integer, default=1)
    cover_url = Column(String(512), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    checkouts = relationship("Checkout", back_populates="book")
    ratings = relationship("Rating", back_populates="book")

    @property
    def avg_rating(self):
        if not self.ratings:
            return None
        return round(sum(r.rating for r in self.ratings) / len(self.ratings), 1)


class Checkout(Base):
    __tablename__ = "checkouts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    checkout_date = Column(DateTime, default=datetime.utcnow)
    due_date = Column(DateTime, default=lambda: datetime.utcnow() + timedelta(days=14))
    return_date = Column(DateTime, nullable=True)
    returned = Column(Boolean, default=False)

    user = relationship("User", back_populates="checkouts")
    book = relationship("Book", back_populates="checkouts")


class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    rating = Column(Float, nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="ratings")
    book = relationship("Book", back_populates="ratings")
