class Move:
    letters = ['a','b','c','d','e','f','g','h']
    def __init__(self, piece, position, takes=False):
        self.piece = piece
        self.start_position = piece.position
        self.end_position = position
        self.takes = takes
        self.captured_piece = None

    def positionToName(self,position):
        x, y = position
        return self.letters[x-1]+str(y)

    def getNotation(self):
        finalPosition = self.positionToName(self.end_position)
        x, y = self.piece.position

        match self.piece.type:
            case "Pawn":
                if self.takes:
                    return f"{self.letters[x-1]}x{finalPosition}"
                else:
                    return finalPosition
            case _:
                if self.takes:
                    return f"{self.piece.notation}x{finalPosition}"
                else:
                    return f"{self.piece.notation}{finalPosition}"

    def getLichessNotation(self):
        finalPosition = self.positionToName(self.end_position)
        x, y = self.piece.position
        return f"{self.positionToName((x,y))}{finalPosition}"

    def __eq__(self, other):
        return (
                self.start_position == other.start_position and
                self.end_position == other.end_position)


    def __hash__(self):
        return hash((self.piece, self.start_position, self.end_position, self.takes))

    @staticmethod
    def from_notation(notation, board):
        """
            notation in form e2e4 or d3xe4
        """
        # A helper function to convert square names like "f3" to coordinate tuples (6, 3)
        def nameToPosition(name):
            if len(name) != 2 or name[0] not in Move.letters or not name[1].isdigit():
                return None
            x = Move.letters.index(name[0]) + 1
            y = int(name[1])
            return (x, y)

        takes = False
        if notation[2] == 'x':
            takes = True
            notation = notation.replace('x', '')
        if len(notation) != 4:
            print("not required length")
            return None

        pos1 = nameToPosition(notation[:2])
        pos2 = nameToPosition(notation[2:])
        if pos1 is None or pos2 is None:
            print("not valid square name")
            return None

        piece = board.getPieceAt(pos1)
        move = Move(piece, pos2, takes)
        legalMoves = piece.getLegalMoves(board)
        if move not in legalMoves:
            print("Illegal move")
            return None

        return move

    @staticmethod
    def from_lichess_notation(notation, board):
        """
            notation in form e2e4 or d3e4, no x
        """
        # A helper function to convert square names like "f3" to coordinate tuples (6, 3)
        def nameToPosition(name):
            if len(name) != 2 or name[0] not in Move.letters or not name[1].isdigit():
                return None
            x = Move.letters.index(name[0]) + 1
            y = int(name[1])
            return (x, y)

        if len(notation) != 4:
            print("not required length")
            return None

        pos1 = nameToPosition(notation[:2])
        pos2 = nameToPosition(notation[2:])
        if pos1 is None or pos2 is None:
            print("not valid square name")
            return None

        piece = board.getPieceAt(pos1)
        move = Move(piece, pos2, board.isEnemyAt(pos2, piece.colour))
        legalMoves = piece.getLegalMoves(board)
        if move not in legalMoves:
            print("Illegal move")
            return None

        return move
