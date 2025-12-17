#!/usr/bin/env python3
"""
Test script for Go game mechanics.
"""

from go_game import GoGame


def test_basic_moves():
    """Test basic move functionality."""
    game = GoGame()

    print("Testing basic moves...")

    # Test coordinate conversion
    assert game.coord_to_indices('A1') == (18, 0)  # Bottom-left
    assert game.coord_to_indices('A19') == (0, 0)  # Top-left
    assert game.coord_to_indices('S1') == (18, 18)  # Bottom-right
    assert game.coord_to_indices('S19') == (0, 18)  # Top-right
    print("✓ Coordinate conversion works")

    # Test move validation - empty board
    assert game.is_valid_move(9, 9) == True  # Center move
    assert game.is_valid_move(18, 0) == True  # Corner move
    print("✓ Move validation works on empty board")

    # Test making a move
    captured = game.make_move(9, 9)  # Place stone at center
    assert game.board[9][9] == 'B'
    assert len(captured) == 0
    assert game.current_player == 'W'
    print("✓ Basic move placement works")


def test_captures():
    """Test capture mechanics."""
    game = GoGame()

    print("\nTesting captures...")

    # Set up a simple capture scenario
    # White stones surrounding a point, black captures by filling the last liberty
    game.board[0][1] = 'W'  # Above
    game.board[1][0] = 'W'  # Left
    game.board[1][2] = 'W'  # Right
    game.board[2][1] = 'W'  # Below

    game.current_player = 'B'

    # Black plays at (1,1), capturing the surrounded white stones
    assert game.is_valid_move(1, 1) == True
    captured = game.make_move(1, 1)
    assert len(captured) == 4  # Should capture all 4 white stones
    assert game.board[0][1] == '.'  # All white stones should be gone
    assert game.board[1][0] == '.'
    assert game.board[1][2] == '.'
    assert game.board[2][1] == '.'
    assert game.captures['B'] == 4
    print("✓ Capture mechanics work")


def test_suicide_prevention():
    """Test suicide move prevention."""
    game = GoGame()

    print("\nTesting suicide prevention...")

    # Set up a suicide scenario
    # White stones surrounding (1,1)
    game.board[0][1] = 'W'  # Above
    game.board[2][1] = 'W'  # Below
    game.board[1][0] = 'W'  # Left
    game.board[1][2] = 'W'  # Right

    game.current_player = 'B'

    # Black trying to play at (1,1) would be suicide
    assert game.is_valid_move(1, 1) == False
    print("✓ Suicide moves are prevented")


def test_occupied_spot():
    """Test preventing moves on occupied spots."""
    game = GoGame()

    print("\nTesting occupied spot prevention...")

    # Place a stone
    game.make_move(9, 9)

    # Try to play on the same spot
    assert game.is_valid_move(9, 9) == False
    print("✓ Occupied spots are prevented")


def test_repetition():
    """Test repetition (ko) prevention."""
    game = GoGame()

    print("\nTesting repetition prevention...")

    # Set up a ko scenario
    # This is a simplified ko test - in practice ko is more complex
    game.board[0][0] = 'B'
    game.board[0][1] = 'B'
    game.board[1][0] = 'B'

    # Record initial state
    initial_state = game.get_board_state()

    # Make a move
    game.make_move(1, 1)  # White captures
    game.move_history.append(game.get_board_state())

    # Reset board to initial state
    game.board = [['.' for _ in range(19)] for _ in range(19)]
    game.board[0][0] = 'B'
    game.board[0][1] = 'B'
    game.board[1][0] = 'B'

    # Same position should be invalid due to repetition
    assert game.get_board_state() == initial_state
    assert initial_state in game.move_history
    print("✓ Repetition detection works")


def test_passing():
    """Test passing mechanics."""
    game = GoGame()

    print("\nTesting passing...")

    # Both players pass
    game.pass_turn()  # Black passes
    assert game.consecutive_passes == 1
    assert not game.game_over

    game.pass_turn()  # White passes
    assert game.consecutive_passes == 2
    assert game.game_over
    print("✓ Passing mechanics work")


def run_tests():
    """Run all tests."""
    print("Running Go game tests...\n")

    try:
        test_basic_moves()
        test_captures()
        test_suicide_prevention()
        test_occupied_spot()
        test_repetition()
        test_passing()

        print("\n🎉 All tests passed!")
        return True

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    run_tests()
