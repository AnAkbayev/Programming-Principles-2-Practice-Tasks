# TSIS 3 — Racer Game

Arcade-style lane racer built with Python and Pygame. Includes traffic, road hazards, dynamic events, three power-ups, difficulty scaling, score/distance tracking, settings persistence, and a local top-10 leaderboard.

## Requirements
- Python 3.9+
- Pygame 2.5+

## Run
```bash
python -m pip install -r requirements.txt
python main.py
```

## Controls
- **Left / A** — move one lane left
- **Right / D** — move one lane right
- **ESC** — pause/resume
- **M** (while paused) — return to the main menu
- In the name-entry screen, type a name and press **Enter**.

## Gameplay
- Collect weighted coins (1, 2, or 5 points of coin value) and avoid red traffic cars, oil slicks, potholes, and barriers.
- Nitro temporarily increases speed; Shield blocks one collision; Repair stores one crash save.
- Blue nitro strips and speed bumps appear as road events.
- Traffic and hazard spawn frequency increase as distance grows.
- Coins, distance, and power-up bonuses contribute to score. The race finishes at 5,000 distance units.
- Settings are saved in `settings.json`; the top 10 scores are saved in `leaderboard.json`.

## Repository layout
```text
TSIS3/
├── main.py
├── racer.py
├── ui.py
├── persistence.py
├── settings.json
├── leaderboard.json
├── requirements.txt
├── README.md
└── assets/
```

## GitHub
From the directory containing `TSIS3/`:
```bash
git init
git add TSIS3
git commit -m "Add TSIS 3 racer game with hazards and power-ups"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```
