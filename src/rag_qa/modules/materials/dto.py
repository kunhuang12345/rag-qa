from dataclasses import dataclass


@dataclass(frozen=True)
class UploadTarget:
    upload_url: str
    object_key: str
