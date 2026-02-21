"""
File upload service for messaging attachments.

Handles file validation, storage to local filesystem,
and path resolution for serving files.
"""

import logging
import os
import uuid

from fastapi import UploadFile

from app.config import settings

logger = logging.getLogger(__name__)

# Allowed file extensions
ALLOWED_EXTENSIONS = {
    # Images
    "jpg",
    "jpeg",
    "png",
    "gif",
    "webp",
    "bmp",
    # Documents
    "pdf",
    "doc",
    "docx",
    "xls",
    "xlsx",
    "ppt",
    "pptx",
    "txt",
    "csv",
    "rtf",
    # Archives
    "zip",
    "rar",
}

# Image extensions for message_type detection
IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp", "bmp"}


class FileUploadService:
    def __init__(self) -> None:
        self.upload_dir = os.path.join(settings.UPLOAD_DIR, "messages")
        self.max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024  # Convert to bytes

    def _ensure_upload_dir(self) -> None:
        """Create upload directory if it doesn't exist."""
        os.makedirs(self.upload_dir, exist_ok=True)

    def validate_file(self, filename: str, file_size: int) -> tuple[bool, str]:
        """
        Validate file extension and size.
        Returns (is_valid, error_message).
        """
        if not filename:
            return False, "文件名不能为空"

        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if ext not in ALLOWED_EXTENSIONS:
            return False, f"不支持的文件类型: .{ext}。支持的类型: {', '.join(sorted(ALLOWED_EXTENSIONS))}"

        if file_size > self.max_size:
            return False, f"文件大小超过限制 ({settings.MAX_UPLOAD_SIZE_MB}MB)"

        return True, ""

    async def save_upload(self, file: UploadFile) -> tuple[str, str, int, str]:
        """
        Save an uploaded file to the local filesystem.
        Returns (relative_url, original_filename, file_size, message_type).
        """
        self._ensure_upload_dir()

        original_filename = file.filename or "unnamed"
        ext = original_filename.rsplit(".", 1)[-1].lower() if "." in original_filename else "bin"

        # Read file content
        content = await file.read()
        file_size = len(content)

        # Validate
        is_valid, error = self.validate_file(original_filename, file_size)
        if not is_valid:
            raise ValueError(error)

        # Generate unique filename
        unique_name = f"{uuid.uuid4().hex}.{ext}"
        file_path = os.path.join(self.upload_dir, unique_name)

        # Write to disk
        with open(file_path, "wb") as f:
            f.write(content)

        # Determine message type
        message_type = "image" if ext in IMAGE_EXTENSIONS else "file"

        # Return relative URL path
        relative_url = f"/uploads/messages/{unique_name}"

        logger.info(f"Saved upload: {original_filename} -> {relative_url} ({file_size} bytes)")
        return relative_url, original_filename, file_size, message_type

    def get_file_path(self, relative_url: str) -> str | None:
        """Resolve a relative URL to a filesystem path."""
        # Strip leading /uploads/ prefix
        if relative_url.startswith("/uploads/"):
            relative_path = relative_url[len("/uploads/") :]
        else:
            relative_path = relative_url

        full_path = os.path.join(settings.UPLOAD_DIR, relative_path)
        if os.path.exists(full_path):
            return full_path
        return None


# Singleton
file_upload_service = FileUploadService()
