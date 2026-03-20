"""
Tic Tac Toe – Python/Tkinter graphical game
Two players take turns clicking cells to place X or O.
The game detects wins and draws, tracks the score, and
lets players start a new game at any time.
"""

import tkinter as tk
from tkinter import font as tkfont

# ── Colour palette ────────────────────────────────────────────────────────────
BG_COLOR        = "#1a1a2e"   # dark navy background
BOARD_BG        = "#16213e"   # board panel background
CELL_BG         = "#0f3460"   # empty cell
CELL_HOVER      = "#1a4a7a"   # cell while hovering
X_COLOR         = "#e94560"   # player X colour (red-pink)
O_COLOR         = "#00d4aa"   # player O colour (teal)
WIN_CELL_BG     = "#2a2a5a"   # winning-cell highlight
STATUS_FG       = "#e0e0e0"   # status bar text
SCORE_FG        = "#ffffff"
BUTTON_BG       = "#533483"
BUTTON_ACTIVE   = "#6a45a0"

WINNING_COMBOS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
]


class TicTacToe:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Tic Tac Toe")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_COLOR)

        # Game state
        self.board: list[str] = [""] * 9   # "" | "X" | "O"
        self.current_player = "X"
        self.game_over = False
        self.scores = {"X": 0, "O": 0, "Draw": 0}

        # Fonts
        self._big_font   = tkfont.Font(family="Helvetica", size=40, weight="bold")
        self._small_font = tkfont.Font(family="Helvetica", size=13, weight="bold")
        self._btn_font   = tkfont.Font(family="Helvetica", size=12, weight="bold")
        self._title_font = tkfont.Font(family="Helvetica", size=22, weight="bold")

        self._build_ui()

    # ── UI construction ────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        # Title
        tk.Label(
            self.root, text="Tic  Tac  Toe",
            font=self._title_font, bg=BG_COLOR, fg=SCORE_FG, pady=12
        ).pack(fill="x")

        # Score panel
        score_frame = tk.Frame(self.root, bg=BG_COLOR)
        score_frame.pack(fill="x", padx=20)

        self._score_x_var   = tk.StringVar(value="X:  0")
        self._score_draw_var = tk.StringVar(value="Draw:  0")
        self._score_o_var   = tk.StringVar(value="O:  0")

        tk.Label(score_frame, textvariable=self._score_x_var,
                 font=self._small_font, bg=BG_COLOR, fg=X_COLOR).pack(side="left",  expand=True)
        tk.Label(score_frame, textvariable=self._score_draw_var,
                 font=self._small_font, bg=BG_COLOR, fg=STATUS_FG).pack(side="left", expand=True)
        tk.Label(score_frame, textvariable=self._score_o_var,
                 font=self._small_font, bg=BG_COLOR, fg=O_COLOR).pack(side="right", expand=True)

        # Board
        board_frame = tk.Frame(self.root, bg=BOARD_BG, padx=15, pady=15)
        board_frame.pack(padx=20, pady=12)

        self._cell_buttons: list[tk.Button] = []
        for i in range(9):
            btn = tk.Button(
                board_frame,
                text="", font=self._big_font,
                width=3, height=1,
                bg=CELL_BG, fg=SCORE_FG,
                activebackground=CELL_HOVER,
                relief="flat", bd=0,
                cursor="hand2",
                command=lambda idx=i: self._on_cell_click(idx),
            )
            btn.grid(row=i // 3, column=i % 3, padx=6, pady=6)
            btn.bind("<Enter>", lambda e, b=btn: self._on_hover(b, True))
            btn.bind("<Leave>", lambda e, b=btn: self._on_hover(b, False))
            self._cell_buttons.append(btn)

        # Status label
        self._status_var = tk.StringVar(value="Player X's turn")
        tk.Label(
            self.root, textvariable=self._status_var,
            font=self._small_font, bg=BG_COLOR, fg=STATUS_FG, pady=6
        ).pack()

        # Buttons row
        btn_frame = tk.Frame(self.root, bg=BG_COLOR)
        btn_frame.pack(pady=(0, 16))

        tk.Button(
            btn_frame, text="New Game", font=self._btn_font,
            bg=BUTTON_BG, fg=SCORE_FG, activebackground=BUTTON_ACTIVE,
            relief="flat", padx=18, pady=6, cursor="hand2",
            command=self._new_game,
        ).pack(side="left", padx=8)

        tk.Button(
            btn_frame, text="Reset Scores", font=self._btn_font,
            bg=BUTTON_BG, fg=SCORE_FG, activebackground=BUTTON_ACTIVE,
            relief="flat", padx=18, pady=6, cursor="hand2",
            command=self._reset_scores,
        ).pack(side="left", padx=8)

    # ── Event handlers ─────────────────────────────────────────────────────────

    def _on_hover(self, btn: tk.Button, entering: bool) -> None:
        if btn["text"] == "" and not self.game_over:
            btn.configure(bg=CELL_HOVER if entering else CELL_BG)

    def _on_cell_click(self, idx: int) -> None:
        if self.game_over or self.board[idx]:
            return

        self.board[idx] = self.current_player
        color = X_COLOR if self.current_player == "X" else O_COLOR
        self._cell_buttons[idx].configure(text=self.current_player, fg=color)

        winner_combo = self._check_winner()
        if winner_combo:
            self._handle_win(winner_combo)
        elif "" not in self.board:
            self._handle_draw()
        else:
            self.current_player = "O" if self.current_player == "X" else "X"
            self._status_var.set(f"Player {self.current_player}'s turn")

    def _check_winner(self) -> tuple[int, int, int] | None:
        for combo in WINNING_COMBOS:
            a, b, c = combo
            if self.board[a] and self.board[a] == self.board[b] == self.board[c]:
                return combo
        return None

    def _handle_win(self, combo: tuple[int, int, int]) -> None:
        self.game_over = True
        winner = self.current_player
        self.scores[winner] += 1
        self._update_score_display()

        # Highlight winning cells
        for idx in combo:
            self._cell_buttons[idx].configure(bg=WIN_CELL_BG)

        # Disable all cells
        for btn in self._cell_buttons:
            btn.configure(state="disabled", disabledforeground=btn.cget("fg"))

        self._status_var.set(f"Player {winner} wins!")

    def _handle_draw(self) -> None:
        self.game_over = True
        self.scores["Draw"] += 1
        self._update_score_display()
        self._status_var.set("It's a draw!")
        for btn in self._cell_buttons:
            btn.configure(state="disabled")

    # ── Game control ───────────────────────────────────────────────────────────

    def _new_game(self) -> None:
        self.board = [""] * 9
        self.game_over = False
        # Keep current_player so the winner goes first on next round
        for btn in self._cell_buttons:
            btn.configure(
                text="", fg=SCORE_FG,
                bg=CELL_BG, state="normal",
            )
        self._status_var.set(f"Player {self.current_player}'s turn")

    def _reset_scores(self) -> None:
        self.scores = {"X": 0, "O": 0, "Draw": 0}
        self._update_score_display()
        self._new_game()

    def _update_score_display(self) -> None:
        self._score_x_var.set(f"X:  {self.scores['X']}")
        self._score_draw_var.set(f"Draw:  {self.scores['Draw']}")
        self._score_o_var.set(f"O:  {self.scores['O']}")


def main() -> None:
    root = tk.Tk()
    TicTacToe(root)
    root.mainloop()


if __name__ == "__main__":
    main()
