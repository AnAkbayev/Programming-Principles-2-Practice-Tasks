# Practice 11 — Pygame Projects

This package contains three separate, runnable projects: **Racer**, **Snake**, and **Paint**. Each project has its own `main.py`, `README.md`, and `requirements.txt`. All graphics are drawn with Pygame, so no external image or sound files are needed.

## Note about the Practice 8 examples

The Practice 8 starter project files were not attached. These are self-contained implementations of the requested Practice 11 features, using the same kind of base game functionality, rather than edits to unseen files.

## Requirements and setup

- Python 3.10 or newer
- Pygame 2.6.1

Install the dependency from this folder:

```text
python -m pip install -r requirements.txt
```

On Windows, use `py -m pip install -r requirements.txt` if `python` is not on PATH.

## Run a project

Run one of these commands from this folder:

```text
python Racer/main.py
python Snake/main.py
python Paint/main.py
```

Or enter a project folder, install that folder's `requirements.txt`, then run `python main.py` there.

## Racer

- Steer with the **left/right arrows** or **A/D**; avoid enemy cars.
- Coins spawn at random positions and intervals. Each coin shows its value: **1**, **2**, or **3** points. Higher-value coins appear less often.
- Every **5 coin points** increases the speed of enemy cars. Change `COINS_PER_SPEEDUP` near the top of `Racer/main.py` to use a different threshold.
- The top-right counter shows total coin points. After a crash, press **R** to restart or **Esc** to quit.

## Snake

- Move with the **arrow keys** or **W/A/S/D**. Wall and self collisions end the game.
- Food appears only in free cells and has a random value of **1**, **2**, or **3** points. Higher values are less common.
- Each food expires after **8 seconds**; an expired food disappears and a new one is generated elsewhere. The bar above the board shows the remaining time.
- The score counts food points. Every four food items advances the level and increases movement speed. Adjust `FOOD_LIFETIME_MS` and `FOODS_PER_LEVEL` in `Snake/main.py` to change the timer and level threshold.
- Press **R** after game over to restart or **Esc** to quit.

## Paint

- Choose **Freehand**, **Rectangle**, **Circle**, **Eraser**, **Square**, **Right triangle**, **Equilateral triangle**, or **Rhombus** from the toolbar.
- Select a color from the palette, then drag on the canvas to draw. The circle drag starts at its center; other shapes use the drag area as their bounds.
- Use **+ / -** or the toolbar buttons to change line thickness. **Clear canvas** removes the drawing. **Esc** closes the window.

