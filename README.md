# Teeko AI

A command-line [Teeko](https://en.wikipedia.org/wiki/Teeko) player written in Python. You play against an AI that searches ahead with minimax and alpha-beta pruning, and scores positions it cannot search to the end with a heuristic.

## The game

Teeko is played by two players on a 5×5 board. Each player has four markers, black (`b`) or red (`r`), and black moves first.

1. **Drop phase.** Players take turns placing one marker on any empty square until all eight markers are on the board.
2. **Move phase.** Players take turns moving one of their own markers to an adjacent empty square. Diagonal moves count. Pieces cannot wrap around the edge of the board.

A player wins as soon as their four markers form:

- a line of four horizontally, vertically, or diagonally, or
- a 2×2 square.

## Running it

Requires Python 3. There are no dependencies to install.

```bash
python3 game.py
```

The AI picks its color at random each game, and you play the other color.

### Entering moves

Squares are named by a column letter (`A`–`E`) followed by a row number (`0`–`4`):

```text
0: . . . . .
1: . b . . .      b is on B1
2: . . r . .      r is on C2
3: . . . . .
4: . . . . .
   A B C D E
```

- In the drop phase, enter one square, such as `C2`.
- In the move phase, enter the square to move **from**, then the square to move **to**.

Use capital letters, and do not submit an empty line. Press `Ctrl+C` to quit.

## How the AI works

All of the logic lives in the `TeekoPlayer` class in `game.py`.

| Method | What it does |
|---|---|
| `succ` | Lists every legal move and the board it produces. In the drop phase, these are placements on empty squares. In the move phase, these are one-square moves to adjacent empty squares. |
| `game_value` | Returns `1` if the AI has won, `-1` if the opponent has won, and `0` otherwise. |
| `heuristic_game_value` | Estimates who is ahead in a position that has no winner yet. |
| `search` / `max_value` | Runs depth-limited minimax with alpha-beta pruning. |
| `make_move` | Picks the move with the best search score. |

### Search

The AI looks three plies ahead: its own move, the opponent's reply, and its next move. Alpha-beta pruning skips branches that cannot change the result.

A win found deeper in the tree is worth slightly less than a win found sooner (`1 - 0.01 × depth`). Without this, the AI could treat a win now and a win later as equal and keep postponing the game. When several moves have the same score, the first one in a fixed order is chosen, so the AI always plays the same move in the same position.

### Heuristic

The board has 44 groups of four squares that can win: 10 rows, 10 columns, 8 diagonals, and 16 2×2 squares. Each group is scored as follows:

- **Only the AI's markers:** it adds `m²` to the AI's score, where `m` is the number of the AI's markers in the group.
- **Only the opponent's markers:** it adds `o²` to the opponent's score.
- **Both colors:** it is blocked and scores nothing.

Squaring the counts makes three markers in one group worth much more than three markers spread across different groups. The two totals are combined as:

```text
0.9 × (mine − theirs) / (mine + theirs + 1)
```

The result always lies strictly between −0.9 and 0.9, so a heuristic estimate can never outrank an actual win or loss.

## Results

Measured locally against an opponent that plays uniformly random legal moves:

| | Result |
|---|---|
| Games played | 100 (50 as black, 50 as red) |
| Record | 100 wins, 0 draws, 0 losses |
| Slowest single move | 0.59 s |
| First move on an empty board | 0.13 s |
