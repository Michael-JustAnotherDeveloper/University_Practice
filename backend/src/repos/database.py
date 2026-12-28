from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, update
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Dict, Any

from models.app import User, Roadmap, Level, UserProgress, Article
from errors.custom_errors import LevelNotFound, AnswersNotFound, LevelOutOfRange


class Repo:
    def __init__(self, session: AsyncSession):
        self.session = session

    @asynccontextmanager
    async def transaction(self):
        try:
            yield
            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise


class LoginRepo(Repo):
    async def get_password_hash(self, login: str) -> str | None:
        stmt = select(User.pass_hash).where(User.login == login)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def get_user_id(self, login: str) -> int | None:
        stmt = select(User.id).where(User.login == login)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def get_user_credentials(self, login: str) -> tuple[int, str] | None:
        """returns: user.id, user.pass_hash"""
        stmt = select(User.id, User.pass_hash).where(User.login == login)
        res = await self.session.execute(stmt)
        row = res.first()
        return (row.id, row.pass_hash) if row else None

    async def add_user(self, login: str, password_hash: str, age: int | None = None) -> int:
        """returns: user.id"""
        user = User(pass_hash=password_hash, login=login, age=age)
        self.session.add(user)
        await self.session.flush()
        return user.id

    async def delete_user(self, user_id: int):
        stmt = delete(User).where(User.id == user_id)
        await self.session.execute(stmt)


class ContentRepo(Repo):
    """Repository levels-content"""
    async def get_roadmaps(self) -> list[Roadmap]:
        stmt = select(Roadmap)
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def get_levels_by_roadmap(self, rid: int) -> list[Level]:
        stmt = select(Level).where(Level.rid == rid)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def get_level(self, lid: int) -> Level | None:
        stmt = select(Level).where(Level.id == lid)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def get_full_map(self) -> Dict[int, Dict[str, Any]]:
        stmt = (
            select(
                Roadmap.id.label("roadmap_id"),
                Roadmap.difficulty,
                Roadmap.name.label("roadmap_name"),
                Level.id.label("level_id"),
                Level.level_num,
                Level.description,
                Level.title,
            )
            .select_from(Level)
            .join(Roadmap, Level.rid == Roadmap.id)
            .order_by(Roadmap.id, Level.level_num)
        )
        res = {}
        rows = await self.session.execute(stmt)
        for row in rows:
            roadmap_id = row.roadmap_id

            if roadmap_id not in res:
                res[roadmap_id] = {
                    "difficulty": row.difficulty,
                    "roadmap_name": row.roadmap_name,
                    "levels": [],
                }

            res[roadmap_id]["levels"].append(
                {
                    "level_id": row.level_id,
                    "level_num": row.level_num,
                    "description": row.description,
                    "title": row.title,
                }
            )

        return res

class UserProgressRepo(Repo):
    async def unlock_first_levels(self, user_id: int):
        stmt = select(Level.id).where(Level.level_num == 1)
        res = await self.session.execute(stmt)
        for level_id in res.scalars():
            user_progress = UserProgress(
                uid=user_id, lid=level_id, beat_status="unlocked"
            )
            self.session.add(user_progress)
        await self.session.flush()

    async def get_expected_answer(self, level_id: int) -> list[str]:
        stmt = select(Level.target).where(Level.id == level_id)
        res = await self.session.execute(stmt)
        exp_answer = res.scalar_one_or_none()
        if not exp_answer:
            raise AnswersNotFound
        return exp_answer

    async def unlock_next_level(self, user_id: int, level_id: int):
        stmt = select(Level.id, Level.level_num, Level.rid).where(Level.id == level_id)
        res = await self.session.execute(stmt)
        row = res.first()
        if not row:
            raise LevelNotFound(f"Level num was not found for level_id: {level_id}")
        current_level_id, current_level_num, current_rid = row

        update_stmt = update(UserProgress).where(UserProgress.lid == current_level_id).values(beat_status="passed")
        await self.session.execute(update_stmt)

        stmt = select(Level.id).where(
            Level.rid == current_rid, Level.level_num == current_level_num + 1
        )
        res = await self.session.execute(stmt)
        next_level_id = res.scalar_one_or_none()
        if not next_level_id:
            raise LevelOutOfRange(
                f"Nothing to unlock; level_id: {level_id}, level_to_unlock: {current_level_num+1}"
            )
        user_progress = UserProgress(
            uid=user_id, lid=next_level_id, beat_status="unlocked"
        )
        self.session.add(user_progress)
        await self.session.flush()


class ArticleRepo(Repo):
    async def get_article(self, article_id: int) -> Article | None:
        stmt = select(Article).where(Article.id == article_id)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def get_latest_articles(self, limit: int = 10) -> list[Article]:
        stmt = select(Article).order_by(Article.created_at).limit(limit)
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def search_by_pattern(self, query: str, limit: int = 10) -> list[Article]:
        pattern = f"%{query}%"
        stmt = select(Article).where(Article.title.like(pattern)).limit(limit)
        res = await self.session.execute(stmt)
        return list(res.scalars().all())


class PublicUsersRepo(Repo):
    async def users_by_exp_points(self, limit: int = 10) -> list[tuple[str, int]]:
        stmt = select(User.login, User.exp_point).order_by(User.exp_point).limit(limit)
        res = await self.session.execute(stmt)
        return list(res.tuples().all())

    async def get_user_profile(self, user_id: int) -> tuple[str, int, datetime] | None:
        stmt = select(User.login, User.exp_point, User.created_at).where(User.id == user_id)
        res = await self.session.execute(stmt)
        return res.one_or_none()
