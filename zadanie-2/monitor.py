# Monitor usług: jeśli któraś usługa nie działa, wysyła zdarzenie do API.

import os
import sys
from pathlib import Path

import requests
import yaml


def main() -> int:
    token = os.environ.get("RAPORT_TOKEN")
    if not token:
        print(
            'Błąd: brak tokenu. Ustaw: export RAPORT_TOKEN="twój-token"',
            file=sys.stderr,
        )
        return 2

    config = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    api_url = config["api_url"]
    headers = {"Authorization": f"Bearer {token}"}

    services = []
    page = 1
    while page is not None:
        response = requests.get(
            f"{api_url}/uslugi", headers=headers, params={"strona": page}, timeout=5
        )
        response.raise_for_status()
        data = response.json()
        services.extend(data["wyniki"])
        page = data["nastepna_strona"]

    failed = [s["nazwa"] for s in services if s["stan"] != "up"]
    if not failed:
        print(f"Wszystkie usługi działają ({len(services)})")
        return 0

    response = requests.post(
        f"{api_url}/zdarzenia", headers=headers, json={"failed": failed}, timeout=5
    )
    response.raise_for_status()
    print(f"Niesprawne: {failed}")
    print(f"Odpowiedź API: {response.json()}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
