# 8-Puzzle Solver — Flask App
**Course:** CSC-471 Artificial Intelligence | Spring 2026

## Setup & Run

```bash
# 1. Install dependency
pip install flask

# 2. Run the app
python app.py

# 3. Open in browser
http://127.0.0.1:5000
```

## Features
- Editable puzzle grid (click a tile, type a number)
- Random solvable puzzle generator
- BFS solver returning the shortest path
- Step-by-step solution playback with play/pause/speed controls
- Stats: total moves, nodes explored, solution depth

## Project Structure
```
8puzzle/
├── app.py              # Flask backend + BFS algorithm
├── requirements.txt
└── templates/
    └── index.html      # Full UI (HTML + CSS + JS)
```
