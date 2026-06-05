"""Secure path and session directory helpers."""

from __future__ import annotations

import re
import shutil
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from business_data_formatter.utils.exceptions import StorageError

_UNSAFE_FILENAME_PATTERN = re.compile(r"[^A-Za-z0-9._-]+")
_SESSION_ID_PATTERN = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
    re.IGNORECASE,
)


def generate_session_id() -> str:
    """Generate a UUID4 session identifier."""
    return str(uuid.uuid4())


def validate_session_id(session_id: str) -> str:
    """Ensure session id is a valid UUID to prevent path traversal."""
    if not _SESSION_ID_PATTERN.match(session_id):
        raise StorageError("Invalid session identifier.", details={"session_id": session_id})
    return session_id


def sanitize_filename(filename: str, *, fallback: str = "upload") -> str:
    """
    Strip path components and unsafe characters from a user-provided filename.

    Keeps only the basename and replaces unsafe characters with underscores.
    """
    basename = Path(filename).name.strip()
    if not basename or basename in {".", ".."}:
        basename = fallback

    sanitized = _UNSAFE_FILENAME_PATTERN.sub("_", basename)
    sanitized = sanitized.strip("._")
    return sanitized or fallback


def get_session_root(output_dir: Path, session_id: str) -> Path:
    """Return the root directory for a session under the output folder."""
    safe_session_id = validate_session_id(session_id)
    root = output_dir.resolve() / safe_session_id
    root.mkdir(parents=True, exist_ok=True)
    return root


def get_uploads_dir(output_dir: Path, session_id: str) -> Path:
    """Return uploads directory for a session."""
    uploads_dir = get_session_root(output_dir, session_id) / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    return uploads_dir


def resolve_safe_path(base_dir: Path, relative_path: str) -> Path:
    """
    Resolve a path and ensure it stays inside base_dir.

    Prevents path traversal attacks such as ../../etc/passwd.
    """
    base = base_dir.resolve()
    candidate = (base / relative_path).resolve()
    if base not in candidate.parents and candidate != base:
        raise StorageError(
            "Resolved path escapes the allowed directory.",
            details={"base_dir": str(base), "candidate": str(candidate)},
        )
    return candidate


def generate_unique_filename(prefix: str, extension: str) -> str:
    """Generate a collision-resistant filename."""
    normalized_ext = extension if extension.startswith(".") else f".{extension}"
    return f"{prefix}_{uuid.uuid4().hex[:12]}{normalized_ext.lower()}"


def cleanup_expired_sessions(output_dir: Path, ttl_hours: int) -> int:
    """Delete session folders older than the configured TTL."""
    if not output_dir.exists():
        return 0

    cutoff = datetime.now(timezone.utc) - timedelta(hours=ttl_hours)
    removed = 0

    for session_dir in output_dir.iterdir():
        if not session_dir.is_dir():
            continue
        if not _SESSION_ID_PATTERN.match(session_dir.name):
            continue

        modified_at = datetime.fromtimestamp(session_dir.stat().st_mtime, tz=timezone.utc)
        if modified_at < cutoff:
            shutil.rmtree(session_dir, ignore_errors=True)
            removed += 1

    return removed
