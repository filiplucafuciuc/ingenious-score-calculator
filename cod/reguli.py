"""Regulile jocului Ingenious: celulele tablei, pozițiile 1-85 și scorul unei mutări. Nu știe nimic despre imagini."""

# Coordonate axiale (q, r) pe un hexagon cu raza 5: r = rândul (-5 sus ... +5 jos), q crește spre dreapta.
# O celulă e pe tablă dacă |q| <= 5, |r| <= 5 și |q + r| <= 5: 91 de celule, în ordinea citirii.
CELULE = [(q, r) for r in range(-5, 6) for q in range(-5, 6) if abs(q + r) <= 5]

# Simbolurile imprimate în cele 6 colțuri, cu culoarea fiecăruia (se văd pe tabla goală).
SIMBOLURI = {(0, -5): "R", (5, -5): "G", (-5, 0): "P", (5, 0): "B", (-5, 5): "Y", (0, 5): "O"}

# Pozițiile 1-85 sunt celelalte celule, tot în ordinea citirii: POZITII[k - 1] e celula poziției k.
POZITII = [c for c in CELULE if c not in SIMBOLURI]

# Cele 6 direcții: dreapta, stânga, sus-dreapta, sus-stânga, jos-dreapta, jos-stânga.
DIRECTII = [(1, 0), (-1, 0), (1, -1), (0, -1), (0, 1), (-1, 1)]

CULORI = "RGOBYP"  # ordinea din scor (și din tabla de scor)


def scorul_mutarii(stare, pozitii, culori):
    """Punctele mutării, pe culori: pentru fiecare segment nou, celulele consecutive de aceeași culoare pe cele 6 direcții.

    `stare` (celulă -> culoare) e starea DINAINTE de mutare: celălalt segment al piesei e încă gol acolo,
    deci oprește linia; așa sunt calculate scorurile din adnotări (scor 100/100 pe antrenare, cod/verifica.py).
    """
    puncte = dict.fromkeys(CULORI, 0)
    for pozitie, culoare in zip(pozitii, culori):
        q0, r0 = POZITII[pozitie - 1]
        for dq, dr in DIRECTII:
            q, r = q0 + dq, r0 + dr
            while stare.get((q, r)) == culoare:  # o celulă goală sau din afara tablei nu e în `stare`
                puncte[culoare] += 1
                q, r = q + dq, r + dr
    return puncte


def scorul_ca_text(puncte):
    """Scorul ca în adnotări: tokeni `kC` în ordinea R G O B Y P (de ex. `3R 1Y`); scorul 0 se scrie `-`."""
    return " ".join(f"{puncte[c]}{c}" for c in CULORI if puncte[c]) or "-"
