# Raport JSON o zajętości katalogu.

import json
import os
import sys
import tempfile
from pathlib import Path


# zapis atomowy: zapisz obok, wymuś zapis na dysk, podmień nazwę
def write_atomic(target: Path, content: str) -> None:
    with tempfile.NamedTemporaryFile(
        "w", dir=target.parent, delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(content)
        tmp.flush()
        os.fsync(tmp.fileno())
    Path(tmp.name).replace(target)


def main() -> int:
    if len(sys.argv) != 2:
        print("Użycie: python3 analiza_dysku.py KATALOG", file=sys.stderr)
        return 2
    directory = Path(sys.argv[1])

    files = []
    extensions = {}
    skipped = []

    def remember_error(error: OSError) -> None:
        skipped.append(error.filename)

    for path, _subdirs, names in os.walk(directory, onerror=remember_error):
        for name in names:
            file = Path(path) / name
            try:
                size = file.stat().st_size
            except OSError:
                skipped.append(str(file))
                continue
            files.append({"path": str(file), "size": size})
            extension = file.suffix or "(none)"
            extensions[extension] = extensions.get(extension, 0) + 1

    report = {
        "directory": str(directory),
        "total_size": sum(f["size"] for f in files),
        "file_count": len(files),
        "largest": sorted(files, key=lambda f: f["size"], reverse=True)[:10],
        "extensions": extensions,
        "skipped": skipped,
    }
    write_atomic(Path("report.json"), json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Zapisano report.json, pominięto: {len(skipped)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
