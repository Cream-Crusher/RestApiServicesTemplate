from io import BytesIO

from Services.TemplateApiServise.Persistence.Repository.S3.MinioRepository import s3_manager


class S3Repository:

    def __init__(self, bucket_name: str = "general"):
        self.bucket_name = bucket_name

    async def upload_file(self, file_data: bytes, object_name: str, content_type: str = "image/jpeg") -> str:
        file_obj = BytesIO(file_data)
        return await s3_manager.upload(
            body=file_obj, object_name=object_name, bucket_name=self.bucket_name, content_type=content_type
        )

    async def get_file(self, object_name: str) -> BytesIO:
        return await s3_manager.get(object_name=object_name, bucket_name=self.bucket_name)

    def get_file_url(self, object_name: str) -> str:
        return f"{s3_manager.endpoint}/{self.bucket_name}/{object_name}"


s3_repository = S3Repository()
