import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo


def main() -> int:
    status_path = Path("status.json")
    if not status_path.is_file():
        print("::error::status.json tidak ditemukan di root repository.")
        return 1

    try:
        status = json.loads(status_path.read_text(encoding="utf-8"))
        raw = status["weather_latest_update"]
        updated_at = datetime.strptime(raw, "%d-%m-%Y %H:%M:%S").replace(
            tzinfo=ZoneInfo("Asia/Jakarta")
        )
    except KeyError:
        print("::error::Key weather_latest_update tidak ada di status.json.")
        return 1
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"::error::weather_latest_update tidak valid: {exc}")
        return 1

    now = datetime.now(ZoneInfo("Asia/Jakarta"))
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
