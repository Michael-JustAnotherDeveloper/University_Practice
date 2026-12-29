from dataclasses import dataclass
from typing import Any
from ml.classifier import predict

from repos.database import UserProgressRepo, ContentRepo
from errors.custom_errors import LevelNotFound, LevelNotAvailable, NotEnoughExpPoints


@dataclass(frozen=True)
class LevelDTO:
    id: int
    rid: int
    level_num: int
    title: str
    task: str
    description: str
    cost: int
    reward: int


@dataclass(frozen=True)
class BuyLevelDTO:
    lid: int
    beat_status: str
    exp_points: int


@dataclass
class SolutionResponse:
    correct_percentage: float
    is_correct: bool


class UserProgressService:
    def __init__(self, upr: UserProgressRepo, cr: ContentRepo):
        self.upr = upr
        self.cr = cr
    
    async def get_level(self, level_id: int) -> LevelDTO:
        level = await self.cr.get_level(level_id)
        if not level:
            raise LevelNotFound
        return LevelDTO(
            id=level.id,
            rid=level.rid,
            level_num=level.level_num,
            title=level.title,
            task=level.task,
            description=level.description,
            cost=level.cost,
            reward=level.reward,
        )

    async def _raise_if_not_available(self, user_id: int, level) -> None:
        status = await self.upr.get_status(user_id=user_id, level_id=level.id)
        next_num = await self.upr.get_next_available_level_num(
            user_id=user_id, rid=level.rid
        )
        print(status, level.level_num, next_num)
        if status not in ["unlocked", "passed"]:
            raise LevelNotAvailable(
                f"Level {level.id} is not the next unlocked level for user {user_id}"
            )

    async def buy_level(self, user_id: int, level_id: int) -> BuyLevelDTO:
        async with self.upr.transaction():
            level = await self.cr.get_level(level_id)
            if not level:
                raise LevelNotFound
            await self._raise_if_not_available(user_id=user_id, level=level)
            spent = await self.upr.spend_exp_points(user_id=user_id, cost=level.cost)
            if not spent:
                raise NotEnoughExpPoints
            await self.upr.unlock_next_level(user_id=user_id, level_id=level.id)
            exp_points = await self.upr.get_exp_points(user_id=user_id)
            bought_lid = level.id
        return BuyLevelDTO(lid=bought_lid, beat_status="passed", exp_points=exp_points)

    async def check_solution(
        self, user_id: int, level_id: int, user_answer: str
    ) -> SolutionResponse:
        level = await self.cr.get_level(level_id)
        if not level:
            raise LevelNotFound

        await self._raise_if_not_available(user_id=user_id, level=level)

        text = f"{level_id} {user_answer}"
        prediction = predict(text)
        resp = self.analyze_model_predict(prediction, level.id)
        if not resp.is_correct:
            return resp

        async with self.upr.transaction():
            await self.upr.add_exp_points(user_id=user_id, amount=level.reward)
            await self.upr.unlock_next_level(user_id=user_id, level_id=level.id)
        return resp

    async def unlock_first_levels(self, user_id: int):
        async with self.upr.transaction():
            await self.upr.unlock_first_levels(user_id)

    @staticmethod
    def analyze_model_predict(prediction: dict[str, Any], expected_label: int) -> SolutionResponse:
        label = prediction.get("label")
        confidence = prediction.get("confidence")
        if label is None or confidence is None:
            raise ValueError("Invalid prediction document")
        if not isinstance(label, int) or not isinstance(confidence, float):
            raise ValueError(f"Invalid prediction types in document: label - {type(label)}, confidence - {type(confidence)}")
        if label == expected_label and confidence > 0.09:
            return SolutionResponse(is_correct=True, correct_percentage=int(confidence*100))
        return SolutionResponse(is_correct=False, correct_percentage=int(confidence*100))
    
