class Piece:
    def __init__(self, colour, position, board):
        self.colour = colour
        self.position = position
        self.board = board
        self.type = None
        self.notation = None
        self.pointMap = []
        self.baseValue = 0

    def move(self, new_position):
        self.position = new_position

    def getLegalMoves(self, board):
        # Placeholder for valid move logic
        return []

    def getPoints(self):
        x, y = self.position
        x -= 1
        y -= 1
        if self.colour == "white":
            y = 7-y
        return self.baseValue + self.pointMap[y][x]
