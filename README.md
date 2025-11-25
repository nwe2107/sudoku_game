# Sudoku Game (Tkinter)

Playable 9x9 Sudoku with a generator, solver, hints, notes/pencil marks, undo/redo, and a timer. The UI is built with Tkinter and runs locally with no network access.

## Requirements
- Python 3.9+ with Tkinter available (`python3 -m tkinter` should open a test window). Tkinter ships with the standard Python installer on Windows/macOS; on some Linux distros you may need the `tk`/`tk-dev` package.
- `pip` to install the optional packaging dependency.
- Optional: `pyinstaller` (installed from `requirements.txt`) if you want to build a standalone executable.

## Download
- Clone: `git clone <repo-url> sudoku_game && cd sudoku_game`  
  (Replace `<repo-url>` with this repository's URL.)
- Or download the repository ZIP from your Git host and unzip it.

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt    # installs only PyInstaller for packaging
```
The game itself uses only the Python standard library (Tkinter, random, time), so no extra runtime packages are required beyond Python.

## Run the game
```bash
python3 sudoku_game.py
```
This opens the Tkinter window. Use the mouse/keyboard to play.

## Controls
- Click a cell to select it; arrow keys/WASD move the selection.
- Type 1–9 to place a digit; 0/Backspace/Delete clears a cell.
- Hold Shift + 1–9 to toggle pencil marks in the selected cell.
- Cmd/Ctrl+Z to undo, Cmd/Ctrl+Y to redo.
- Buttons: New, Hint, Solve, Check, Clear Notes; difficulty dropdown (easy/medium/hard).

## Build a standalone executable with PyInstaller
1. Ensure PyInstaller is installed (`pip install -r requirements.txt`).
2. From the repo root, run one of:
   - Windows `.exe`:  
     ```bash
     pyinstaller --noconsole --onefile --name SudokuGame sudoku_game.py
     ```
   - macOS/Linux GUI binary (no console window):  
     ```bash
     pyinstaller --windowed --onefile --name SudokuGame sudoku_game.py
     ```
   - If you prefer a macOS `.app` bundle instead of a single file, omit `--onefile`.
3. Launch from `dist/` (e.g., `dist/SudokuGame.exe` on Windows, `dist/SudokuGame` or `dist/SudokuGame.app` on macOS).
4. Clean build artifacts if needed: `rm -rf build dist SudokuGame.spec`.

## Repository layout
- `sudoku_game.py` — main game script (UI + generator/solver logic).
- `requirements.txt` — optional dependency for packaging with PyInstaller.
