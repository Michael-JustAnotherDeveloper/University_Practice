from dataclasses import dataclass

from repos.blob import S3Client
from repos.database import ArticleRepo
from errors.custom_errors import ArticleNotFound
from crypto.key_generator import generate_determined_key


@dataclass(frozen=True)
class ArticleCardDTO:
    id: int
    time_of_reading_minutes: int
    title: str


@dataclass(frozen=True)
class ArticleDTO(ArticleCardDTO):
    presigned_url: str


class ArticleService:
    def __init__(self, ar: ArticleRepo, s3c: S3Client):
        self.ar = ar
        self.s3c = s3c

    async def get_latest_article_cards(self) -> list[ArticleCardDTO]:
        return [
            self.__to_card_dto(article)
            for article in await self.ar.get_latest_articles()
        ]

    async def search_by_pattern(self, query: str) -> list[ArticleCardDTO]:
        return [
            self.__to_card_dto(article)
            for article in await self.ar.search_by_pattern(query)
        ]

    async def get_article(self, article_id: int) -> ArticleDTO:
        article = await self.ar.get_article(article_id)
        if not article:
            raise ArticleNotFound
        s3_key = generate_determined_key(article.title)
        presigned_url = await self.s3c.generate_presigned_url(s3_key)
        return ArticleDTO(
            id=article.id,
            time_of_reading_minutes=article.time_of_reading_minutes,
            title=article.title,
            presigned_url=presigned_url,
        )

    @staticmethod
    def __to_card_dto(article) -> ArticleCardDTO:
        return ArticleCardDTO(
            id=article.id,
            time_of_reading_minutes=article.time_of_reading_minutes,
            title=article.title,
        )
