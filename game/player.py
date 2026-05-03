class Player:
    def __init__(self):
        self.grid_x = 0
        self.grid_y = 0
    
    def set_position(self, x, y):
        self.grid_x = x
        self.grid_y = y
    
    def get_position(self):
        return (self.grid_x, self.grid_y)
