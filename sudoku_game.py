"""
Sudoku Game in Python (Tkinter)
- Playable 9x9 Sudoku with mouse + keyboard
- Generator (unique-solution puzzles), Solver, Hint, Check, New Game
- Notes/pencil-marks, Undo/Redo, Timer

Controls:
- Click a cell to select it.
- Type 1–9 to place a digit. Press 0 / Backspace / Delete to clear.
- Hold Shift and press 1–9 to toggle a pencil mark in the selected cell.
- Arrow keys / WASD move selection.
- Cmd/Ctrl+Z = Undo, Cmd/Ctrl+Y = Redo
- Buttons: New, Hint, Solve, Check, Clear Notes
"""

import random
import time
import tkinter as tk
from tkinter import messagebox

# ---------- Sudoku Logic Utilities ----------

def find_empty(board):
    """Return (r,c) of first empty cell or None if full."""
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                return r, c
    return None

def valid(board, r, c, val):
    """Check if placing val at (r,c) is valid under Sudoku rules."""
    # Row / Col
    if any(board[r][x] == val for x in range(9)):
        return False
    if any(board[x][c] == val for x in range(9)):
        return False
    # 3x3 box
    br = (r // 3) * 3
    bc = (c // 3) * 3
    for rr in range(br, br + 3):
        for cc in range(bc, bc + 3):
            if board[rr][cc] == val:
                return False
    return True

def solve(board):
    """
    Backtracking solver (modifies board in place). Returns True if solved, else False.
    """
    empty = find_empty(board)
    if not empty:
        return True
    r, c = empty
    for v in range(1, 10):
        if valid(board, r, c, v):
            board[r][c] = v
            if solve(board):
                return True
            board[r][c] = 0
    return False

def count_solutions(board, cap=2):
    """
    Count solutions up to 'cap' using backtracking. Returns number of solutions found (0..cap).
    Stops early once 'cap' is reached (for uniqueness checking).
    """
    count = 0

    def backtrack():
        nonlocal count
        if count >= cap:
            return
        empty = find_empty(board)
        if not empty:
            count += 1
            return
        r, c = empty
        # Small heuristic: try digits in random order for faster uniqueness checks
        for v in order:
            if valid(board, r, c, v):
                board[r][c] = v
                backtrack()
                if count >= cap:
                    break
                board[r][c] = 0

    order = list(range(1, 10))
    random.shuffle(order)
    backtrack()
    return count

def generate_full_board():
    """
    Generate a random, completely filled valid Sudoku board by permuting a base pattern.
    This is fast and yields a uniformly valid grid (not uniform over all Sudoku).
    """
    base = 3
    side = base * base

    def pattern(r, c):  # pattern for a baseline valid solution
        return (base * (r % base) + r // base + c) % side

    r_base = list(range(base))
    rows = [g * base + r for g in random.sample(r_base, k=base) for r in random.sample(r_base, k=base)]
    cols = [g * base + c for g in random.sample(r_base, k=base) for c in random.sample(r_base, k=base)]
    nums = random.sample(range(1, side + 1), k=side)

    board = [[nums[pattern(r, c)] for c in cols] for r in rows]
    return board

def make_puzzle(difficulty="medium"):
    """
    Create a puzzle by removing numbers while preserving a unique solution.
    Difficulty controls the target number of clues.
    """
    full = generate_full_board()
    puzzle = [row[:] for row in full]

    # Target clues by difficulty (rough guideline)
    targets = {
        "easy": random.randint(38, 46),
        "medium": random.randint(30, 37),
        "hard": random.randint(24, 29)
    }
    target = targets.get(difficulty, targets["medium"])

    # Positions to attempt to clear
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    # Remove symmetrically for aesthetics
    def symmetric_pair(r, c):
        return 8 - r, 8 - c

    removed = 0
    for (r, c) in cells:
        if puzzle[r][c] == 0:
            continue
        val = puzzle[r][c]
        r2, c2 = symmetric_pair(r, c)
        val2 = puzzle[r2][c2]

        # Try remove both (if same cell, just once)
        puzzle[r][c] = 0
        if (r, c) != (r2, c2):
            puzzle[r2][c2] = 0

        # Check uniqueness
        tmp = [row[:] for row in puzzle]
        sols = count_solutions(tmp, cap=2)

        if sols != 1:
            # revert if not unique
            puzzle[r][c] = val
            if (r, c) != (r2, c2):
                puzzle[r2][c2] = val2
        else:
            removed += 2 if (r, c) != (r2, c2) else 1

        # Stop if we hit clue target
        clues = 81 - sum(1 for rr in range(9) for cc in range(9) if puzzle[rr][cc] == 0)
        if clues <= target:
            break

    # Ensure solvable (should be) and cache a solution for hint logic
    solution = [row[:] for row in puzzle]
    solved_ok = solve(solution)
    if not solved_ok:
        # fallback: regenerate
        return make_puzzle(difficulty)
    return puzzle, solution

# ---------- UI (Tkinter) ----------

CELL_SIZE = 56
GRID_PAD = 16
FONT_MAIN = ("Helvetica", 20, "bold")
FONT_GIVEN = ("Helvetica", 20, "bold")
FONT_NOTE = ("Helvetica", 9)
BG = "#fafafa"
LINE = "#333333"
SUBLINE = "#888888"
HILITE = "#cfe8ff"
SEL = "#a9d2ff"
ERR = "#ffccd1"
GIVEN_COLOR = "#111111"
ENTRY_COLOR = "#0e4a2e"

class SudokuUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku (Python + Tkinter)")
        self.root.configure(bg=BG)
        self.canvas = tk.Canvas(
            root,
            width=GRID_PAD * 2 + CELL_SIZE * 9,
            height=GRID_PAD * 2 + CELL_SIZE * 9,
            bg="white",
            highlightthickness=0,
        )
        self.canvas.grid(row=0, column=0, columnspan=6, padx=10, pady=10)

        # Buttons
        self.btn_new = tk.Button(root, text="New", command=self.new_game, width=10)
        self.btn_hint = tk.Button(root, text="Hint", command=self.hint, width=10)
        self.btn_solve = tk.Button(root, text="Solve", command=self.solve_board, width=10)
        self.btn_check = tk.Button(root, text="Check", command=self.check_board, width=10)
        self.btn_clear_notes = tk.Button(root, text="Clear Notes", command=self.clear_notes, width=10)
        self.diff_var = tk.StringVar(value="medium")
        self.opt_diff = tk.OptionMenu(root, self.diff_var, "easy", "medium", "hard")

        self.btn_new.grid(row=1, column=0, padx=6, pady=(0, 10))
        self.btn_hint.grid(row=1, column=1, padx=6, pady=(0, 10))
        self.btn_solve.grid(row=1, column=2, padx=6, pady=(0, 10))
        self.btn_check.grid(row=1, column=3, padx=6, pady=(0, 10))
        self.btn_clear_notes.grid(row=1, column=4, padx=6, pady=(0, 10))
        self.opt_diff.grid(row=1, column=5, padx=6, pady=(0, 10))

        # Status bar (timer + message)
        self.status = tk.Label(root, text="Welcome!", anchor="w", bg=BG)
        self.status.grid(row=2, column=0, columnspan=6, sticky="we", padx=10, pady=(0, 10))

        # Game state
        self.given = [[False] * 9 for _ in range(9)]
        self.board = [[0] * 9 for _ in range(9)]
        self.solution = [[0] * 9 for _ in range(9)]
        # Notes: per cell, a set of digits 1..9 the user has penciled in
        self.notes = [[set() for _ in range(9)] for __ in range(9)]
        self.sel = (0, 0)
        self.start_time = time.time()
        self.timer_running = True
        self.undo_stack = []
        self.redo_stack = []

        # Events
        self.canvas.bind("<Button-1>", self.on_click)
        self.root.bind("<Key>", self.on_key)
        self.root.bind("<Control-z>", self.on_undo)
        self.root.bind("<Command-z>", self.on_undo)  # mac
        self.root.bind("<Control-y>", self.on_redo)
        self.root.bind("<Command-y>", self.on_redo)  # mac

        self.new_game()
        self.tick()

    # ---------- Timer ----------
    def tick(self):
        if self.timer_running:
            elapsed = int(time.time() - self.start_time)
            m, s = divmod(elapsed, 60)
            self.status.configure(text=f"Time: {m:02d}:{s:02d}    Difficulty: {self.diff_var.get()}")
        self.root.after(500, self.tick)

    # ---------- Drawing ----------
    def draw(self):
        self.canvas.delete("all")
        x0 = GRID_PAD
        y0 = GRID_PAD

        # Highlights: row/col/box of selection
        sr, sc = self.sel
        for r in range(9):
            for c in range(9):
                x = x0 + c * CELL_SIZE
                y = y0 + r * CELL_SIZE
                w = CELL_SIZE
                h = CELL_SIZE

                # soft highlight same row/col + box
                if r == sr or c == sc or ((r // 3, c // 3) == (sr // 3, sc // 3)):
                    self.canvas.create_rectangle(x, y, x + w, y + h, fill=HILITE, width=0)

        # Selection
        x = x0 + sc * CELL_SIZE
        y = y0 + sr * CELL_SIZE
        self.canvas.create_rectangle(x, y, x + CELL_SIZE, y + CELL_SIZE, fill=SEL, width=0)

        # Cells: numbers & notes
        for r in range(9):
            for c in range(9):
                x = x0 + c * CELL_SIZE
                y = y0 + r * CELL_SIZE
                v = self.board[r][c]
                # Error coloring (if violates rule)
                bad = False
                if v != 0:
                    # temporary check: if duplicates in row/col/box
                    # (only consider user-entered values, not given) -> highlight conflicts
                    if not self.given[r][c]:
                        # If same value appears elsewhere in row/col/box, mark error
                        # (This is a user-friendly immediate feedback)
                        for cc in range(9):
                            if cc != c and self.board[r][cc] == v:
                                bad = True
                                break
                        if not bad:
                            for rr in range(9):
                                if rr != r and self.board[rr][c] == v:
                                    bad = True
                                    break
                        if not bad:
                            br = (r // 3) * 3
                            bc = (c // 3) * 3
                            for rr in range(br, br + 3):
                                for cc in range(bc, bc + 3):
                                    if (rr, cc) != (r, c) and self.board[rr][cc] == v:
                                        bad = True
                                        break
                                if bad:
                                    break

                # Draw cell background if error
                if bad:
                    self.canvas.create_rectangle(x, y, x + CELL_SIZE, y + CELL_SIZE, fill=ERR, width=0)

                # Grid thin lines
                self.canvas.create_rectangle(x, y, x + CELL_SIZE, y + CELL_SIZE, outline=SUBLINE, width=1)

                if v != 0:
                    color = GIVEN_COLOR if self.given[r][c] else ENTRY_COLOR
                    self.canvas.create_text(
                        x + CELL_SIZE / 2,
                        y + CELL_SIZE / 2,
                        text=str(v),
                        font=FONT_GIVEN if self.given[r][c] else FONT_MAIN,
                        fill=color,
                    )
                else:
                    # draw notes (3x3 tiny digits)
                    if self.notes[r][c]:
                        for d in range(1, 10):
                            if d in self.notes[r][c]:
                                nx = x + ((d - 1) % 3) * (CELL_SIZE / 3) + (CELL_SIZE / 6)
                                ny = y + ((d - 1) // 3) * (CELL_SIZE / 3) + (CELL_SIZE / 6)
                                self.canvas.create_text(nx, ny, text=str(d), font=FONT_NOTE, fill="#444444")

        # Bold lines for 3x3 boxes
        for i in range(10):
            lw = 3 if i % 3 == 0 else 1
            self.canvas.create_line(x0, y0 + i * CELL_SIZE, x0 + 9 * CELL_SIZE, y0 + i * CELL_SIZE, width=lw, fill=LINE)
            self.canvas.create_line(x0 + i * CELL_SIZE, y0, x0 + i * CELL_SIZE, y0 + 9 * CELL_SIZE, width=lw, fill=LINE)

    # ---------- Game Setup ----------
    def new_game(self):
        diff = self.diff_var.get()
        puzzle, sol = make_puzzle(diff)
        self.board = [row[:] for row in puzzle]
        self.solution = sol
        self.given = [[puzzle[r][c] != 0 for c in range(9)] for r in range(9)]
        self.notes = [[set() for _ in range(9)] for __ in range(9)]
        self.sel = (0, 0)
        self.start_time = time.time()
        self.timer_running = True
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.status.configure(text=f"New game started · Difficulty: {diff}")
        self.draw()

    # ---------- Input Handling ----------
    def on_click(self, event):
        x = event.x - GRID_PAD
        y = event.y - GRID_PAD
        if 0 <= x < CELL_SIZE * 9 and 0 <= y < CELL_SIZE * 9:
            c = x // CELL_SIZE
            r = y // CELL_SIZE
            self.sel = (int(r), int(c))
            self.draw()

    def on_key(self, event):
        key = event.keysym
        r, c = self.sel

        # Movement
        if key in ("Left", "a", "A"):
            self.sel = (r, max(0, c - 1))
            self.draw()
            return
        if key in ("Right", "d", "D"):
            self.sel = (r, min(8, c + 1))
            self.draw()
            return
        if key in ("Up", "w", "W"):
            self.sel = (max(0, r - 1), c)
            self.draw()
            return
        if key in ("Down", "s", "S"):
            self.sel = (min(8, r + 1), c)
            self.draw()
            return

        # Delete / Clear
        if key in ("BackSpace", "Delete", "KP_Delete", "0"):
            self.place_number(0, note_mode=False)
            return

        # Digits
        if key.isdigit():
            val = int(key)
            shift = (event.state & 0x0001) != 0  # Shift pressed?
            if 1 <= val <= 9:
                self.place_number(val, note_mode=shift)
            elif val == 0:
                self.place_number(0, note_mode=False)
            return

        # Undo/Redo already handled by bindings, but support here too
        if key.lower() == "z" and (event.state & 0x0004 or event.state & 0x0008):
            self.on_undo(None)
        if key.lower() == "y" and (event.state & 0x0004 or event.state & 0x0008):
            self.on_redo(None)

    def push_undo(self):
        snapshot = {
            "board": [row[:] for row in self.board],
            "notes": [[s.copy() for s in row] for row in self.notes],
            "sel": self.sel,
        }
        self.undo_stack.append(snapshot)
        # once we make a new action, redo history is invalid
        self.redo_stack.clear()

    def on_undo(self, _evt):
        if not self.undo_stack:
            return
        current = {
            "board": [row[:] for row in self.board],
            "notes": [[s.copy() for s in row] for row in self.notes],
            "sel": self.sel,
        }
        last = self.undo_stack.pop()
        self.redo_stack.append(current)
        self.board = [row[:] for row in last["board"]]
        self.notes = [[s.copy() for s in row] for row in last["notes"]]
        self.sel = last["sel"]
        self.draw()

    def on_redo(self, _evt):
        if not self.redo_stack:
            return
        current = {
            "board": [row[:] for row in self.board],
            "notes": [[s.copy() for s in row] for row in self.notes],
            "sel": self.sel,
        }
        nxt = self.redo_stack.pop()
        self.undo_stack.append(current)
        self.board = [row[:] for row in nxt["board"]]
        self.notes = [[s.copy() for s in row] for row in nxt["notes"]]
        self.sel = nxt["sel"]
        self.draw()

    def place_number(self, val, note_mode=False):
        r, c = self.sel
        if self.given[r][c]:
            return  # cannot edit given cells

        self.push_undo()

        if note_mode:
            if val == 0:
                return
            if val in self.notes[r][c]:
                self.notes[r][c].remove(val)
            else:
                self.notes[r][c].add(val)
        else:
            self.board[r][c] = val
            # Clear notes in this cell if a value is placed
            if val != 0:
                self.notes[r][c].clear()
            # Optional: auto-remove that note from peers
            if val != 0:
                for cc in range(9):
                    self.notes[r][cc].discard(val)
                for rr in range(9):
                    self.notes[rr][c].discard(val)
                br = (r // 3) * 3
                bc = (c // 3) * 3
                for rr in range(br, br + 3):
                    for cc in range(bc, bc + 3):
                        self.notes[rr][cc].discard(val)

        self.draw()
        self.check_win()

    # ---------- Buttons ----------
    def hint(self):
        # Fill one correct cell (the first empty) from the solution
        empty = find_empty(self.board)
        if not empty:
            messagebox.showinfo("Hint", "No empty cells. Nice!")
            return
        r, c = empty
        self.push_undo()
        self.board[r][c] = self.solution[r][c]
        self.notes[r][c].clear()
        self.sel = (r, c)
        self.draw()
        self.check_win()

    def solve_board(self):
        self.push_undo()
        # Copy board & solve
        temp = [row[:] for row in self.board]
        if solve(temp):
            self.board = temp
            self.notes = [[set() for _ in range(9)] for __ in range(9)]
            self.draw()
            self.check_win(show_message=False)
            messagebox.showinfo("Solve", "Solved the puzzle.")
        else:
            messagebox.showwarning("Solve", "No solution found (unexpected).")

    def check_board(self):
        # Check for rule violations or completeness against solution
        # If complete and matches, congrats
        for r in range(9):
            for c in range(9):
                v = self.board[r][c]
                if v == 0:
                    messagebox.showinfo("Check", "Not complete yet. Keep going!")
                    return
                if v != self.solution[r][c]:
                    messagebox.showwarning("Check", "Something is wrong. Try a different number.")
                    return
        messagebox.showinfo("Check", "Looks perfect! 🎉")

    def clear_notes(self):
        self.push_undo()
        self.notes = [[set() for _ in range(9)] for __ in range(9)]
        self.draw()

    # ---------- Win State ----------
    def check_win(self, show_message=True):
        for r in range(9):
            for c in range(9):
                if self.board[r][c] != self.solution[r][c]:
                    return
        self.timer_running = False
        if show_message:
            elapsed = int(time.time() - self.start_time)
            m, s = divmod(elapsed, 60)
            messagebox.showinfo("Sudoku", f"You solved it in {m:02d}:{s:02d}! 🎉")

# ---------- Main ----------

if __name__ == "__main__":
    root = tk.Tk()
    app = SudokuUI(root)
    app.draw()
    root.mainloop()