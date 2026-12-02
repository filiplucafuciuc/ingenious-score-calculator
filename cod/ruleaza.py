"""Scriptul principal: din fotografiile fiecărui joc scrie fișierele cerute.

- `g_ii.txt` pentru fiecare mutare: 2 linii `poziție culoare` și scorul mutării;
- `g_mapare_table_scor.txt` pentru fiecare joc: 20 de linii `g_ii.jpg<TAB>NNNN.jpg`, tabla de scor a fiecărei mutări.

Rulare (din rădăcina proiectului):
    .venv/bin/python cod/ruleaza.py <folder_date> <folder_rezultate>
unde <folder_date> are subfolderele table-joc/ (fotografiile g_ii.jpg) și table-scor/ (pool-ul).
"""

import sys
from pathlib import Path

import cv2
import numpy as np

import reguli
import tabla_joc
import tabla_scor

folder_joc = Path(sys.argv[1]) / "table-joc"
folder_rezultate = Path(sys.argv[2])
folder_rezultate.mkdir(parents=True, exist_ok=True)
nume_pool, scoruri_pool = tabla_scor.pool(Path(sys.argv[1]) / "table-scor")  # citit o singură dată

jocuri = sorted({int(f.name.split("_")[0]) for f in folder_joc.glob("*_01.jpg")})
for joc in jocuri:
    stare = dict(reguli.SIMBOLURI)  # celulă -> culoare; înainte de prima mutare sunt doar simbolurile imprimate
    cumulat = {1: np.zeros(6, int), 2: np.zeros(6, int)}  # scorul cumulat al fiecărui jucător, R G O B Y P
    mapare = []
    for mutare in range(1, 21):
        nume = f"{joc}_{mutare:02d}"
        try:
            imagine = cv2.imread(str(folder_joc / f"{nume}.jpg"))
            pozitii = tabla_joc.piesa_noua(imagine, stare)
            culori = tabla_joc.culorile(imagine, pozitii)
            puncte = reguli.scorul_mutarii(stare, pozitii, culori)
            stare.update({reguli.POZITII[p - 1]: c for p, c in zip(pozitii, culori)})
        except Exception as eroare:  # imagine lipsă sau stricată: scriu totuși un fișier complet, de 3 linii
            print(f"EROARE {nume}.jpg: {eroare}")
            pozitii, culori, puncte = [1, 2], ["R", "R"], dict.fromkeys(reguli.CULORI, 0)
        linii = [f"{p} {c}" for p, c in zip(pozitii, culori)] + [reguli.scorul_ca_text(puncte)]
        (folder_rezultate / f"{nume}.txt").write_text("\n".join(linii) + "\n")

        # Tabla de scor: scorul cumulat al jucătorului care a mutat (impar = jucătorul 1, par = jucătorul 2),
        # căutat în pool: fotografia cu suma diferențelor cea mai mică (la egalitate, prima în ordinea numelor).
        jucator = 1 if mutare % 2 == 1 else 2
        cumulat[jucator] += [puncte[c] for c in reguli.CULORI]
        k = np.abs(scoruri_pool - cumulat[jucator]).sum(axis=1).argmin()
        mapare.append(f"{nume}.jpg\t{nume_pool[k]}")
    (folder_rezultate / f"{joc}_mapare_table_scor.txt").write_text("\n".join(mapare) + "\n")
    print(f"Jocul {joc}: gata")
