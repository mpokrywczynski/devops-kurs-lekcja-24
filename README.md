# Lekcja 24 – Python w automatyzacji infrastruktury

| Zadanie | Plik | Co robi |
|---|---|---|
| 1 – analizator zajętości | `zadanie-1/analiza_dysku.py` | raport JSON o katalogu, zapisany atomowo |
| 2 – monitor usług | `zadanie-2/monitor.py` | gdy któraś usługa nie jest `up`, wysyła zdarzenie do API |
| 3 – dziennik pracy | `zadanie-3/monitor.py` | monitor z zad. 2 + logi: tekst na stderr, JSON do `logi/monitor.log` |

`fake_api.py` to lokalne API z lekcji (port 8099, token `token-testowy-123`).

## Uruchomienie

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 fake_api.py &
export RAPORT_TOKEN="token-testowy-123"

cd zadanie-1 && python3 analiza_dysku.py /var/log && cd ..
cd zadanie-2 && python3 monitor.py; echo "kod: $?"; cd ..
cd zadanie-3 && python3 monitor.py --poziom-logow DEBUG; echo "kod: $?"; cd ..
```

Kody wyjścia: `0` wszystko działa, `1` są niesprawne usługi (zdarzenie wysłane), `2` błąd użycia (np. brak `RAPORT_TOKEN`).

## Sprawdzenie kodu

```bash
ruff check .
ruff format --check .
```
