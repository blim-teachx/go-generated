#!/usr/bin/env python3
"""
Go Game Implementation - Terminal-based 19x19 board
"""

class GoGame:
    def __init__(self):
        # Board is 19x19, using 0 for empty, 1 for black, 2 for white
        self.board = [[0 for _ in range(19)] for _ in range(19)]
        self.current_player = 1  # 1 = black (X), 2 = white (O)
        self.captures = {1: 0, 2: 0}  # Track captures for each player
        self.history = []  # Store board states for ko rule
        self.consecutive_passes = 0
        self.game_over = False

        # Star points (0-indexed coordinates)
        self.star_points = {
            (3, 3), (9, 3), (15, 3),    # D4, J4, P4
            (3, 9), (9, 9), (15, 9),    # D10, J10, P10
            (3, 15), (9, 15), (15, 15)  # D16, J16, P16
        }

    def is_star_point(self, row, col):
        """Check if a position is a star point"""
        return (row, col) in self.star_points

    def coord_to_indices(self, coord):
        """
        Convert coordinate like 'A1' to (row, col) indices
        A1 is bottom-left, so row 0, col 0
        """
        if len(coord) < 2:
            return None

        col_letter = coord[0].upper()
        row_str = coord[1:]

        try:
            row_num = int(row_str) - 1  # Convert to 0-based
            col_num = ord(col_letter) - ord('A')  # A=0, B=1, etc.
        except ValueError:
            return None

        # Validate ranges
        if not (0 <= row_num <= 18) or not (0 <= col_num <= 18):
            return None

        return row_num, col_num

    def indices_to_coord(self, row, col):
        """Convert (row, col) indices back to coordinate like 'A1'"""
        col_letter = chr(ord('A') + col)
        row_num = row + 1
        return f"{col_letter}{row_num}"

    def display_board(self):
        """Display the board with labels on all 4 sides"""
        print("\n" + " " * 4, end="")  # Space for row labels

        # Top column labels (A-S)
        for col in range(19):
            col_letter = chr(ord('A') + col)
            print(f"{col_letter} ", end="")
        print()

        # Top border
        print(" " * 3 + "+" + "---+" * 19)

        # Board rows (printed from top to bottom, so reverse row order)
        for display_row in range(18, -1, -1):
            # Left row label
            row_label = str(display_row + 1).rjust(2) + " "
            print(row_label + "|", end="")

            # Board intersections
            for col in range(19):
                stone = self.board[display_row][col]
                if stone == 1:  # Black
                    symbol = "X"
                elif stone == 2:  # White
                    symbol = "O"
                else:  # Empty
                    if self.is_star_point(display_row, col):
                        symbol = "*"
                    else:
                        symbol = "+"
                print(f" {symbol} |", end="")
            print(f" {display_row + 1}")

        # Bottom border
        print(" " * 3 + "+" + "---+" * 19)

        # Bottom column labels (A-S)
        print(" " * 4, end="")
        for col in range(19):
            col_letter = chr(ord('A') + col)
            print(f"{col_letter} ", end="")
        print()

        # Display captures
        print(f"\nBlack (X) captures: {self.captures[1]}")
        print(f"White (O) captures: {self.captures[2]}")
        print(f"Current player: {'Black (X)' if self.current_player == 1 else 'White (O)'}")

    def get_adjacent_positions(self, row, col):
        """Get orthogonally adjacent positions (up, down, left, right)"""
        positions = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < 19 and 0 <= new_col < 19:
                positions.append((new_row, new_col))
        return positions

    def find_group(self, row, col, visited=None):
        """
        Find all stones in the same group (connected orthogonally)
        Returns set of (row, col) positions in the group
        """
        if visited is None:
            visited = set()

        stone_color = self.board[row][col]
        if stone_color == 0 or (row, col) in visited:
            return set()

        group = set()
        stack = [(row, col)]

        while stack:
            current_row, current_col = stack.pop()
            if (current_row, current_col) in visited:
                continue

            visited.add((current_row, current_col))
            group.add((current_row, current_col))

            # Check adjacent positions
            for adj_row, adj_col in self.get_adjacent_positions(current_row, current_col):
                if (self.board[adj_row][adj_col] == stone_color and
                    (adj_row, adj_col) not in visited):
                    stack.append((adj_row, adj_col))

        return group

    def get_group_liberties(self, group):
        """Get all liberties (empty adjacent positions) for a group"""
        liberties = set()
        for row, col in group:
            for adj_row, adj_col in self.get_adjacent_positions(row, col):
                if self.board[adj_row][adj_col] == 0:
                    liberties.add((adj_row, adj_col))
        return liberties

    def would_be_suicide(self, row, col, player):
        """
        Check if placing a stone at (row, col) would be suicide
        Suicide is when the move reduces own group liberties to 0
        unless it captures enemy stones
        """
        # Temporarily place the stone
        original_stone = self.board[row][col]
        self.board[row][col] = player

        # Find the group this stone belongs to
        group = self.find_group(row, col)

        # Check if this group has liberties
        liberties = self.get_group_liberties(group)

        # Check if this move captures enemy stones
        captures_enemy = False
        for adj_row, adj_col in self.get_adjacent_positions(row, col):
            adj_stone = self.board[adj_row][adj_col]
            if adj_stone != 0 and adj_stone != player:
                # Check if this enemy group would be captured
                enemy_group = self.find_group(adj_row, adj_col)
                enemy_liberties = self.get_group_liberties(enemy_group)
                if len(enemy_liberties) == 1 and (row, col) in enemy_liberties:
                    captures_enemy = True
                    break

        # Restore the board
        self.board[row][col] = original_stone

        # Suicide if no liberties and not capturing enemy
        return len(liberties) == 0 and not captures_enemy

    def get_captured_groups(self, row, col, player):
        """Get groups that would be captured by placing at (row, col)"""
        captured_groups = []

        # Temporarily place the stone
        original_stone = self.board[row][col]
        self.board[row][col] = player

        # Check adjacent enemy groups
        for adj_row, adj_col in self.get_adjacent_positions(row, col):
            adj_stone = self.board[adj_row][adj_col]
            if adj_stone != 0 and adj_stone != player:
                enemy_group = self.find_group(adj_row, adj_col)
                enemy_liberties = self.get_group_liberties(enemy_group)
                if len(enemy_liberties) == 0:
                    captured_groups.append(enemy_group)

        # Restore the board
        self.board[row][col] = original_stone

        return captured_groups

    def is_ko_violation(self, row, col, player):
        """Check if the move would violate the ko rule (repetition)"""
        # Temporarily place the stone and capture
        original_stone = self.board[row][col]
        self.board[row][col] = player

        # Capture enemy stones
        captured_groups = self.get_captured_groups(row, col, player)
        for group in captured_groups:
            for cap_row, cap_col in group:
                self.board[cap_row][cap_col] = 0

        # Get board state as tuple for comparison
        board_state = tuple(tuple(row) for row in self.board)

        # Restore the board
        self.board[row][col] = original_stone
        for group in captured_groups:
            enemy_color = 3 - player  # Opposite color
            for cap_row, cap_col in group:
                self.board[cap_row][cap_col] = enemy_color

        # Check if this state has occurred before
        return board_state in self.history

    def make_move(self, coord):
        """Make a move at the given coordinate. Returns success, message"""
        if self.game_over:
            return False, "Game is already over"

        if coord.lower() == 'pass':
            self.consecutive_passes += 1
            if self.consecutive_passes >= 2:
                self.game_over = True
                return True, "Game ended by consecutive passes"
            self.current_player = 3 - self.current_player  # Switch player
            self.history.append(tuple(tuple(row) for row in self.board))  # Add to history
            return True, "Passed"

        if coord.lower() == 'resign':
            winner = "White" if self.current_player == 1 else "Black"
            self.game_over = True
            return True, f"Game ended by resignation. {winner} wins!"

        # Parse coordinate
        indices = self.coord_to_indices(coord)
        if indices is None:
            return False, "Invalid coordinate format. Use A1-S19 or 'pass' or 'resign'"

        row, col = indices

        # Check if position is occupied
        if self.board[row][col] != 0:
            return False, "Position is already occupied"

        # Check for suicide
        if self.would_be_suicide(row, col, self.current_player):
            return False, "Suicide move is not allowed"

        # Check for ko violation
        if self.is_ko_violation(row, col, self.current_player):
            return False, "Move violates ko rule (repetition)"

        # Make the move
        self.board[row][col] = self.current_player

        # Capture enemy stones
        captured_groups = self.get_captured_groups(row, col, self.current_player)
        capture_count = 0
        for group in captured_groups:
            capture_count += len(group)
            for cap_row, cap_col in group:
                self.board[cap_row][cap_col] = 0

        self.captures[self.current_player] += capture_count

        # Reset consecutive passes
        self.consecutive_passes = 0

        # Add board state to history for ko rule
        self.history.append(tuple(tuple(row) for row in self.board))

        # Switch player
        self.current_player = 3 - self.current_player

        return True, f"Moved to {coord}{' (captured {capture_count} stones)' if capture_count > 0 else ''}"

    def play_game(self):
        """Main game loop"""
        print("Welcome to Go!")
        print("Enter moves as coordinates (A1-S19), 'pass', or 'resign'")
        print("A1 is bottom-left, S19 is top-right")

        while not self.game_over:
            self.display_board()
            move = input(f"\n{'Black (X)' if self.current_player == 1 else 'White (O)'}'s move: ").strip()

            success, message = self.make_move(move)
            if not success:
                print("Invalid move.")
            else:
                print(message)

        print("\nGame Over!")
        self.display_board()


def main():
    game = GoGame()
    game.play_game()


if __name__ == "__main__":
    main()
