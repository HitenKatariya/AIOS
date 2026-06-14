import base64
import io
from typing import Any, Optional

from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseUpload

from integrations.google_oauth import (
    exchange_code_for_token,
    get_google_service,
    is_authenticated,
    save_token,
)


class GoogleDriveIntegration:
    def __init__(self, user_id: str):
        self.user_id = user_id
        self._service = None

    def handle_callback(self, code: str) -> dict[str, Any]:
        creds = exchange_code_for_token(code, service="drive")
        save_token(self.user_id, "drive", creds)
        return {"status": "connected", "service": "drive"}

    def _get_service(self):
        if self._service:
            return self._service
        self._service = get_google_service(
            "drive", self.user_id,
            api_name="drive", api_version="v3",
        )
        return self._service

    def list_files(
        self,
        page_size: int = 20,
        query: str = "",
        order_by: str = "modifiedTime desc",
    ) -> list[dict[str, Any]]:
        service = self._get_service()
        try:
            q = query or None
            results = (
                service.files()
                .list(
                    pageSize=page_size,
                    q=q,
                    orderBy=order_by,
                    fields="files(id, name, mimeType, size, modifiedTime, createdTime, webViewLink, owners)",
                )
                .execute()
            )
            return [
                {
                    "id": f.get("id"),
                    "name": f.get("name"),
                    "mime_type": f.get("mimeType"),
                    "size": f.get("size"),
                    "modified_time": f.get("modifiedTime"),
                    "created_time": f.get("createdTime"),
                    "web_view_link": f.get("webViewLink"),
                    "owner": f.get("owners", [{}])[0].get("displayName", "") if f.get("owners") else "",
                }
                for f in results.get("files", [])
            ]
        except HttpError as e:
            return [{"error": str(e)}]

    def get_file(self, file_id: str) -> dict[str, Any]:
        service = self._get_service()
        try:
            f = service.files().get(fileId=file_id, fields="id, name, mimeType, size, modifiedTime, createdTime, webViewLink, description").execute()
            return {
                "id": f.get("id"),
                "name": f.get("name"),
                "mime_type": f.get("mimeType"),
                "size": f.get("size"),
                "description": f.get("description", ""),
                "modified_time": f.get("modifiedTime"),
                "created_time": f.get("createdTime"),
                "web_view_link": f.get("webViewLink"),
            }
        except HttpError as e:
            return {"error": str(e)}

    def download_file(self, file_id: str) -> dict[str, Any]:
        service = self._get_service()
        try:
            f = service.files().get(fileId=file_id, fields="id, name, mimeType").execute()
            content = service.files().get_media(fileId=file_id).execute()
            encoded = base64.b64encode(content).decode("utf-8")
            return {
                "id": f.get("id"),
                "name": f.get("name"),
                "mime_type": f.get("mimeType"),
                "content_base64": encoded,
                "size": len(content),
            }
        except HttpError as e:
            return {"error": str(e)}

    def upload_file(
        self,
        name: str,
        content_base64: str,
        mime_type: str = "application/octet-stream",
        folder_id: Optional[str] = None,
    ) -> dict[str, Any]:
        service = self._get_service()
        try:
            file_metadata = {"name": name}
            if folder_id:
                file_metadata["parents"] = [folder_id]

            content = base64.b64decode(content_base64)
            media = MediaIoBaseUpload(io.BytesIO(content), mimetype=mime_type, resumable=True)

            created = service.files().create(body=file_metadata, media_body=media, fields="id, name, mimeType, size, webViewLink").execute()
            return {
                "id": created.get("id"),
                "name": created.get("name"),
                "mime_type": created.get("mimeType"),
                "size": created.get("size"),
                "web_view_link": created.get("webViewLink"),
                "status": "created",
            }
        except HttpError as e:
            return {"error": str(e)}

    def delete_file(self, file_id: str) -> dict[str, Any]:
        service = self._get_service()
        try:
            service.files().delete(fileId=file_id).execute()
            return {"status": "deleted", "file_id": file_id}
        except HttpError as e:
            return {"error": str(e)}

    def search_files(self, query: str, page_size: int = 20) -> list[dict[str, Any]]:
        return self.list_files(page_size=page_size, query=query)

    def is_authenticated(self) -> bool:
        return is_authenticated(self.user_id, "drive")
