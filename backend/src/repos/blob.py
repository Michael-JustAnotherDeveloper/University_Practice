import aioboto3
from config.config import S3Config

class S3Client:
    def __init__(self, s3_session: aioboto3.Session, s3_cfg: S3Config):
        self.session = s3_session
        self.cfg = s3_cfg

    async def generate_presigned_url(self, key: str) -> str:
        expire_time = 3600
        async with self.session.client("s3", endpoint_url=self.cfg.endpoint_url) as client:
            url = await client.generate_presigned_url(
                ClientMethod="get_object",
                Params={"Bucket": self.cfg.bucket_name, "Key": key},
                ExpiresIn=expire_time
            )
        return url

