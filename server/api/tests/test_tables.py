import pytest
from fastapi import HTTPException

from app.db import db, migrate_auth_schema
from app.tables import read_tables, save_tables


def test_private_tables_and_conflict():
    migrate_auth_schema()
    with db() as conn:
        user = conn.execute(
            "INSERT INTO users (email, password_hash, display_name) "
            "VALUES (gen_random_uuid()::text, 'disabled', 'Test') RETURNING id"
        ).fetchone()
    try:
        books = [{"name": "План", "i": 0, "list": [{
            "name": "Январь", "cols": [{"name": "Тема", "w": 160}],
            "rows": [[{"v": "001", "f": {"bold": True}}]], "views": [], "q": ""
        }]}]
        payload = {"revision": 0, "books": books}
        assert save_tables(payload, user)["revision"] == 1
        assert read_tables(user)["books"] == books
        assert read_tables({"id": -1})["books"] == []
        with pytest.raises(HTTPException) as stale:
            save_tables(payload, user)
        assert stale.value.status_code == 409
        assert save_tables(dict(payload, revision=1), user)["revision"] == 2
        with pytest.raises(HTTPException) as invalid:
            save_tables({"revision": 2, "books": []}, user)
        assert invalid.value.status_code == 400
    finally:
        with db() as conn:
            conn.execute("DELETE FROM users WHERE id=%s", (user["id"],))
