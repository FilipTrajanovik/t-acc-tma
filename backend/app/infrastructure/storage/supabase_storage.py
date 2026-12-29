from __future__ import annotations

import httpx

from app.domain.repositories.document_storage_port import DocumentStoragePort


class SupabaseStorage(DocumentStoragePort):
    """Uploads and signs URLs against a Supabase Storage bucket via its REST API."""

    def __init__(self, project_url: str, service_role_key: str, bucket: str) -> None:
        self._base_url = f"{project_url}/storage/v1"
        self._bucket = bucket
        self._headers = {
            "Authorization": f"Bearer {service_role_key}",
            "apikey": service_role_key,
        }

    def upload(self, path: str, content: bytes, content_type: str) -> None:
        response = httpx.post(
            f"{self._base_url}/object/{self._bucket}/{path}",
            content=content,
            headers={**self._headers, "Content-Type": content_type},
            timeout=30,
        )
        response.raise_for_status()

    def create_download_url(self, path: str, expires_in_seconds: int = 3600) -> str:
        response = httpx.post(
            f"{self._base_url}/object/sign/{self._bucket}/{path}",
            json={"expiresIn": expires_in_seconds},
            headers=self._headers,
            timeout=10,
        )
        response.raise_for_status()
        signed_path = response.json()["signedURL"]
        return f"{self._base_url.removesuffix('/storage/v1')}/storage/v1{signed_path}"

    def public_url(self, path: str) -> str:
        """A permanent URL for an object in a bucket marked Public in Supabase.

        Unlike create_download_url, this never expires — right for content
        meant to stay visible indefinitely, like a shop product's image.
        """
        return f"{self._base_url}/object/public/{self._bucket}/{path}"
