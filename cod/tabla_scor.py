"""Tabla de scor din fotografie: scorul cumulat arătat pe fiecare culoare, și pool-ul de fotografii citit o dată."""

import cv2
import numpy as np


def scorurile(imagine):
    """Cele 6 scoruri (R G O B Y P): pe fiecare coloană, rândul celulei celei mai colorate (acolo e cubul)."""
    lab = cv2.cvtColor(imagine, cv2.COLOR_BGR2LAB)
    scoruri = []
    for c in range(6):  # coloanele R G O B Y P
        colorat = []
        for r in range(19):  # rândurile 0-18
            # Centrul celulei (px), din liniile albe ale tablei de scor goale (cod/masuratori.py).
            x, y = round(677.12 + 116.25 * c), round(2512.99 - 104.97 * r)
            a, b = lab[y - 25:y + 25, x - 25:x + 25, 1:].mean(axis=(0, 1))  # media lui (a, b) pe un pătrat 50 x 50
            colorat.append(np.hypot(a - 128, b - 128))  # distanța până la gri, care în OpenCV e (a, b) = (128, 128)
        scoruri.append(int(np.argmax(colorat)))
    return scoruri


def pool(folder):
    """Numele fotografiilor din pool, în ordinea numelor, și scorurile lor, ca matrice cu câte 6 numere pe rând."""
    fisiere = sorted(folder.glob("*.jpg"))
    return [f.name for f in fisiere], np.array([scorurile(cv2.imread(str(f))) for f in fisiere])
