import copy
import random

class TeekoPlayer:
    """ An object representation for an AI game player for the game Teeko.
    """
    pieces = ['b', 'r']
    max_depth = 3

    def __init__(self):
        """ Initializes a TeekoPlayer object by randomly selecting red or black as its
        piece color.
        """
        self.board = [[' ' for j in range(5)] for i in range(5)]
        self.my_piece = random.choice(self.pieces)
        self.opp = self.pieces[0] if self.my_piece == self.pieces[1] else self.pieces[1]

    def make_move(self, state):
        """ 
        Selects the next move by running a depth-limited minimax search with
        alpha-beta pruning over every legal move. Called only on this player's turn.

        Args:
            state (list of lists): should be the current state of the game as saved in
                this TeekoPlayer object. Note that this is NOT assumed to be a copy of
                the game state and should NOT be modified within this method (use
                place_piece() instead). Any modifications (e.g. to generate successors)
                should be done on a deep copy of the state.

                In the "drop phase", the state will contain less than 8 elements which
                are not ' ' (a single space character).

        Return:
            move (list): a list of move tuples such that its format is
                    [(row, col), (source_row, source_col)]
                where the (row, col) tuple is the location to place a piece and the
                optional (source_row, source_col) tuple contains the location of the
                piece the AI plans to relocate (for moves after the drop phase). In
                the drop phase, this list should contain ONLY THE FIRST tuple.

        Once all eight markers are on the board, the AI moves an existing marker
            instead of placing a new one.
        """
        best_score = -2.0
        best_move = None
        alpha = -2.0
        # successors come in a fixed order, and only a strictly better score
        # replaces the current best, so ties are broken deterministically
        for move, next_state in self.succ(state, self.my_piece):
            score = self.search(next_state, 1, alpha, 2.0, False)
            if score > best_score:
                best_score = score
                best_move = move
            alpha = max(alpha, best_score)
        return best_move

    def succ(self, state, my_piece): 
        """
        Generates every legal successor for the player given by my_piece.

        In the drop phase (fewer than 8 markers on the board), each empty square
        is a successor. In the move phase, each successor moves one of the
        player's markers to an adjacent empty square, diagonals included.

        Returns:
            list of (move, new_state) pairs, where move uses the same format as
            make_move() and new_state is a copy of the board after that move.
        """
        result = []
        count = 0
        for r in range (5):
            for c in range (5):
                if state[r][c] != ' ':
                    count += 1
        if count < 8:
            for r in range (5):
                for c in range (5):
                    if state[r][c] == ' ':
                        new_state = copy.deepcopy(state)
                        new_state[r][c] = my_piece
                        result.append(([(r,c)], new_state))

        else:
            for r in range (5):
                for c in range (5): 
                    if state[r][c] == my_piece:
                        for dr in [-1, 0, 1]:
                            for dc in [-1, 0, 1]:
                                if dr == 0 and dc == 0:
                                    continue
                                new_r = r + dr
                                new_c = c + dc
                                if 0 <= new_r < 5 and 0 <= new_c < 5 and state[new_r][new_c] == ' ':
                                    new_state = copy.deepcopy(state)
                                    new_state[r][c] = ' '
                                    new_state[new_r][new_c] = my_piece
                                    result.append(([(new_r, new_c), (r, c)], new_state))

        return result
    
    def opponent_move(self, move):
        """ Validates the opponent's next move against the internal board representation.
        You don't need to touch this code.

        Args:
            move (list): a list of move tuples such that its format is
                    [(row, col), (source_row, source_col)]
                where the (row, col) tuple is the location to place a piece and the
                optional (source_row, source_col) tuple contains the location of the
                piece the AI plans to relocate (for moves after the drop phase). In
                the drop phase, this list should contain ONLY THE FIRST tuple.
        """
        # validate input
        if len(move) > 1:
            source_row = move[1][0]
            source_col = move[1][1]
            if source_row != None and self.board[source_row][source_col] != self.opp:
                self.print_board()
                print(move)
                raise Exception("You don't have a piece there!")
            if abs(source_row - move[0][0]) > 1 or abs(source_col - move[0][1]) > 1:
                self.print_board()
                print(move)
                raise Exception('Illegal move: Can only move to an adjacent space')
        if self.board[move[0][0]][move[0][1]] != ' ':
            raise Exception("Illegal move detected")
        # make move
        self.place_piece(move, self.opp)

    def place_piece(self, move, piece):
        """ Modifies the board representation using the specified move and piece

        Args:
            move (list): a list of move tuples such that its format is
                    [(row, col), (source_row, source_col)]
                where the (row, col) tuple is the location to place a piece and the
                optional (source_row, source_col) tuple contains the location of the
                piece the AI plans to relocate (for moves after the drop phase). In
                the drop phase, this list should contain ONLY THE FIRST tuple.

                This argument is assumed to have been validated before this method
                is called.
            piece (str): the piece ('b' or 'r') to place on the board
        """
        if len(move) > 1:
            self.board[move[1][0]][move[1][1]] = ' '
        self.board[move[0][0]][move[0][1]] = piece

    def print_board(self):
        """ Formatted printing for the board """
        for row in range(len(self.board)):
            line = str(row)+": "
            for cell in self.board[row]:
                line += cell + " "
            print(line)
        print("   A B C D E")

    
    def heuristic_game_value(self, state):
        """ 
        Estimates the value of a board for this player. Returns the exact game
        value (1 or -1) if someone has won. Otherwise it scores each of the 44
        winning groups of four squares that only one side occupies, squaring
        the marker count, and combines both sides' totals into a value strictly
        between -0.9 and 0.9.

        Args:
        state (list of lists): either the current state of the game as saved in
            this TeekoPlayer object, or a generated successor state.

        Returns:
            float heuristic_val (heuristic computed for the game state)
        """
        v = self.game_value(state)
        if v != 0:
            return v

        mine = 0
        theirs = 0
        for window in self.get_windows():
            m = 0
            o = 0
            for (r, c) in window:
                if state[r][c] == self.my_piece:
                    m += 1
                elif state[r][c] == self.opp:
                    o += 1
            if o == 0:
                mine += m * m
            elif m == 0:
                theirs += o * o
            # windows holding both colors are blocked and score nothing

        # strictly between -0.9 and 0.9, so it never ties with a real win
        heuristic_val = 0.9 * (mine - theirs) / (mine + theirs + 1)
        return heuristic_val

    def get_windows(self):
        """ All 44 groups of four cells that can win: rows, columns,
        both diagonals and 2x2 boxes. """
        windows = []
        for r in range(5):
            for c in range(2):
                windows.append([(r, c), (r, c+1), (r, c+2), (r, c+3)])
        for r in range(2):
            for c in range(5):
                windows.append([(r, c), (r+1, c), (r+2, c), (r+3, c)])
        for r in range(2):
            for c in range(2):
                windows.append([(r, c), (r+1, c+1), (r+2, c+2), (r+3, c+3)])
        for r in range(2):
            for c in range(3, 5):
                windows.append([(r, c), (r+1, c-1), (r+2, c-2), (r+3, c-3)])
        for r in range(4):
            for c in range(4):
                windows.append([(r, c), (r, c+1), (r+1, c), (r+1, c+1)])
        return windows

    def check_four(self, a, b, c, d):
        if a!=' ' and a==b==c==d:
            return 1 if a==self.my_piece else -1
        return 0
    def game_value(self, state):
        """ 
        Checks the board for four in a row (horizontal, vertical or diagonal)
        or a 2x2 box.

        Args:
        state (list of lists): either the current state of the game as saved in
            this TeekoPlayer object, or a generated successor state.

        Returns:
            int: 1 if this TeekoPlayer wins, -1 if the opponent wins, 0 if no winner
        """
        for r in range(5):
            for c in range(2):
                v = self.check_four(state[r][c], state[r][c+1], state[r][c+2], state[r][c+3])
                if v != 0:
                    return v

        for c in range(5):
            for r in range(2):
                v = self.check_four(state[r][c], state[r+1][c], state[r+2][c], state[r+3][c])
                if v != 0:
                    return v

        for r in range(2):
            for c in range(2):
                v = self.check_four(state[r][c], state[r+1][c+1], state[r+2][c+2], state[r+3][c+3])
                if v != 0:
                    return v

        for r in range(2):
            for c in range(3, 5):
                v = self.check_four(state[r][c], state[r+1][c-1], state[r+2][c-2], state[r+3][c-3])
                if v != 0:
                    return v

        for r in range (4):
            for c in range(4):
                v = self.check_four(state[r][c], state[r][c+1], state[r+1][c],state[r+1][c+1])
                if v != 0:
                    return v
        return 0 # no winner yet
    
    def max_value(self, state, depth):
        """
        Minimax value of state when it is this player's turn, searching from
        the given depth down to max_depth.
        """
        return self.search(state, depth, -2.0, 2.0, True)

    def search(self, state, depth, alpha, beta, is_max):
        """ Depth-limited minimax with alpha-beta pruning.
        is_max is True when it is this player's turn in state. """
        v = self.game_value(state)
        if v != 0:
            # a sooner win scores higher, and a later loss scores higher,
            # so the AI finishes the game instead of stalling
            return v * (1 - 0.01 * depth)
        if depth >= self.max_depth:
            return self.heuristic_game_value(state)

        piece = self.my_piece if is_max else self.opp
        if is_max:
            best = -2.0
            for move, next_state in self.succ(state, piece):
                best = max(best, self.search(next_state, depth + 1, alpha, beta, False))
                alpha = max(alpha, best)
                if alpha >= beta:
                    break
        else:
            best = 2.0
            for move, next_state in self.succ(state, piece):
                best = min(best, self.search(next_state, depth + 1, alpha, beta, True))
                beta = min(beta, best)
                if alpha >= beta:
                    break
        return best



############################################################################
#
# THE FOLLOWING CODE IS FOR SAMPLE GAMEPLAY ONLY
#
############################################################################
def main():
    print('Hello, this is Samaritan')
    ai = TeekoPlayer()
    piece_count = 0
    turn = 0

    # drop phase
    while piece_count < 8 and ai.game_value(ai.board) == 0:

        # get the player or AI's move
        if ai.my_piece == ai.pieces[turn]:
            ai.print_board()
            move = ai.make_move(ai.board)
            ai.place_piece(move, ai.my_piece)
            print(ai.my_piece+" moved at "+chr(move[0][1]+ord("A"))+str(move[0][0]))
        else:
            move_made = False
            ai.print_board()
            print(ai.opp+"'s turn")
            while not move_made:
                player_move = input("Move (e.g. B3): ")
                while player_move[0] not in "ABCDE" or player_move[1] not in "01234":
                    player_move = input("Move (e.g. B3): ")
                try:
                    ai.opponent_move([(int(player_move[1]), ord(player_move[0])-ord("A"))])
                    move_made = True
                except Exception as e:
                    print(e)

        # update the game variables
        piece_count += 1
        turn += 1
        turn %= 2

    # Move phase, reached only if the drop phase ended without a winner.
    while ai.game_value(ai.board) == 0:

        # get the player or AI's move
        if ai.my_piece == ai.pieces[turn]:
            ai.print_board()
            move = ai.make_move(ai.board)
            ai.place_piece(move, ai.my_piece)
            print(ai.my_piece+" moved from "+chr(move[1][1]+ord("A"))+str(move[1][0]))
            print("  to "+chr(move[0][1]+ord("A"))+str(move[0][0]))
        else:
            move_made = False
            ai.print_board()
            print(ai.opp+"'s turn")
            while not move_made:
                move_from = input("Move from (e.g. B3): ")
                while move_from[0] not in "ABCDE" or move_from[1] not in "01234":
                    move_from = input("Move from (e.g. B3): ")
                move_to = input("Move to (e.g. B3): ")
                while move_to[0] not in "ABCDE" or move_to[1] not in "01234":
                    move_to = input("Move to (e.g. B3): ")
                try:
                    ai.opponent_move([(int(move_to[1]), ord(move_to[0])-ord("A")),
                                    (int(move_from[1]), ord(move_from[0])-ord("A"))])
                    move_made = True
                except Exception as e:
                    print(e)

        # update the game variables
        turn += 1
        turn %= 2

    ai.print_board()
    if ai.game_value(ai.board) == 1:
        print("AI wins! Game over.")
    else:
        print("You win! Game over.")


if __name__ == "__main__":
    main()
