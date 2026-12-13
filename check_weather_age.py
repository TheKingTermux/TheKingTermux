#!/usr/bin/env python3
"""Check whether status.json's weather_latest_update is older than five hours."""

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path


def main() -> int:
    # Resolve status.json relative to this script, not the runner's current directory.
    repo_root = Path(__file__).resolve().parent
    status_path = repo_root / "status.json"

    print(f"Working directory: {Path.cwd()}")
    print(f"Script location:   {Path(__file__).resolve()}")
    print(f"Reading status:    {status_path}")

    if not status_path.is_file():
        print(f"::error::status.json tidak ditemukan: {status_path}")
        return 1

    try:
        status = json.loads(status_path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"::error::Gagal membaca status.json: {exc}")
        return 1

    if not isinstance(status, dict):
        print(f"::error::Isi status.json bukan object JSON; tipe terbaca: {type(status).__name__}")
        return 1

    if "weather_latest_update" not in status:
        print(f"::error::Key weather_latest_update tidak ada di {status_path}")
        print(f"Keys yang terbaca: {list(status.keys())}")
        return 1

    raw = status["weather_latest_update"]
    if not isinstance(raw, str):
        print(f"::error::weather_latest_update harus berupa string, tetapi terbaca {type(raw).__name__}")
        return 1

    try:
        # WIB is UTC+7 year-round; fixed offset avoids Windows' optional tzdata dependency.
        wib = timezone(timedelta(hours=7), name="WIB")
        updated_at = datetime.strptime(raw, "%d-%m-%Y %H:%M:%S").replace(tzinfo=wib)
    except ValueError as exc:
        print(f"::error::Format weather_latest_update tidak valid ({raw!r}): {exc}")
        return 1

    now = datetime.now(wib)
    age = now - updated_at
    stale = age > timedelta(hours=5)

    print(f"weather_latest_update : {raw} WIB")
    print(f"Waktu saat ini        : {now:%d-%m-%Y %H:%M:%S} WIB")
    print(f"Umur update           : {age}")
    print(f"Melewati 5 jam        : {stale}")

    output_path = os.environ.get("GITHUB_OUTPUT")
    if not output_path:
        print("::error::GITHUB_OUTPUT tidak tersedia.")
        return 1

    with open(output_path, "a", encoding="utf-8") as output:
        output.write(f"stale={str(stale).lower()}\n")
        output.write(f"updated_at={raw}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
