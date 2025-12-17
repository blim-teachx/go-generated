#!/usr/bin/env python3
"""
Terminal-based Go game implementation for 19x19 board.
"""

import copy
from typing import List, Tuple, Set, Optional, Dict


class StoneGroup:
    """Represents a group of connected stones of the same color."""

    def __init__(self, color: str, stones: Set[Tuple[int, int]]):
        self.color = color  # 'B' for black, 'W' for white
        self.stones = stones.copy()
        self.liberties: Set[Tuple[int, int]] = set()

    def update_liberties(self, board: List[List[str]]) -> None:
        """Update the liberties of this group based on the current board state."""
        self.liberties.clear()
        board_size = len(board)

        for stone_x, stone_y in self.stones:
            # Check all four directions for liberties
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                adj_x, adj_y = stone_x + dx, stone_y + dy
                if (0 <= adj_x < board_size and 0 <= adj_y < board_size and
                    board[adj_x][adj_y] == '.'):
                    self.liberties.add((adj_x, adj_y))

    def has_liberties(self) -> bool:
        """Check if this group has any liberties."""
        return len(self.liberties) > 0


class GoGame:
    """Main Go game class handling game logic and display."""

    BOARD_SIZE = 19

    # Star points coordinates (0-indexed from top-left)
    STAR_POINTS = {
        (3, 3), (9, 3), (15, 3),    # D4, J4, P4 (note: rows are reversed)
        (3, 9), (9, 9), (15, 9),    # D10, J10, P10
        (3, 15), (9, 15), (15, 15)  # D16, J16, P16
    }

    def __init__(self):
        self.board = [['.' for _ in range(self.BOARD_SIZE)] for _ in range(self.BOARD_SIZE)]
        self.current_player = 'B'  # Black goes first
        self.captures = {'B': 0, 'W': 0}
        self.move_history: List[str] = []  # Store board states as strings for repetition detection
        self.consecutive_passes = 0
        self.game_over = False
        self.winner = None

    def coord_to_indices(self, coord: str) -> Tuple[int, int]:
        """Convert coordinate like 'A1' to board indices (row, col)."""
        if len(coord) < 2:
            raise ValueError("Invalid coordinate format")

        col_letter = coord[0].upper()
        row_str = coord[1:]

        if not col_letter.isalpha() or not row_str.isdigit():
            raise ValueError("Invalid coordinate format")

        col = ord(col_letter) - ord('A')
        row = int(row_str) - 1

        # Reverse row because A1 is at bottom-left but board[0][0] is top-left
        row = self.BOARD_SIZE - 1 - row

        if not (0 <= col < self.BOARD_SIZE and 0 <= row < self.BOARD_SIZE):
            raise ValueError("Coordinate out of bounds")

        return row, col

    def indices_to_coord(self, row: int, col: int) -> str:
        """Convert board indices to coordinate like 'A1'."""
        # Reverse row back because board[0][0] is top-left but A1 is bottom-left
        display_row = self.BOARD_SIZE - 1 - row
        col_letter = chr(ord('A') + col)
        return f"{col_letter}{display_row + 1}"

    def get_groups(self) -> List[StoneGroup]:
        """Find all stone groups on the board."""
        visited = set()
        groups = []

        for i in range(self.BOARD_SIZE):
            for j in range(self.BOARD_SIZE):
                if self.board[i][j] != '.' and (i, j) not in visited:
                    # Start a new group
                    color = self.board[i][j]
                    group_stones = set()
                    stack = [(i, j)]

                    while stack:
                        x, y = stack.pop()
                        if (x, y) in visited:
                            continue
                        visited.add((x, y))
                        if self.board[x][y] == color:
                            group_stones.add((x, y))
                            # Add adjacent stones of same color
                            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                                adj_x, adj_y = x + dx, y + dy
                                if (0 <= adj_x < self.BOARD_SIZE and
                                    0 <= adj_y < self.BOARD_SIZE and
                                    (adj_x, adj_y) not in visited and
                                    self.board[adj_x][adj_y] == color):
                                    stack.append((adj_x, adj_y))

                    group = StoneGroup(color, group_stones)
                    group.update_liberties(self.board)
                    groups.append(group)

        return groups

    def is_valid_move(self, row: int, col: int) -> bool:
        """Check if a move is valid."""
        # Check if position is empty
        if self.board[row][col] != '.':
            return False
        # Temporarily place the stone to evaluate the move
        self.board[row][col] = self.current_player

        # Get all groups after the move
        groups = self.get_groups()

        # Separate player and opponent groups
        player_groups = [g for g in groups if g.color == self.current_player]
        opponent_groups = [g for g in groups if g.color != self.current_player]

        # Determine if player's stones have liberties
        player_has_liberties = any(g.has_liberties() for g in player_groups)

        # Determine captured opponent stones (groups without liberties)
        captured_positions: Set[Tuple[int, int]] = set()
        for g in opponent_groups:
            if not g.has_liberties():
                captured_positions.update(g.stones)

        # Build the prospective board state after the move (including captures)
        # Note: the temporary stone is already on the board; we only clear captured stones.
        prospective_rows = []
        for i in range(self.BOARD_SIZE):
            row_chars = []
            for j in range(self.BOARD_SIZE):
                if (i, j) in captured_positions:
                    row_chars.append('.')
                else:
                    row_chars.append(self.board[i][j])
            prospective_rows.append(''.join(row_chars))
        prospective_state = '\n'.join(prospective_rows)

        # Revert the temporary placement
        self.board[row][col] = '.'

        # Suicide is illegal unless it captures
        if not player_has_liberties and not captured_positions:
            return False

        # Ko / Superko: compare the prospective post-move state with history
        if prospective_state in self.move_history:
            return False

        return True

    def make_move(self, row: int, col: int) -> List[Tuple[int, int]]:
        """Make a move and return captured stones."""
        if not self.is_valid_move(row, col):
            raise ValueError("Invalid move")

        # Place the stone
        self.board[row][col] = self.current_player

        # Find groups and remove captured ones
        groups = self.get_groups()
        captured_stones = []

        for group in groups:
            if not group.has_liberties():
                # Remove the stones
                for stone_x, stone_y in group.stones:
                    self.board[stone_x][stone_y] = '.'
                    captured_stones.append((stone_x, stone_y))
                # Update captures count
                if group.color != self.current_player:
                    self.captures[self.current_player] += len(group.stones)

        # Record board state for repetition detection
        self.move_history.append(self.get_board_state())

        # Switch player
        self.current_player = 'W' if self.current_player == 'B' else 'B'

        return captured_stones

    def pass_turn(self) -> None:
        """Player passes their turn."""
        self.consecutive_passes += 1
        self.current_player = 'W' if self.current_player == 'B' else 'B'
        self.move_history.append(self.get_board_state())  # Record pass as board state

        if self.consecutive_passes >= 2:
            self.game_over = True

    def resign(self) -> None:
        """Current player resigns."""
        self.game_over = True
        self.winner = 'W' if self.current_player == 'B' else 'B'

    def get_board_state(self) -> str:
        """Get string representation of current board state."""
        return '\n'.join(''.join(row) for row in self.board)

    def display_board(self) -> None:
        """Display the board with coordinates."""
        print("\n   " + " ".join(f"{chr(65+i):>2}" for i in range(self.BOARD_SIZE)))

        for i in range(self.BOARD_SIZE):
            # Row number (reversed for display)
            row_num = self.BOARD_SIZE - i
            print(f"{row_num:>2} ", end="")

            for j in range(self.BOARD_SIZE):
                if self.board[i][j] == 'B':
                    print(" X", end="")
                elif self.board[i][j] == 'W':
                    print(" O", end="")
                elif (i, j) in self.STAR_POINTS:
                    print(" *", end="")
                else:
                    print(" +", end="")
            print(f" {row_num:>2}")

        print("   " + " ".join(f"{chr(65+i):>2}" for i in range(self.BOARD_SIZE)))
        print(f"\nBlack captures: {self.captures['B']}  White captures: {self.captures['W']}")


def main():
    """Main game loop."""
    game = GoGame()

    print("Welcome to Go!")
    print("Enter moves as column letter + row number (e.g., A1, J10)")
    print("Type 'pass' to pass your turn, 'resign' to resign")

    while not game.game_over:
        game.display_board()

        player_name = "Black" if game.current_player == 'B' else "White"
        print(f"\n{player_name}'s turn ({game.current_player}): ", end="")

        try:
            move = input().strip().lower()

            if move == 'pass':
                game.pass_turn()
                print(f"{player_name} passes.")
                if game.consecutive_passes >= 2:
                    print("Both players passed. Game over!")
                    break
            elif move == 'resign':
                game.resign()
                winner_name = "White" if game.winner == 'W' else "Black"
                print(f"{player_name} resigns. {winner_name} wins!")
                break
            else:
                row, col = game.coord_to_indices(move.upper())
                captured = game.make_move(row, col)
                if captured:
                    print(f"{player_name} captured {len(captured)} stone(s)!")
                else:
                    print(f"{player_name} plays at {move.upper()}.")

        except ValueError as e:
            print(f"Invalid move: {e}")
        except KeyboardInterrupt:
            print("\nGame interrupted.")
            break

    if game.game_over and not game.winner:
        print("Game ended by mutual passing.")
        print("Final captures - Black:", game.captures['B'], "White:", game.captures['W'])


if __name__ == "__main__":
    main()
