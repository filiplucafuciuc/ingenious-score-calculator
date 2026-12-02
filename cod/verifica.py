"""Compară rezultatele cu adnotările, ca scriptul oficial: linie cu linie, pe cuvinte (spațiile nu contează).

Rulare (din rădăcina proiectului):
    .venv/bin/python cod/verifica.py <folder_rezultate> <folder_adnotari>
"""

import sys
from pathlib import Path

PUNCTE = {"poziții": 0.03, "piesă": 0.01, "scor": 0.02, "mapare": 0.02}  # punctele din scriptul oficial


def linii(fisier):
    """Liniile fișierului, fiecare ca listă de cuvinte; nimic dacă fișierul lipsește."""
    return [linie.split() for linie in fisier.read_text().splitlines()] if fisier.exists() else []


folder_rezultate, folder_adnotari = Path(sys.argv[1]), Path(sys.argv[2])
corecte = dict.fromkeys(PUNCTE, 0)

adnotari = sorted(folder_adnotari.glob("*_??.txt"))
for fisier in adnotari:
    a, p = linii(fisier), linii(folder_rezultate / fisier.name)
    if len(p) < 3:  # ca în scriptul oficial: sub 3 linii, imaginea ia 0
        p = [[], [], []]
    ok = {"poziții": [s[:1] for s in p[:2]] == [s[:1] for s in a[:2]],
          "piesă": [s[1:] for s in p[:2]] == [s[1:] for s in a[:2]],
          "scor": p[2] == a[2]}
    for masura in ok:
        corecte[masura] += ok[masura]
    if not all(ok.values()):
        print(f"{fisier.name}: prezis {p[:3]}, adnotat {a[:3]}")

for fisier in sorted(folder_adnotari.glob("*_mapare_table_scor.txt")):
    a, p = linii(fisier), linii(folder_rezultate / fisier.name)
    if len(p) < 20:  # ca în scriptul oficial: sub 20 de linii, tot jocul ia 0
        p = [[]] * 20
    for i in range(20):
        corecte["mapare"] += p[i] == a[i]
        if p[i] != a[i]:
            print(f"{fisier.name}, linia {i + 1}: prezis {p[i]}, adnotat {a[i]}")

n = len(adnotari)  # câte imagini; maparea are tot câte o linie pe imagine
print(", ".join(f"{masura} {corecte[masura]}/{n}" for masura in PUNCTE))
print(f"punctaj {sum(PUNCTE[m] * corecte[m] for m in PUNCTE):.2f}/{sum(PUNCTE.values()) * n:.2f}")
