"""Verify a backup by restoring into a fresh disposable PostgreSQL database.

Run from repository root after dot-sourcing scripts/Env.ps1. Never restores over
the working database. Compares every public table row, not just archive metadata.
"""

from __future__ import annotations

import os
import subprocess
import sys
import uuid
from pathlib import Path

import psycopg
from psycopg import sql


def snapshot(connection: psycopg.Connection) -> dict[str, list[tuple]]:
    tables = connection.execute(
        "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename"
    ).fetchall()
    return {
        name: sorted(
            connection.execute(
                sql.SQL("SELECT * FROM {}").format(sql.Identifier(name))
            ).fetchall(),
            key=repr,
        )
        for (name,) in tables
    }


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/verify_restore.py backups/<file>.dump")
    archive = Path(sys.argv[1]).resolve(strict=True)
    pg_restore = Path(__file__).resolve().parents[1] / ".local/pgsql/bin/pg_restore.exe"
    if not pg_restore.is_file():
        raise SystemExit("Project-owned PostgreSQL pg_restore is missing")
    source_name = os.environ.get("DB_NAME", "smartcart")
    target_name = "smartcart_restore_" + uuid.uuid4().hex
    config = {
        "host": os.environ.get("DB_HOST", "127.0.0.1"),
        "port": int(os.environ.get("DB_PORT", "55432")),
        "user": os.environ.get("DB_USER", "smartcart"),
        "password": os.environ["DB_PASSWORD"],
        "connect_timeout": 5,
    }
    # The target is generated here and never accepts a user-supplied database name.
    with psycopg.connect(**config, dbname="postgres", autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(target_name)))
        try:
            environment = dict(os.environ, PGPASSWORD=config["password"])
            result = subprocess.run(
                [
                    str(pg_restore),
                    "--exit-on-error",
                    "--no-owner",
                    "-h",
                    config["host"],
                    "-p",
                    str(config["port"]),
                    "-U",
                    config["user"],
                    "-d",
                    target_name,
                    str(archive),
                ],
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode:
                raise RuntimeError(
                    "Backup restore failed; working database was not changed"
                )
            with psycopg.connect(**config, dbname=source_name) as source:
                with psycopg.connect(**config, dbname=target_name) as restored:
                    original = snapshot(source)
                    recovered = snapshot(restored)
                    if original != recovered:
                        raise RuntimeError(
                            "Restored database differs from current source"
                        )
            print(
                f"Restore verified: {len(original)} public tables, "
                f"{sum(map(len, original.values()))} rows identical"
            )
        finally:
            admin.execute(
                sql.SQL("DROP DATABASE {}").format(sql.Identifier(target_name))
            )


if __name__ == "__main__":
    main()
