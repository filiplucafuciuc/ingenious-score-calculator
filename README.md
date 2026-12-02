# Ingenious score calculator

Automatic score calculator for the board game *Ingenious*, built with classical computer vision (OpenCV and numpy):
no neural networks and no training stage.

Fuciuc Filip-Luca, group 334. Assignment 1 of the computer vision course CAVA 2026, Faculty of Mathematics and
Computer Science, University of Bucharest.

## The task

Each game has 20 photos of the game board, one after every move, taken with a phone fixed above the board. For every
photo the program finds:

1. the positions (1–85) of the 2 hexagons of the piece placed in that move;
2. the colour of each hexagon (R G O B Y P: red, green, orange, blue, yellow, purple);
3. the score of the move;
4. the photo of the matching score board (the cumulative score of the player who moved), chosen from a pool of
   200 candidate photos.

## Results

| data | positions | piece | move score | score board | points |
|---|---|---|---|---|---|
| training (5 games, 100 moves) | 100/100 | 100/100 | 100/100 | 100/100 | 8.00 / 8.00 |
| fake test (1 game, 20 moves) | 20/20 | 20/20 | 20/20 | 20/20 | 1.60 / 1.60 |

Running all 5 training games takes about 13 seconds.

## How it works

**Game board** (`cod/tabla_joc.py`, `cod/reguli.py`)
- The board is a hexagon of radius 5 described with axial coordinates (q, r). Since the phone does not move, every
  cell centre is a fixed affine formula in q and r.
- **New piece:** in a disc of radius 35 px around each free cell, count the dark pixels (grey < 90). The new piece is
  the 2 free cells with the largest dark fraction (top-k, no "occupied" threshold needed).
- **Colour:** keep the coloured pixels of the disc (HSV, S ≥ 40 and V ≥ 130); each pixel votes for the reference hue
  closest to it on the colour circle; the colour with the most votes wins.
- **Move score:** from each new hexagon, walk the 6 directions and count the consecutive hexagons of the same colour,
  on the board as it was before the move.

**Score board** (`cod/tabla_scor.py`)
- The score board is a fixed 6 × 19 grid (one column per colour, rows 0–18). In each column the marker sits in the
  most colourful cell: the 50 × 50 px patch whose mean (a, b) in Lab space is farthest from grey.
- All 200 candidate photos are read once into a 200 × 6 matrix. For every move, the chosen photo is the one closest
  (sum of absolute differences) to the cumulative score of the player who moved.

All constants (cell centres, score grid, reference hues, thresholds) are written in the code. `cod/masuratori.py`
recomputes them from the training images and the empty boards.

## Requirements

- **Python 3.12 or newer** (tested with 3.13.7);
- **numpy 2.5.5** and **opencv-python 5.1.0.95**, pinned in `cod/requirements.txt`.

PyPI has prebuilt opencv-python 5.1.0.95 wheels for Windows, Linux and macOS 15 or newer. On macOS 14 or older, pip
builds OpenCV from source, which takes more than 7 minutes and needs a C++ compiler (Xcode Command Line Tools).

```bash
python3 -m venv .venv
.venv/bin/pip install -r cod/requirements.txt
```

On Windows: `py -m venv .venv`, `.venv\Scripts\pip install -r cod\requirements.txt`, and `.venv\Scripts\python`
instead of `.venv/bin/python` below.

## Usage

```bash
.venv/bin/python cod/ruleaza.py <data_folder> <results_folder>
```

- `<data_folder>` contains `table-joc/` (the game board photos `g_ii.jpg`, game g, move ii) and `table-scor/`
  (the 200 candidate score board photos `0001.jpg`…`0200.jpg`);
- `<results_folder>` is created if it does not exist.

| task | file | content |
|---|---|---|
| 1. piece positions | `g_ii.txt`, lines 1–2 | `position colour`, positions in ascending order |
| 2. piece colours | `g_ii.txt`, lines 1–2 | one of R G O B Y P |
| 3. move score | `g_ii.txt`, line 3 | e.g. `3R 2Y`; `-` if the move scores nothing |
| 4. score board | `g_mapare_table_scor.txt` | 20 lines `g_ii.jpg<TAB>NNNN.jpg`, in move order |

The images are course material and are not included in this repository.

### Checking against the training annotations

```bash
.venv/bin/python cod/ruleaza.py antrenare rezultate/antrenare
.venv/bin/python cod/verifica.py rezultate/antrenare antrenare/table-joc
```

### Recomputing the constants

With `antrenare/` and `imagini_auxiliare/` (the empty boards `tabla_joc_1.jpg` and `tabla_scor_2.jpg`) next to
`cod/`:

```bash
.venv/bin/python cod/masuratori.py
```

## Repository layout

| file | role |
|---|---|
| `cod/ruleaza.py` | main script: loops over games and moves and writes the result files |
| `cod/reguli.py` | game rules: the cells, positions 1–85 and the move score (no images) |
| `cod/tabla_joc.py` | game board photo: the new piece and its colours |
| `cod/tabla_scor.py` | score board photo: the score shown for each colour |
| `cod/verifica.py` | compares the results with the annotations, like the official evaluation script |
| `cod/masuratori.py` | recomputes the constants written in the code |
| `docs/334_Fuciuc_Filip_documentatie.pdf` | the full write-up, in Romanian (built from `docs/documentatie.html`) |

The code identifiers, comments and the write-up are in Romanian, the language of the course.
