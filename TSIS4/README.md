# TSIS 4 — Snake Game (PostgreSQL)

## Requirements
Python 3.9+, PostgreSQL, Pygame, psycopg2-binary.

## Setup
Create a database:
```sql
CREATE DATABASE snake_game;
```
The game creates `players` and `game_sessions` tables on startup; their schema is also in `schema.sql`.

Configure connection variables if needed:
- `SNAKE_DB_HOST` (default `localhost`)
- `SNAKE_DB_PORT` (default `5432`)
- `SNAKE_DB_NAME` (default `snake_game`)
- `SNAKE_DB_USER` (default `postgres`)
- `SNAKE_DB_PASSWORD` (default empty)

Windows PowerShell example:
```powershell
$env:SNAKE_DB_PASSWORD="your_password"
```

Install and run:
```bash
python -m pip install -r requirements.txt
python main.py
```
PostgreSQL must be running and accessible when starting the game.

## Controls
Arrow keys / WASD steer. ESC pauses/resumes. M returns to menu while paused.
Enter a username before starting a run.

## Features
Weighted normal food, timed food, poison that removes two tail segments, Speed boost and Slow motion (5 seconds), Shield (one collision), power-up field timeout (8 seconds), level-based obstacles from Level 3, settings JSON, PostgreSQL top 10 and personal best.

Sound preference is saved as requested; no audio playback/assets are bundled.

## Repository
```text
TSIS4/
├── main.py
├── game.py
├── db.py
├── ui.py
├── config.py
├── settings.json
├── schema.sql
├── requirements.txt
├── README.md
└── assets/
```

## GitHub
```bash
git init
git add TSIS4
git commit -m "Add Snake game with PostgreSQL leaderboard and power-ups"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```
