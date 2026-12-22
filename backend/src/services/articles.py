from dataclasses import dataclass

from repos.blob import S3Client
from repos.database import ArticleRepo


@dataclass(frozen=True)
class ArticleDTO:
    pass


class ArticleService:
    def __init__(self, ar: ArticleRepo, s3c: S3Client):
        self.ar = ar
        self.s3c = s3c

    async def get_latest_articles(self):
        return [await self.ar.get_latest_articles()]


