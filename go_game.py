#!/usr/bin/env python3
"""
Terminal-based Go game implementation for 19x19 board.
"""

import copy
from typing import List, Tuple, Set, Optional


class GoGame:
    """A terminal-based Go game implementation."""

    BOARD_SIZE = 19
    EMPTY = 0
    BLACK = 1
    WHITE = 2

    # Star points (0-indexed)
    STAR_POINTS = {
        (3, 3), (9, 3), (15, 3),  # D4, J4, P4
        (3, 9), (9, 9), (15, 9),  # D10, J10, P10
        (3, 15), (9, 15), (15, 15)  # D16, J16, P16
    }

    def __init__(self):
        self.board = [[self.EMPTY for _ in range(self.BOARD_SIZE)] for _ in range(self.BOARD_SIZE)]
        self.current_player = self.BLACK
        self.captures = {self.BLACK: 0, self.WHITE: 0}
        self.move_history = []
        self.board_history = []
        self.consecutive_passes = 0
        self.game_over = False

    def get_stone_char(self, stone: int) -> str:
        """Get the character representation of a stone."""
        if stone == self.BLACK:
            return 'X'
        elif stone == self.WHITE:
            return 'O'
        else:
            return ' '

    def get_intersection_char(self, row: int, col: int) -> str:
        """Get the character for board intersections."""
        if (row, col) in self.STAR_POINTS:
            return '*'
        else:
            return '+'

    def coord_to_algebraic(self, row: int, col: int) -> str:
        """Convert coordinates to algebraic notation (A1, B2, etc.)."""
        return f"{chr(65 + col)}{row + 1}"

    def algebraic_to_coord(self, move: str) -> Optional[Tuple[int, int]]:
        """Convert algebraic notation to coordinates."""
        if len(move) < 2:
            return None

        col_char = move[0].upper()
        if not ('A' <= col_char <= 'S'):
            return None

        try:
            row = int(move[1:]) - 1
        except ValueError:
            return None

        col = ord(col_char) - ord('A')

        if 0 <= row < self.BOARD_SIZE and 0 <= col < self.BOARD_SIZE:
            return (row, col)
        return None

    def display_board(self):
        """Display the current board state."""
        print("\n   " + " ".join(f"{chr(65 + i):>2}" for i in range(self.BOARD_SIZE)))

        # Top border
        print("  +" + "-" * (self.BOARD_SIZE * 3 - 1) + "+")

        for row in range(self.BOARD_SIZE - 1, -1, -1):  # Print from top to bottom
            row_str = f"{row + 1:2d}|"
            for col in range(self.BOARD_SIZE):
                stone = self.board[row][col]
                if stone != self.EMPTY:
                    row_str += f" {self.get_stone_char(stone)} "
                else:
                    row_str += f" {self.get_intersection_char(row, col)} "
            row_str += "|"
            print(row_str)

        # Bottom border
        print("  +" + "-" * (self.BOARD_SIZE * 3 - 1) + "+")
        print("   " + " ".join(f"{chr(65 + i):>2}" for i in range(self.BOARD_SIZE)))

        # Display game info
        print(f"\nBlack (X) captures: {self.captures[self.BLACK]}")
        print(f"White (O) captures: {self.captures[self.WHITE]}")
        print(f"Current player: {'Black (X)' if self.current_player == self.BLACK else 'White (O)'}")
        if self.consecutive_passes > 0:
            print(f"Consecutive passes: {self.consecutive_passes}")

    def get_neighbors(self, row: int, col: int) -> List[Tuple[int, int]]:
        """Get orthogonal neighbors of a position."""
        neighbors = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = row + dr, col + dc
            if 0 <= nr < self.BOARD_SIZE and 0 <= nc < self.BOARD_SIZE:
                neighbors.append((nr, nc))
        return neighbors

    def find_group(self, row: int, col: int) -> Set[Tuple[int, int]]:
        """Find all stones in the same group as the given position."""
        if self.board[row][col] == self.EMPTY:
            return set()

        color = self.board[row][col]
        group = set()
        visited = set()
        to_visit = [(row, col)]

        while to_visit:
            r, c = to_visit.pop()
            if (r, c) in visited:
                continue
            visited.add((r, c))

            if self.board[r][c] == color:
                group.add((r, c))
                to_visit.extend(self.get_neighbors(r, c))

        return group

    def count_liberties(self, group: Set[Tuple[int, int]]) -> int:
        """Count liberties of a group."""
        liberties = set()
        for r, c in group:
            for nr, nc in self.get_neighbors(r, c):
                if self.board[nr][nc] == self.EMPTY:
                    liberties.add((nr, nc))
        return len(liberties)

    def would_be_captured(self, row: int, col: int, color: int) -> bool:
        """Check if placing a stone would capture the opponent's stones."""
        # Temporarily place the stone
        original = self.board[row][col]
        self.board[row][col] = color

        captured_groups = []
        opponent = self.BLACK if color == self.WHITE else self.WHITE

        # Check all opponent groups adjacent to the new stone
        checked_groups = set()
        for nr, nc in self.get_neighbors(row, col):
            if self.board[nr][nc] == opponent and (nr, nc) not in checked_groups:
                group = self.find_group(nr, nc)
                checked_groups.update(group)
                if self.count_liberties(group) == 0:
                    captured_groups.append(group)

        # Restore the original state
        self.board[row][col] = original

        return len(captured_groups) > 0

    def is_valid_move(self, row: int, col: int) -> bool:
        """Check if a move is valid."""
        if not (0 <= row < self.BOARD_SIZE and 0 <= col < self.BOARD_SIZE):
            return False

        if self.board[row][col] != self.EMPTY:
            return False

        # Temporarily place the stone
        self.board[row][col] = self.current_player

        # Check for suicide
        own_group = self.find_group(row, col)
        own_liberties = self.count_liberties(own_group)

        # Check if this move captures enemy stones
        captures_enemy = self.would_be_captured(row, col, self.current_player)

        # Remove the temporary stone
        self.board[row][col] = self.EMPTY

        # Suicide is only illegal if it doesn't capture
        if own_liberties == 0 and not captures_enemy:
            return False

        # Check for repetition
        temp_board = copy.deepcopy(self.board)
        temp_board[row][col] = self.current_player

        # Simulate captures
        captured_stones = self.simulate_captures(row, col, self.current_player)

        # Apply captures to temp board
        for r, c in captured_stones:
            temp_board[r][c] = self.EMPTY

        # Check if this board state has occurred before
        for previous_board in self.board_history:
            if temp_board == previous_board:
                return False

        return True

    def simulate_captures(self, row: int, col: int, color: int) -> Set[Tuple[int, int]]:
        """Simulate captures that would occur after placing a stone."""
        captured = set()
        opponent = self.BLACK if color == self.WHITE else self.WHITE

        # Check all opponent stones on the board for capture
        checked_groups = set()
        for r in range(self.BOARD_SIZE):
            for c in range(self.BOARD_SIZE):
                if self.board[r][c] == opponent and (r, c) not in checked_groups:
                    group = self.find_group(r, c)
                    checked_groups.update(group)
                    if self.count_liberties(group) == 0:
                        captured.update(group)

        return captured

    def make_move(self, row: int, col: int) -> bool:
        """Make a move on the board."""
        if not self.is_valid_move(row, col):
            return False

        # Place the stone
        self.board[row][col] = self.current_player

        # Perform captures
        captured_stones = self.simulate_captures(row, col, self.current_player)
        for r, c in captured_stones:
            self.board[r][c] = self.EMPTY
            self.captures[self.current_player] += 1

        # Save board state for repetition checking
        self.board_history.append(copy.deepcopy(self.board))
        self.move_history.append((row, col, self.current_player))

        # Switch players and reset consecutive passes
        self.current_player = self.WHITE if self.current_player == self.BLACK else self.BLACK
        self.consecutive_passes = 0

        return True

    def pass_turn(self):
        """Pass the current player's turn."""
        self.consecutive_passes += 1
        self.current_player = self.WHITE if self.current_player == self.BLACK else self.BLACK

        # Save board state (unchanged)
        self.board_history.append(copy.deepcopy(self.board))
        self.move_history.append(('pass', self.current_player))

        if self.consecutive_passes >= 2:
            self.game_over = True

    def resign(self):
        """Current player resigns."""
        self.game_over = True
        winner = "White" if self.current_player == self.BLACK else "Black"
        print(f"\n{self.current_player_name()} resigns. {winner} wins!")

    def current_player_name(self) -> str:
        """Get the name of the current player."""
        return "Black" if self.current_player == self.BLACK else "White"

    def play(self):
        """Main game loop."""
        print("Welcome to Go!")
        print("Enter moves in algebraic notation (e.g., A1, B2, etc.)")
        print("Type 'pass' to pass your turn, 'resign' to resign, 'quit' to quit")

        while not self.game_over:
            self.display_board()

            try:
                move = input(f"\n{self.current_player_name()}'s move: ").strip().lower()

                if move == 'quit':
                    print("Game quit.")
                    break
                elif move == 'resign':
                    self.resign()
                    break
                elif move == 'pass':
                    self.pass_turn()
                    if self.consecutive_passes >= 2:
                        print("\nBoth players passed. Game over!")
                        print(f"Final score - Black captures: {self.captures[self.BLACK]}, White captures: {self.captures[self.WHITE]}")
                    continue
                else:
                    coords = self.algebraic_to_coord(move.upper())
                    if coords is None:
                        print("Invalid move format. Use A1-S19 or 'pass'/'resign'/'quit'")
                        continue

                    row, col = coords
                    if not self.make_move(row, col):
                        print("Invalid move!")
                        continue

            except KeyboardInterrupt:
                print("\nGame interrupted.")
                break
            except EOFError:
                print("\nGame ended.")
                break

        if not self.game_over:
            print("\nGame ended.")


if __name__ == "__main__":
    game = GoGame()
    game.play()
