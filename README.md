# Go Game Implementation

A terminal-based Python implementation of the game Go on a 19x19 board.

## Requirements

- **Board**: 19x19 grid with coordinates A-S for columns and 1-19 for rows (A1 at bottom left)
- **Display**:
  - Labels appear on all 4 sides of the board
  - Star points at D4, J4, P4, D10, J10, P10, D16, J16, P16 appear as `*`
  - Other intersections appear as `+`
  - Single space between intersections
  - Black stones: `X`, White stones: `O`
- **Game Rules**:
  - **Groups**: Stones of same color connected orthogonally (up, down, left, right)
  - **Liberties**: Empty points orthogonally adjacent to a group
  - **Captures**: Move that reduces enemy group's liberties to 0 removes those stones
  - **Suicide Prevention**: Illegal to play move that reduces own group's liberties to 0 unless it's a capture
  - **Occupied Spots**: Cannot play on already occupied intersections
  - **Repetition**: Cannot play move that results in board state identical to any previous turn
- **Game End Conditions**:
  - Player resigns
  - Players pass turns consecutively
- **Features**:
  - Local gameplay only (no networking)
  - Track captures for each player
  - No scoring rules implemented
  - Enforce all illegal move prevention

## Installation & Usage

```bash
python go_game.py
```

## Controls

- Enter moves as column letter + row number (e.g., "A1", "J10")
- Type "pass" to pass your turn
- Type "resign" to resign the game
