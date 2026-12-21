# Monitor usług z logowaniem: tekst na stderr, JSON do logi/monitor.log.

import argparse
import json
import logging
import logging.handlers
import os
import sys
import time
from pathlib import Path

import requests
import yaml

log = logging.getLogger("monitor")


# każdy wpis logu to jedna linia JSON
class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "message": record.getMessage(),
        }
        entry.update(getattr(record, "fields", {}))
        return json.dumps(entry, ensure_ascii=False)


def setup_logging(level: str) -> None:
    log.setLevel(logging.DEBUG)

    console = logging.StreamHandler(sys.stderr)
    console.setLevel(level)
    console.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    log.addHandler(console)

    Path("logi").mkdir(exist_ok=True)
    file_handler = logging.handlers.RotatingFileHandler(
        "logi/monitor.log", maxBytes=500_000, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(JsonFormatter())
    log.addHandler(file_handler)


def main() -> int:
    parser = argparse.ArgumentParser(description="Sprawdza stan usług w API.")
    parser.add_argument(
        "--poziom-logow", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"]
    )
    args = parser.parse_args()
    setup_logging(args.poziom_logow)
    start = time.perf_counter()

    token = os.environ.get("RAPORT_TOKEN")
    if not token:
        log.error('brak tokenu. Ustaw: export RAPORT_TOKEN="twój-token"')
        return 2

    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    api_url = config["api_url"]
    headers = {"Authorization": f"Bearer {token}"}

    services = []
    page = 1
    while page is not None:
        log.debug("pobieram stronę %s", page)
        response = requests.get(
            f"{api_url}/uslugi", headers=headers, params={"strona": page}, timeout=5
        )
        response.raise_for_status()
        data = response.json()
        services.extend(data["wyniki"])
        page = data["nastepna_strona"]

    failed = [s["nazwa"] for s in services if s["stan"] != "up"]
    if not failed:
        log.info("wszystkie usługi działają (%s)", len(services))
        return 0

    response = requests.post(
        f"{api_url}/zdarzenia", headers=headers, json={"failed": failed}, timeout=5
    )
    response.raise_for_status()
    duration_ms = round((time.perf_counter() - start) * 1000)
    log.warning(
        "wysłano zdarzenie, niesprawne: %s",
        failed,
        extra={
            "fields": {
                "services_count": len(services),
                "failed_count": len(failed),
                "duration_ms": duration_ms,
            }
        },
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
