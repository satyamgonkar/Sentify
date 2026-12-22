"""Lightweight SQLite cache for product bundles and Gemini AI summaries."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from src.models import GeminiInsight, ProductBundle

DEFAULT_CACHE_PATH = os.getenv("SENTIFY_CACHE_DB", "data/sentify_cache.db")


class SentifyCache:
    """Stores fetched reviews and AI insights keyed by (platform, product_id)."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path or DEFAULT_CACHE_PATH)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path, timeout=10.0)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS product_cache (
                    cache_key TEXT PRIMARY KEY,
                    platform TEXT NOT NULL,
                    product_id TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS insight_cache (
                    cache_key TEXT PRIMARY KEY,
                    payload_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    @staticmethod
    def _make_key(platform: str, product_id: str) -> str:
        return f"{platform.lower().strip()}::{product_id.upper().strip()}"

    def get_bundle(self, platform: str, product_id: str) -> ProductBundle | None:
        key = self._make_key(platform, product_id)
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload_json FROM product_cache WHERE cache_key = ?",
                (key,),
            ).fetchone()
        if not row:
            return None
        bundle = ProductBundle.from_dict(json.loads(row[0]))
        bundle.data_source = "cache"
        return bundle

    def set_bundle(self, bundle: ProductBundle) -> None:
        key = self._make_key(bundle.platform, bundle.product_id)
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO product_cache (cache_key, platform, product_id, payload_json, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                    payload_json = excluded.payload_json,
                    updated_at = excluded.updated_at
                """,
                (key, bundle.platform, bundle.product_id, json.dumps(bundle.to_dict()), now),
            )
            conn.commit()

    def get_insight(self, platform: str, product_id: str, model_tag: str) -> GeminiInsight | None:
        key = f"{self._make_key(platform, product_id)}::{model_tag}"
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload_json FROM insight_cache WHERE cache_key = ?",
                (key,),
            ).fetchone()
        if not row:
            return None
        return GeminiInsight.from_dict(json.loads(row[0]))

    def set_insight(
        self, platform: str, product_id: str, model_tag: str, insight: GeminiInsight
    ) -> None:
        key = f"{self._make_key(platform, product_id)}::{model_tag}"
        now = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO insight_cache (cache_key, payload_json, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                    payload_json = excluded.payload_json,
                    updated_at = excluded.updated_at
                """,
                (key, json.dumps(insight.to_dict()), now),
            )
            conn.commit()

    def clear(self) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM product_cache")
            conn.execute("DELETE FROM insight_cache")
            conn.commit()
