# Raport JSON o zajętości katalogu.

import json
import os
import sys
import tempfile
from pathlib import Path


# zapis atomowy: zapisz obok, wymuś zapis na dysk, podmień nazwę
def zapisz_atomowo(docelowy: Path, tresc: str) -> None:
    with tempfile.NamedTemporaryFile(
        "w", dir=docelowy.parent, delete=False, encoding="utf-8"
    ) as tymczasowy:
        tymczasowy.write(tresc)
        tymczasowy.flush()
        os.fsync(tymczasowy.fileno())
    Path(tymczasowy.name).replace(docelowy)


def main() -> int:
    if len(sys.argv) != 2:
        print("Użycie: python3 analiza_dysku.py KATALOG", file=sys.stderr)
        return 2
    katalog = Path(sys.argv[1])

    pliki = []
    rozszerzenia = {}
    pominiete = []

    def zapamietaj_blad(blad: OSError) -> None:
        pominiete.append(blad.filename)

    for sciezka, _podkatalogi, nazwy in os.walk(katalog, onerror=zapamietaj_blad):
        for nazwa in nazwy:
            plik = Path(sciezka) / nazwa
            try:
                rozmiar = plik.stat().st_size
            except OSError:
                pominiete.append(str(plik))
                continue
            pliki.append({"sciezka": str(plik), "rozmiar": rozmiar})
            rozszerzenie = plik.suffix or "(brak)"
            rozszerzenia[rozszerzenie] = rozszerzenia.get(rozszerzenie, 0) + 1

    raport = {
        "katalog": str(katalog),
        "laczny_rozmiar": sum(p["rozmiar"] for p in pliki),
        "liczba_plikow": len(pliki),
        "najwieksze": sorted(pliki, key=lambda p: p["rozmiar"], reverse=True)[:10],
        "rozszerzenia": rozszerzenia,
        "pominiete": pominiete,
    }
    zapisz_atomowo(
        Path("raport.json"), json.dumps(raport, ensure_ascii=False, indent=2)
    )
    print(f"Zapisano raport.json, pominięto: {len(pominiete)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
