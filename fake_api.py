#!/usr/bin/env python3
"""Lokalne API do nauki: lista usług ze stronicowaniem, token i odbiór zdarzeń."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

TOKEN = "token-testowy-123"

USLUGI = [
    {"nazwa": f"usluga-{i:02d}", "stan": "up" if i % 4 else "down", "wersja": "1.0.0"}
    for i in range(1, 13)
]


class Uchwyt(BaseHTTPRequestHandler):
    def _odpowiedz(self, kod: int, dane: dict) -> None:
        tresc = json.dumps(dane).encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(tresc)))
        self.end_headers()
        self.wfile.write(tresc)

    def do_GET(self) -> None:
        adres = urlparse(self.path)
        if adres.path == "/zdrowie":
            self._odpowiedz(200, {"stan": "ok"})
            return
        if adres.path != "/uslugi":
            self._odpowiedz(404, {"blad": "nie znaleziono"})
            return
        if self.headers.get("Authorization") != f"Bearer {TOKEN}":
            self._odpowiedz(401, {"blad": "brak autoryzacji"})
            return
        zapytanie = parse_qs(adres.query)
        strona = int(zapytanie.get("strona", ["1"])[0])
        rozmiar = 5
        poczatek = (strona - 1) * rozmiar
        wycinek = USLUGI[poczatek : poczatek + rozmiar]
        nastepna = strona + 1 if poczatek + rozmiar < len(USLUGI) else None
        self._odpowiedz(200, {"wyniki": wycinek, "nastepna_strona": nastepna})

    def do_POST(self) -> None:
        if self.path != "/zdarzenia":
            self._odpowiedz(404, {"blad": "nie znaleziono"})
            return
        dlugosc = int(self.headers.get("Content-Length", 0))
        try:
            tresc = json.loads(self.rfile.read(dlugosc) or b"{}")
        except json.JSONDecodeError:
            self._odpowiedz(400, {"blad": "treść nie jest poprawnym JSON-em"})
            return
        self._odpowiedz(201, {"przyjeto": True, "odebrano": tresc})

    def log_message(self, format: str, *args: object) -> None:
        return


if __name__ == "__main__":
    serwer = HTTPServer(("127.0.0.1", 8099), Uchwyt)
    print("API nasłuchuje na http://127.0.0.1:8099")
    serwer.serve_forever()
