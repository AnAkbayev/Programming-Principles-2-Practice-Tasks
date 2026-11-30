# Practice 10 — Pygame Projects

This ZIP contains three independent Python/Pygame projects: **Racer**, **Snake**, and **Paint**. Each project can be opened and run on its own.

## Important note about the lecture examples

The lecture starter project files were not attached to the request. These are therefore complete, self-contained implementations of the assignment requirements; they do not claim to modify the unseen lecture examples. The artwork is drawn with Pygame shapes in the source code, so no separate image or sound assets are required.

## Requirements

- Python 3.10 or newer
- Pygame 2.6.1 (listed in the root `requirements.txt` and in each project folder)

Install the dependency once from this folder:

```text
python -m pip install -r requirements.txt
```

On Windows, `py -m pip install -r requirements.txt` can be used if `python` is not on PATH.

## Run a project

From this folder, run one of these commands:

```text
python Racer/main.py
python Snake/main.py
python Paint/main.py
```

Or enter a project folder, install its `requirements.txt`, and run `python main.py` there. On Windows, replace `python` with `py` if needed.

## Projects

### Racer

- Arrow keys or **A/D** steer the car.
- Avoid traffic. Passing enemy cars increases the **Passed** count.
- Gold coins spawn at random intervals and positions; collect them to increase the counter in the **top-right** corner.
- Traffic gradually speeds up. After a crash, press **R** to restart or **Esc** to quit.
- Uses a timed game loop, sprite classes/groups, collision detection, score display, and a scrolling road, following the feature progression of the referenced CodersLegacy tutorial series.

### Snake

- Move with the **arrow keys** or **W/A/S/D**.
- Hitting a wall or the snake's own body ends the run.
- Food appears only in unoccupied board cells.
- Score and level are displayed above the board. Every four foods advances a level and increases the movement speed.
- To change the level threshold, edit `FOODS_PER_LEVEL` near the top of `Snake/main.py`. The starting speed, speed increase, and maximum speed are configurable constants there too.
- Press **R** after game over to restart or **Esc** to quit.

### Paint

- Select **Freehand**, **Rectangle**, **Circle**, or **Eraser** from the toolbar.
- Click a palette swatch to select a color.
- Drag on the canvas to draw. For a circle, drag from the center to its edge; for a rectangle, drag between opposite corners.
- Use the toolbar buttons or **+ / -** keys to change brush/outline thickness. **Clear canvas** removes the drawing. **Esc** closes the window.

## Source references

- [CodersLegacy — Python Pygame Tutorial](https://coderslegacy.com/python/python-pygame-tutorial/)
- [CodersLegacy — Pygame Tutorial Part 2](https://coderslegacy.com/python/pygame-tutorial-part-2/)
- [CodersLegacy — Pygame Tutorial Part 3](https://coderslegacy.com/python/pygame-tutorial-part-3/)
- [Nerd Paradise — PyGame Tutorial: More on Input](https://nerdparadise.com/programming/pygame/part6)

