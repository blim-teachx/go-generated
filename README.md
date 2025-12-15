# Terminal Go Game

A terminal-based implementation of the game Go on a 19x19 board.

## Features

- 19x19 Go board with proper star point markings
- Full Go rules implementation:
  - Stone placement and capture
  - Suicide prevention
  - Repetition prevention
  - Pass and resign options
- Clean terminal display with coordinate labels
- Local two-player gameplay

## How to Play

1. Run the game: `python3 go_game.py`
2. Enter moves using algebraic notation (e.g., A1, B2, S19)
3. Type `pass` to pass your turn
4. Type `resign` to resign the game
5. Type `quit` to exit

## Board Layout

- Rows are numbered 1-19 (bottom to top)
- Columns are labeled A-S
- Star points (*) mark traditional Go starting positions
- Regular intersections use + symbols
- Black stones are X, white stones are O

## Game Rules Implemented

- **Captures**: Stones are removed when they have no liberties
- **Suicide Prevention**: Moves that would suicide your own stones are illegal
- **Repetition Prevention**: Board states cannot repeat previous positions
- **Game End**: Game ends when both players pass consecutively or one resigns

## Files

- `go_game.py` - Main game implementation
- `test_go.py` - Basic tests for core functionality
