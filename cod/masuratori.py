"""Măsurătorile din care vin constantele scrise în cod. Nu e folosit la rulare: se rulează o dată, din rădăcina proiectului,
    .venv/bin/python cod/masuratori.py
cu folderele imagini_auxiliare/ (tablele goale, din materialele temei) și antrenare/table-joc/ (adnotările).
Nuanțele și fracțiile întunecate folosesc centrele din tabla_joc.py, deci se măsoară după ce centrele sunt puse în cod.
"""

from pathlib import Path

import cv2
import numpy as np

import tabla_joc
from reguli import CULORI, POZITII

RADACINA = Path(__file__).resolve().parent.parent
AUXILIARE = RADACINA / "imagini_auxiliare"
ANTRENARE = RADACINA / "antrenare" / "table-joc"


def centrele_tablei_de_joc():
    """Formula centrelor celulelor, din 3 simboluri imprimate de pe tabla goală (singurele hexagoane negre de acolo)."""
    gri = cv2.cvtColor(cv2.imread(str(AUXILIARE / "tabla_joc_1.jpg")), cv2.COLOR_BGR2GRAY)
    n, _, cutii, centre = cv2.connectedComponentsWithStats((gri < tabla_joc.PRAG_NEGRU).astype(np.uint8))
    # Păstrez petele negre cât o celulă: pe imagine, o celulă are ~82 px lățime, iar un hexagon e de 2/√3 ≈ 1,15 ori
    # mai înalt decât lat, deci ~95 px înălțime. Așa rămân 5 simboluri (R, G, B, Y, O); cel mov e tăiat în două de
    # îmbinarea tablei, dar nu e nevoie de el.
    simboluri = sorted((centre[k] for k in range(1, n) if 70 < cutii[k, 2] < 95 and 80 < cutii[k, 3] < 100),
                       key=lambda c: c[1])  # de sus în jos
    R, G = sorted(simboluri[:2], key=lambda c: c[0])  # sus: R (0, -5) în stânga, G (5, -5) în dreapta
    O = max(simboluri[-2:], key=lambda c: c[0])       # jos: O (0, 5) e cel din dreapta
    centru = (R + O) / 2   # celula (0, 0) e la mijloc între R (0, -5) și O (0, 5)
    pas_q = (G - R) / 5    # de la R la G sunt 5 pași pe q
    pas_r = (O - R) / 10   # de la R la O sunt 10 pași pe r
    print(f"tabla de joc: x = {centru[0]:.2f} + {pas_q[0]:.2f}·q + {pas_r[0]:.2f}·r, "
          f"y = {centru[1]:.2f} + {pas_q[1]:.2f}·q + {pas_r[1]:.2f}·r")


def linii(profil, start):
    """Mijlocul fiecărei porțiuni de coloane (sau rânduri) consecutive în care peste jumătate din pixeli sunt albi
    (de-a lungul unei linii albe, aproape toți pixelii sunt albi; în rest, aproape niciunul)."""
    portiuni = []
    for i in np.flatnonzero(profil > 0.5):            # coloanele albe, în ordine
        if portiuni and i == portiuni[-1][-1] + 1:    # lipită de cea dinainte: aceeași linie
            portiuni[-1].append(i)
        else:                                         # după un salt: o linie nouă
            portiuni.append([i])
    return [start + np.mean(p) for p in portiuni]


def grila_tablei_de_scor():
    """Formula centrelor celulelor tablei de scor, din liniile albe ale grilei, pe tabla de scor goală."""
    hsv = cv2.cvtColor(cv2.imread(str(AUXILIARE / "tabla_scor_2.jpg")), cv2.COLOR_BGR2HSV)
    alb = (hsv[..., 1] < 70) & (hsv[..., 2] > 150)  # alb: puțin colorat și luminos, ales pe imagine
    # Zonele în care caut liniile, citite pe imagine: în interiorul grilei, fără marginea plăcii și fără liniile
    # colorate de sus și de jos. Verificarea: ies exact 7 linii verticale și 18 orizontale (afișate mai jos).
    verticale = linii(alb[700:2500, 590:1360].mean(axis=0), 590)  # fracția de pixeli albi pe fiecare coloană
    orizontale = linii(alb[600:2520, 640:1300].mean(axis=1), 600)  # și pe fiecare rând
    # 7 linii verticale mărginesc cele 6 coloane. Cele 18 linii orizontale albe despart rândurile 0-18
    # (linia de sub rândul 0 și cea de deasupra rândului 18 sunt colorate, nu albe).
    pas_x = (verticale[-1] - verticale[0]) / 6
    pas_y = (orizontale[-1] - orizontale[0]) / 17
    x0 = verticale[0] + pas_x / 2    # mijlocul primei coloane (R)
    y0 = orizontale[-1] + pas_y / 2  # mijlocul rândului 0, sub ultima linie albă
    print(f"tabla de scor: {len(verticale)} linii verticale, {len(orizontale)} orizontale; "
          f"x = {x0:.2f} + {pas_x:.2f}·c, y = {y0:.2f} - {pas_y:.2f}·r")


def nuantele_de_referinta():
    """Nuanța de referință a fiecărei culori: mediana nuanțelor pixelilor colorați din segmentele adnotate."""
    nuante = {c: [] for c in CULORI}
    for fisier in sorted(ANTRENARE.glob("*_??.txt")):
        hsv = cv2.cvtColor(cv2.imread(str(fisier.with_suffix(".jpg"))), cv2.COLOR_BGR2HSV)
        for linie in fisier.read_text().splitlines()[:2]:  # cele 2 segmente puse: `poziție culoare`
            pozitie, culoare = linie.split()
            nuante[culoare] += list(tabla_joc.nuantele(hsv, int(pozitie)))
    print("nuanțele de referință:", {c: float(np.median(nuante[c])) for c in CULORI})


def pragul_de_negru():
    """Pentru mai multe praguri de gri: cel mai puțin întunecat segment și cea mai întunecată celulă goală."""
    ocupate, goale = [], []  # pixelii gri din discul fiecărei poziții, pe toate fotografiile de antrenare
    for fisier in sorted(ANTRENARE.glob("*_??.txt")):
        if fisier.stem.endswith("_01"):
            puse = set()  # un joc nou începe cu tabla goală
        puse |= {int(linie.split()[0]) for linie in fisier.read_text().splitlines()[:2]}
        gri = cv2.cvtColor(cv2.imread(str(fisier.with_suffix(".jpg"))), cv2.COLOR_BGR2GRAY)
        for p in range(1, len(POZITII) + 1):
            (ocupate if p in puse else goale).append(tabla_joc.discul(gri, p))
    for prag in (50, 70, 90, 110, 140):
        print(f"gri < {prag}: segmente >= {min((d < prag).mean() for d in ocupate):.1%}, "
              f"celule goale <= {max((d < prag).mean() for d in goale):.2%}")


def pragurile_de_culoare():
    """Câte dintre cele 200 de segmente adnotate ies cu culoarea corectă, pentru mai multe praguri S și V."""
    praguri_s, praguri_v = (0, 20, 40, 60, 80, 100), (70, 100, 130, 160, 190)
    corecte = {(s, v): 0 for s in praguri_s for v in praguri_v}
    for fisier in sorted(ANTRENARE.glob("*_??.txt")):
        hsv = cv2.cvtColor(cv2.imread(str(fisier.with_suffix(".jpg"))), cv2.COLOR_BGR2HSV)
        for linie in fisier.read_text().splitlines()[:2]:
            pozitie, culoare = linie.split()
            for s, v in corecte:
                corecte[s, v] += tabla_joc.votul(tabla_joc.nuantele(hsv, int(pozitie), s, v)) == culoare
    for s in praguri_s:
        print(f"S >= {s:3}: " + ", ".join(f"V >= {v}: {corecte[s, v]}" for v in praguri_v))


centrele_tablei_de_joc()
grila_tablei_de_scor()
nuantele_de_referinta()
pragul_de_negru()
pragurile_de_culoare()
