"""Tabla de joc din fotografie: pozițiile piesei noi și culorile ei."""

import cv2
import numpy as np

from reguli import CULORI, POZITII

RAZA = 35        # px, raza discului; de la centru la latura celulei sunt ~41 px (jumătate din pasul de 82,31 px)
PRAG_NEGRU = 90  # gri < 90 = pixel întunecat; orice prag între 70 și 140 separă clar segmentele (cod/masuratori.py)
# Pixel colorat: S >= 40 (nu reflexie albă) și V >= 130 (nu fundal negru), pe scara OpenCV 0-255. Pe antrenare, toate
# segmentele ies corecte pentru orice S între 0 și 80 și V între 100 și 160 (cod/masuratori.py); 40 și 130 sunt la mijloc.
S_MINIM, V_MINIM = 40, 130

# Nuanța de referință a fiecărei culori, în grade, în ordinea R G O B Y P: mediana nuanțelor pixelilor colorați
# din segmentele adnotate de antrenare (cod/masuratori.py).
NUANTE = np.array([350.0, 108.0, 30.0, 202.0, 62.0, 300.0])

# Masca discului: pixelii (x, y) cu x² + y² <= RAZA², într-un pătrat cu latura 2 * RAZA + 1.
_y, _x = np.mgrid[-RAZA:RAZA + 1, -RAZA:RAZA + 1]
DISC = _x ** 2 + _y ** 2 <= RAZA ** 2


def discul(imagine, pozitie):
    """Pixelii din discul de la centrul celulei unei poziții."""
    q, r = POZITII[pozitie - 1]
    # Centrul celulei (px), din simbolurile imprimate de pe tabla goală (cod/masuratori.py).
    x = round(953.06 + 82.31 * q + 40.93 * r)
    y = round(1741.16 + 0.27 * q + 71.37 * r)
    return imagine[y - RAZA:y + RAZA + 1, x - RAZA:x + RAZA + 1][DISC]


def piesa_noua(imagine, stare):
    """Pozițiile piesei noi, crescător: cele 2 celule libere înainte de mutare cu cei mai mulți pixeli întunecați."""
    gri = cv2.cvtColor(imagine, cv2.COLOR_BGR2GRAY)
    libere = [p for p in range(1, len(POZITII) + 1) if POZITII[p - 1] not in stare]
    intunecat = {p: (discul(gri, p) < PRAG_NEGRU).mean() for p in libere}
    return sorted(sorted(libere, key=intunecat.get)[-2:])


def nuantele(hsv, pozitie, s_minim=S_MINIM, v_minim=V_MINIM):
    """Nuanțele (grade) pixelilor colorați din discul unei poziții, dintr-o imagine HSV."""
    pixeli = discul(hsv, pozitie)
    return pixeli[(pixeli[:, 1] >= s_minim) & (pixeli[:, 2] >= v_minim), 0] * 2.0  # OpenCV ține nuanța ca grade / 2


def votul(nuante):
    """Culoarea câștigătoare: fiecare nuanță votează culoarea cu nuanța de referință cea mai apropiată."""
    d = np.abs(nuante[:, None] - NUANTE) % 360
    d = np.minimum(d, 360 - d)  # distanța pe cerc: 350° și 10° sunt la 20°
    voturi = np.bincount(d.argmin(axis=1), minlength=len(CULORI))
    return CULORI[voturi.argmax()]


def culorile(imagine, pozitii):
    """Culoarea fiecărui segment, prin votul pixelilor colorați din disc."""
    hsv = cv2.cvtColor(imagine, cv2.COLOR_BGR2HSV)
    return [votul(nuantele(hsv, p)) for p in pozitii]
