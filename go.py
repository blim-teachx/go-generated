import copy
import sys

class GoBoard:
    def __init__(self, size=19):
        self.size = size
        self.board = [[None for _ in range(size)] for _ in range(size)]
        self.captures = {'X': 0, 'O': 0}  # 'X': number of 'O' stones captured by black, 'O': number of 'X' by white
        self.history = set()
        initial_state = self.serialize()
        self.history.add(initial_state)
        self.current_player = 'X'  # Black starts
        self.consecutive_passes = 0
        self.game_over = False
        self.winner = None

    def serialize(self):
        return tuple(tuple(row) for row in self.board)

    def directions(self):
        return [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def is_valid_pos(self, r, c):
        return 0 <= r < self.size and 0 <= c < self.size

    def is_star(self, r, c):
        star_rows = [3, 9, 15]  # corresponding to board rows for Go rows 16,10,4 from top
        star_cols = [3, 9, 15]  # D=3, J=9, P=15 0-based
        return r in star_rows and c in star_cols

    def get_display(self, r, c):
        stone = self.board[r][c]
        if stone is not None:
            return stone
        return '*' if self.is_star(r, c) else '+'

    def display(self):
        letters = [chr(ord('A') + i) for i in range(self.size)]
        print('   ' + ' '.join(letters))
        for pr in range(self.size):
            row_num = self.size - pr
            label = f"{row_num:2d}"
            print(label + ' ', end='')
            for c in range(self.size):
                ch = self.get_display(pr, c)
                print(ch + ' ', end='')
            print(f' {label}')
        print('   ' + ' '.join(letters))

    def get_group(self, start_r, start_c):
        color = self.board[start_r][start_c]
        if color is None:
            return set()
        group = set()
        stack = [(start_r, start_c)]
        while stack:
            rr, cc = stack.pop()
            if (rr, cc) in group:
                continue
            if not self.is_valid_pos(rr, cc) or self.board[rr][cc] != color:
                continue
            group.add((rr, cc))
            for dr, dc in self.directions():
                nr, nc = rr + dr, cc + dc
                stack.append((nr, nc))
        return group

    def get_liberties(self, group):
        liberties = set()
        for r, c in group:
            for dr, dc in self.directions():
                nr, nc = r + dr, c + dc
                if self.is_valid_pos(nr, nc) and self.board[nr][nc] is None:
                    liberties.add((nr, nc))
        return liberties

    def check_all_groups_have_lib(self, color):
        visited = set()
        for i in range(self.size):
            for j in range(self.size):
                pos = (i, j)
                if self.board[i][j] == color and pos not in visited:
                    group = self.get_group(i, j)
                    visited.update(group)
                    if len(self.get_liberties(group)) == 0:
                        return False
        return True

    def is_legal_move(self, r, c, color):
        if not self.is_valid_pos(r, c) or self.board[r][c] is not None:
            return False, "Position out of bounds or occupied"

        backup_board = [row[:] for row in self.board]

        # place stone temporarily
        self.board[r][c] = color

        # capture adjacent enemy groups
        opp = 'O' if color == 'X' else 'X'
        visited = set()
        for dr, dc in self.directions():
            nr, nc = r + dr, c + dc
            if self.is_valid_pos(nr, nc) and self.board[nr][nc] == opp and (nr, nc) not in visited:
                group = self.get_group(nr, nc)
                visited |= group
                libs = self.get_liberties(group)
                if len(libs) == 0:
                    for gr, gc in group:
                        self.board[gr][gc] = None

        # check all own groups have liberties
        has_all_libs = self.check_all_groups_have_lib(color)
        is_suicide = not has_all_libs

        # check repetition
        new_state = self.serialize()
        is_repetition = new_state in self.history

        # restore board
        self.board = backup_board

        if is_suicide:
            return False, "Suicide move"
        if is_repetition:
            return False, "Illegal repetition of previous board state"

        return True, ""

    def make_move(self, r, c, color):
        # Assumes move is legal
        self.board[r][c] = color
        opp = 'O' if color == 'X' else 'X'
        visited = set()
        captured_count = 0
        for dr, dc in self.directions():
            nr, nc = r + dr, c + dc
            if self.is_valid_pos(nr, nc) and self.board[nr][nc] == opp and (nr, nc) not in visited:
                group = self.get_group(nr, nc)
                visited.update(group)
                libs = self.get_liberties(group)
                if len(libs) == 0:
                    for gr, gc in group:
                        self.board[gr][gc] = None
                        captured_count += 1
        self.captures[color] += captured_count
        self.history.add(self.serialize())
        self.consecutive_passes = 0
        self.current_player = opp

    def make_pass(self):
        self.consecutive_passes += 1
        if self.consecutive_passes >= 2:
            self.game_over = True
            print("Two consecutive passes. Game ends.")
        self.current_player = 'O' if self.current_player == 'X' else 'X'

    def resign(self, color):
        self.game_over = True
        opp_color = 'O' if color == 'X' else 'X'
        opp_name = "White" if opp_color == 'O' else "Black"
        player_name = "Black" if color == 'X' else "White"
        print(f"{player_name} resigns. {opp_name} wins!")
        self.winner = opp_color


def parse_move(s):
    """Parse move string to (r, c) or 'pass', 'resign', or None if invalid."""
    s = s.strip().upper()
    if s == 'PASS':
        return 'pass'
    if s == 'RESIGN':
        return 'resign'
    if len(s) != 2 or not s[0].isalpha() or not s[1:].isdigit():
        return None
    col_char = s[0]
    try:
        row_num = int(s[1:])
    except ValueError:
        return None
    if not (1 <= row_num <= 19) or not ('A' <= col_char <= 'S'):
        return None
    c = ord(col_char) - ord('A')
    r_from_bottom = row_num - 1
    r = 18 - r_from_bottom  # r=0 top row19, r=18 bottom row1
    return (r, c)


if __name__ == "__main__":
    game = GoBoard()
    player_names = {'X': 'Black', 'O': 'White'}
    while not game.game_over:
        game.display()
        print(f"Captures - {player_names['X']}: {game.captures['X']}, {player_names['O']}: {game.captures['O']}")
        current = game.current_player
        print(f"{player_names[current]} to play. Moves: e.g. D4 (cols A-S, rows 1-19 bottom-up), pass, resign.")
        while True:
            try:
                move_str = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nGame interrupted.")
                sys.exit(0)
            parsed = parse_move(move_str)
            if parsed == 'pass':
                game.make_pass()
                print("Passed.")
                break
            elif parsed == 'resign':
                game.resign(current)
                break
            elif parsed is None:
                print("Invalid input. Format: letter-number (A1-S19), pass, resign.")
                continue
            else:
                r, c = parsed
                legal, msg = game.is_legal_move(r, c, current)
                if legal:
                    game.make_move(r, c, current)
                    col_char = chr(ord('A') + c)
                    row_num = 19 - r  # since r=0 row19, r=18 row1 -> 19-18=1
                    print(f"Played at {col_char}{row_num}.")
                    break
                else:
                    print(f"Illegal move: {msg}")
    game.display()
    print("Game over.")
    if game.winner:
        print(f"Winner: {player_names[game.winner]} by resignation.")
    else:
        print("Game ended by two consecutive passes.")

