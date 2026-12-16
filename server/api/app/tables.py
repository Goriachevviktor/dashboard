import json

from fastapi import APIRouter, Depends, HTTPException
from psycopg.types.json import Jsonb

from .auth import require_auth
from .db import db

router = APIRouter()


def check(ok):
    if not ok:
        raise HTTPException(400, "Некорректная структура таблицы")


def validate(books):
    check(isinstance(books, list) and books)
    if len(json.dumps(books, ensure_ascii=False).encode()) > 4_000_000:
        raise HTTPException(413, "Объём таблиц превышает 4 МБ")
    for book in books:
        check(isinstance(book, dict) and isinstance(book.get("name"), str))
        sheets = book.get("list")
        check(isinstance(sheets, list) and type(book.get("i")) is int and 0 <= book["i"] < len(sheets))
        for sheet in sheets:
            check(isinstance(sheet, dict) and isinstance(sheet.get("name"), str))
            cols = sheet.get("cols")
            check(isinstance(cols, list) and cols and isinstance(sheet.get("rows"), list))
            check(isinstance(sheet.get("views"), list) and isinstance(sheet.get("q"), str))
            for col in cols:
                check(isinstance(col, dict) and isinstance(col.get("name"), str))
                check(isinstance(col.get("w"), (int, float)) and 0 < col["w"] <= 10000)
            for row in sheet["rows"]:
                check(isinstance(row, list) and len(row) == len(cols))
                for cell in row:
                    check(isinstance(cell, dict) and isinstance(cell.get("v"), str)
                          and isinstance(cell.get("f"), dict))


@router.get("/tables")
def read_tables(user=Depends(require_auth)):
    with db() as conn:
        return conn.execute(
            "SELECT revision, books FROM user_workbooks WHERE owner_id=%s",
            (user["id"],),
        ).fetchone() or {"revision": 0, "books": []}


@router.put("/tables")
def save_tables(payload: dict, user=Depends(require_auth)):
    revision = payload.get("revision")
    check(type(revision) is int and 0 <= revision < 2**53)
    books = payload.get("books")
    validate(books)
    with db() as conn:
        if revision == 0:
            row = conn.execute(
                "INSERT INTO user_workbooks (owner_id, books) VALUES (%s,%s) "
                "ON CONFLICT DO NOTHING RETURNING revision", (user["id"], Jsonb(books))
            ).fetchone()
        else:
            row = conn.execute(
                "UPDATE user_workbooks SET books=%s, revision=revision+1 "
                "WHERE owner_id=%s AND revision=%s RETURNING revision",
                (Jsonb(books), user["id"], revision),
            ).fetchone()
        if not row:
            raise HTTPException(409, "Таблицы изменены в другой вкладке. Сохранение отменено.")
        return row
