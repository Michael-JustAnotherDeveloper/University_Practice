"""
app.db structure definition
"""

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import ForeignKey, String, Text, Integer, DateTime, func
from datetime import datetime

short_string = 50
medium_string = 250


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    pass_hash: Mapped[str] = mapped_column(Text, nullable=False)
    login: Mapped[str] = mapped_column(String(50), nullable=False)
    exp_point: Mapped[int] = mapped_column(Integer, default=0)
    age: Mapped[int] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Roadmap(Base):
    __tablename__ = "roadmaps"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(short_string), nullable=False, unique=True)
    difficulty: Mapped[str] = mapped_column(
        String(short_string), nullable=False
    )  # beginners | easy | medium | hard


class Level(Base):
    __tablename__ = "levels"
    id: Mapped[int] = mapped_column(primary_key=True)
    rid: Mapped[int] = mapped_column(ForeignKey("roadmaps.id", ondelete="CASCADE"))
    level_num: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(short_string), nullable=False)
    task: Mapped[str] = mapped_column(Text, nullable=False)
    on_fail_message: Mapped[str] = mapped_column(String(short_string), default="Да просто спроси у своего чатжпт")
    on_success_message: Mapped[str] = mapped_column(String(short_string), default="Красава")
    description: Mapped[str] = mapped_column(Text)


class UserProgress(Base):
    __tablename__ = "user_progress"
    id: Mapped[int] = mapped_column(primary_key=True)
    uid: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    lid: Mapped[int] = mapped_column(ForeignKey("levels.id", ondelete="CASCADE"))
    beat_status: Mapped[str] = mapped_column(
        String(short_string), default="unlocked"
    )  # attempted | passed | unlocked


class Article(Base):
    __tablename__ = "articles"
    id: Mapped[int] = mapped_column(primary_key=True)
    html_path: Mapped[str] = mapped_column(String(medium_string), unique=True, nullable=False)
    content_type: Mapped[str] = mapped_column(String(short_string), default="text/html")
    time_of_reading_minutes: Mapped[int] = mapped_column(Integer, default=3)
    title: Mapped[int] = mapped_column(String(short_string), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
