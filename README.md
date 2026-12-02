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

<table>
  <tr>
    <td><img src="docs/figuri/intrare_1_08.jpg" height="300" alt="game board after move 1_08"></td>
    <td><img src="docs/figuri/intrare_0073.jpg" height="300" alt="score board photo 0073"></td>
    <td><pre>1_08.txt:
33 R
42 Y
4R 1Y</pre><pre>1_mapare_table_scor.txt,
line 8:
1_08.jpg  0073.jpg</pre></td>
  </tr>
</table>

*Move 1_08. Left: the new piece (circled), red on 33 and yellow on 42. Middle: the score board of player 2 after the
move, photo 0073 from the pool. Right: what the program writes.*

## Results

| data | positions | piece | move score | score board | points |
|---|---|---|---|---|---|
| training (5 games, 100 moves) | 100/100 | 100/100 | 100/100 | 100/100 | 8.00 / 8.00 |
| fake test (1 game, 20 moves) | 20/20 | 20/20 | 20/20 | 20/20 | 1.60 / 1.60 |

Running all 5 training games takes about 13 seconds.

## How it works

### Game board (`cod/tabla_joc.py`, `cod/reguli.py`)

**Cell centres.** The board is a hexagon of radius 5, described with axial coordinates (q, r). Since the phone and the
board do not move, every cell centre is a fixed affine formula in q and r, the same for all photos. The 6 printed
symbols in the corners are not positions; the other 85 cells are numbered 1–85 in reading order.

<p align="center"><img src="docs/figuri/centre_celule.jpg" width="460" alt="the 85 positions on the empty board"></p>

*The empty board with the 85 positions and the cell centres given by the formula (green), computed from the printed
symbols R, G and O (red).*

**New piece.** In a disc of radius 35 px around each free cell, count the dark pixels (grey < 90). The new piece is
the 2 free cells with the largest dark fraction (top-k selection), so no "occupied" threshold is needed: the gap
between pieces and empty cells is huge.

<p align="center">
  <img src="docs/figuri/disc_ocupat_5_20_72.jpg" width="165" alt="disc on a piece">
  &nbsp;
  <img src="docs/figuri/disc_gol_4_08_43.jpg" width="165" alt="disc on an empty cell">
</p>

*The 35 px disc (green) and its dark pixels (red). Left: the least dark piece hexagon in the training data, 46.4%.
Right: the darkest empty cell, 0.21%.*

**Colour.** Keep only the coloured pixels of the disc in HSV (S ≥ 40 removes white reflections, V ≥ 130 removes the
black background). Each pixel votes for the reference hue closest to it on the colour circle (nearest centroid with
circular distance); the colour with the most votes wins (majority vote).

<p align="center"><img src="docs/figuri/pixeli_colorati.jpg" width="640" alt="coloured pixels of one hexagon of each colour"></p>

*One hexagon of each colour, in the order R G O B Y P. Top: the crop around the centre. Bottom: only the coloured
pixels; the black background and the white reflections are gone.*

**Move score.** Each new hexagon scores one point for every hexagon of its colour in the straight lines that start
next to it, in the 6 directions, on the board as it was before the move.

### Score board (`cod/tabla_scor.py`)

<img src="docs/figuri/tabla_scor_0073.jpg" align="right" height="420" alt="score board reader on photo 0073">

The score board is a fixed grid: 6 columns (R G O B Y P) and rows 0–18, read from the bottom up. In each column the
marker cube sits in the most colourful cell: the 50 × 50 px patch whose mean (a, b) in Lab space is farthest from grey
(chroma).

All 200 candidate photos are read once into a 200 × 6 matrix. For every move, the chosen photo is the one closest
(sum of absolute differences) to the cumulative score of the player who moved (odd moves: player 1, even moves:
player 2).

*On the right: photo 0073, the 6 × 19 patches (orange), the most colourful one in each column (green) and the score
read: 7 1 2 0 2 0.*

<br clear="right">

## Limitations

All constants (cell centres, score grid, reference hues, thresholds) are written in the code; `cod/masuratori.py`
recomputes them from the training images and the empty boards. This works because the phone stays fixed above the
board. For a different camera position the constants have to be recomputed, and a camera that moves between photos
would first need the board to be located in each photo (for example with a homography), which this project does not do.

## Requirements

- **Python 3.12 or newer** (tested with 3.13.7);
- **numpy 2.5.5** and **opencv-python 5.1.0.95**, pinned in `cod/requirements.txt`.

```bash
python3 -m venv .venv
.venv/bin/pip install -r cod/requirements.txt
```

On Windows: `py -m venv .venv`, `.venv\Scripts\pip install -r cod\requirements.txt`, and `.venv\Scripts\python`
instead of `.venv/bin/python` below. On macOS 14 or older, pip builds OpenCV from source (several minutes, needs the
Xcode Command Line Tools).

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
