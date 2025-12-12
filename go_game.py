import copy
import sys

class GoBoard:
    def __init__(self):
        self.board = [[0 for _ in range(19)] for _ in range(19)]  # row 0 = row 1 (bottom), col 0 = A (left)
        self.stars = {(3,3), (9,3), (15,3), (3,9), (9,9), (15,9), (3,15), (9,15), (15,15)}
        self.history = set()
        self.black_captures = 0
        self.white_captures = 0
        self.current_player = 1  # 1 Black 'X', 2 White 'O'
        self.consecutive_passes = 0

    def print_board(self):
        col_labels = ' '.join(chr(65 + c) for c in range(19))
        print('   ' + col_labels)
        for row_idx in range(18, -1, -1):
            row_num = row_idx + 1
            board_line = []
            for col_idx in range(19):
                if self.board[row_idx][col_idx] == 0:
                    ch = '*' if (col_idx, row_idx) in self.stars else '+'
                elif self.board[row_idx][col_idx] == 1:
                    ch = 'X'
                else:
                    ch = 'O'
                board_line.append(ch)
            line = ' '.join(board_line)
            print(f"{row_num:2d} {line} {row_num:2d}")
        print('   ' + col_labels)

    def find_group(self, board, r, c, color):
        if board[r][c] != color:
            return []
        group = []
        visited = set()
        stack = [(r, c)]
        while stack:
            x, y = stack.pop()
            if (x, y) in visited:
                continue
            visited.add((x, y))
            group.append((x, y))
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < 19 and 0 <= ny < 19 and board[nx][ny] == color and (nx, ny) not in visited:
                    stack.append((nx, ny))
        return group

    def get_liberties(self, group, board):
        libs = set()
        for x, y in group:
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < 19 and 0 <= ny < 19 and board[nx][ny] == 0:
                    libs.add((nx, ny))
        return libs

    def is_valid_move(self, row_idx, col_idx):
        if not (0 <= row_idx < 19 and 0 <= col_idx < 19):
            return False
        if self.board[row_idx][col_idx] != 0:
            return False
        temp_board = copy.deepcopy(self.board)
        temp_board[row_idx][col_idx] = self.current_player
        opponent = 3 - self.current_player
        captured_any = False
        deltas = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        captured_groups = []
        for dr, dc in deltas:
            nr, nc = row_idx + dr, col_idx + dc
            if 0 <= nr < 19 and 0 <= nc < 19 and temp_board[nr][nc] == opponent:
                group = self.find_group(temp_board, nr, nc, opponent)
                libs = self.get_liberties(group, temp_board)
                if len(libs) == 0:
                    captured_groups.append(group)
                    captured_any = True
        for group in captured_groups:
            for gr, gc in group:
                temp_board[gr][gc] = 0
        own_group = self.find_group(temp_board, row_idx, col_idx, self.current_player)
        own_libs = self.get_liberties(own_group, temp_board)
        if len(own_libs) == 0 and not captured_any:
            return False
        state = tuple(tuple(row) for row in temp_board)
        if state in self.history:
            return False
        return True

    def make_move(self, row_idx, col_idx):
        if not self.is_valid_move(row_idx, col_idx):
            return False
        temp_board = copy.deepcopy(self.board)
        temp_board[row_idx][col_idx] = self.current_player
        opponent = 3 - self.current_player
        total_captured = 0
        deltas = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        captured_groups = []
        for dr, dc in deltas:
            nr, nc = row_idx + dr, col_idx + dc
            if 0 <= nr < 19 and 0 <= nc < 19 and temp_board[nr][nc] == opponent:
                group = self.find_group(temp_board, nr, nc, opponent)
                libs = self.get_liberties(group, temp_board)
                if len(libs) == 0:
                    captured_groups.append(group)
        for group in captured_groups:
            for gr, gc in group:
                temp_board[gr][gc] = 0
            total_captured += len(group)
        if self.current_player == 1:
            self.black_captures += total_captured
        else:
            self.white_captures += total_captured
        self.board = temp_board
        state = tuple(tuple(row) for row in self.board)
        self.history.add(state)
        self.current_player = 3 - self.current_player
        self.consecutive_passes = 0
        return True

if __name__ == "__main__":
    game = GoBoard()
    while True:
        game.print_board()
        player_name = "Black" if game.current_player == 1 else "White"
        print(f"{player_name}'s turn.")
        print(f"Black captures: {game.black_captures}, White captures: {game.white_captures}")
        move_input = input("Enter move (e.g. A1, pass, resign): ").strip().upper()
        if move_input == "RESIGN":
            print(f"{player_name} resigns.")
            print("Game over.")
            break
        elif move_input == "PASS":
            game.consecutive_passes += 1
            print(f"{player_name} passes.")
            if game.consecutive_passes >= 2:
                print("Two consecutive passes. Game over.")
                break
            game.current_player = 3 - game.current_player
            continue
        else:
            try:
                if len(move_input) < 2:
                    raise ValueError
                col_letter = move_input[0]
                row_str = move_input[1:]
                row_num = int(row_str)
                col_idx = ord(col_letter) - ord('A')
                row_idx = row_num - 1
                if not (1 <= row_num <= 19) or col_idx < 0 or col_idx > 18 or not col_letter.isalpha():
                    print("Invalid coordinates.")
                    continue
                if game.make_move(row_idx, col_idx):
                    print(f"Move at {col_letter}{row_num} accepted.")
                else:
                    print("Illegal move.")
                    continue
            except (ValueError, IndexError):
                print("Invalid input. Use format like A1 or pass/resign.")
                continue
