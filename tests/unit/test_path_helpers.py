"""Unit tests for secure path helpers."""

from __future__ import annotations

import pytest

from business_data_formatter.utils.exceptions import StorageError
from business_data_formatter.utils.path_helpers import (
    cleanup_expired_sessions,
    generate_session_id,
    resolve_safe_path,
    sanitize_filename,
    validate_session_id,
)


def test_sanitize_filename_removes_path_traversal() -> None:
    assert sanitize_filename("../../secret.csv") == "secret.csv"


def test_sanitize_filename_replaces_unsafe_chars() -> None:
    assert sanitize_filename("my file?.csv") == "my_file_.csv"


def test_validate_session_id_rejects_invalid_value() -> None:
    with pytest.raises(StorageError):
        validate_session_id("../bad-session")


def test_resolve_safe_path_blocks_escape(tmp_path) -> None:
    base_dir = tmp_path / "session"
    base_dir.mkdir()
    with pytest.raises(StorageError):
        resolve_safe_path(base_dir, "../outside.txt")


def test_generate_session_id_is_uuid() -> None:
    session_id = generate_session_id()
    assert validate_session_id(session_id) == session_id


def test_cleanup_expired_sessions_ignores_non_session_dirs(tmp_path) -> None:
    (tmp_path / "random-folder").mkdir()
    removed = cleanup_expired_sessions(tmp_path, ttl_hours=24)
    assert removed == 0
