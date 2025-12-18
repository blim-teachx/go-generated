# go-generated

## Go Game Implementation Requirements

Create a Python terminal-based app that implements the game Go on a 19x19 board.

### Features
- Local only (no networking)
- No scoring rules implemented
- Enforce captures and track them
- Prevent illegal moves

### Board Layout
- 19x19 grid
- Rows numbered 1-19 (bottom to top)
- Columns labeled A-S (left to right)
- A1 at bottom left
- Labels appear on all 4 sides
- Star points at: D4, J4, P4, D10, J10, P10, D16, J16, P16
- Display: `*` for star points, `+` for intersections, `O` for white stones, `X` for black stones
- Single space between grid points

### Game Rules
- **Groups**: Stones of same color connected orthogonally (up/down/left/right)
- **Liberties**: Empty points orthogonally adjacent to a group
- **Captures**: Moves that reduce enemy group liberties to 0 capture those stones
- **Suicide**: Moves that reduce own group liberties to 0 are illegal unless they capture (then valid)
- **Occupied spots**: Cannot place stone on occupied intersection
- **Repetition**: Moves that result in board state identical to any previous turn are illegal (ko rule)

### Game End Conditions
- Player resigns
- Players pass turns consecutively

### Implementation Notes
- Track captures for both players
- Validate all moves before execution
- Display current captures during game
