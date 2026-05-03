import copy

class LevelManager:
    def __init__(self):
        self.levels = self._create_levels()
    
    def _create_levels(self):
        levels = []
        
        level1 = {
            'width': 10,
            'height': 8,
            'player_start': (1, 1),
            'exit': (8, 6),
            'exit_open': True,
            'walls': self._generate_walls_1(),
            'boxes': [
                {'x': 4, 'y': 3}
            ],
            'switches': [],
            'lasers': [
                {'x': 0, 'y': 4, 'direction': 'right'}
            ]
        }
        levels.append(level1)
        
        level2 = {
            'width': 12,
            'height': 9,
            'player_start': (1, 1),
            'exit': (10, 7),
            'exit_open': False,
            'walls': self._generate_walls_2(),
            'boxes': [
                {'x': 3, 'y': 3},
                {'x': 6, 'y': 5}
            ],
            'switches': [
                {'x': 8, 'y': 3, 'activated': False},
                {'x': 5, 'y': 7, 'activated': False}
            ],
            'lasers': [
                {'x': 0, 'y': 4, 'direction': 'right'},
                {'x': 7, 'y': 0, 'direction': 'down'}
            ]
        }
        levels.append(level2)
        
        level3 = {
            'width': 14,
            'height': 10,
            'player_start': (1, 1),
            'exit': (12, 8),
            'exit_open': False,
            'walls': self._generate_walls_3(),
            'boxes': [
                {'x': 4, 'y': 2},
                {'x': 7, 'y': 5},
                {'x': 10, 'y': 3}
            ],
            'switches': [
                {'x': 3, 'y': 7, 'activated': False},
                {'x': 9, 'y': 6, 'activated': False},
                {'x': 11, 'y': 4, 'activated': False}
            ],
            'lasers': [
                {'x': 0, 'y': 3, 'direction': 'right'},
                {'x': 0, 'y': 6, 'direction': 'right'},
                {'x': 5, 'y': 0, 'direction': 'down'},
                {'x': 11, 'y': 0, 'direction': 'down'}
            ]
        }
        levels.append(level3)
        
        level4 = {
            'width': 15,
            'height': 11,
            'player_start': (1, 1),
            'exit': (13, 9),
            'exit_open': False,
            'walls': self._generate_walls_4(),
            'boxes': [
                {'x': 3, 'y': 3},
                {'x': 6, 'y': 2},
                {'x': 8, 'y': 6},
                {'x': 11, 'y': 4}
            ],
            'switches': [
                {'x': 5, 'y': 8, 'activated': False},
                {'x': 9, 'y': 3, 'activated': False},
                {'x': 12, 'y': 6, 'activated': False}
            ],
            'lasers': [
                {'x': 0, 'y': 4, 'direction': 'right'},
                {'x': 0, 'y': 7, 'direction': 'right'},
                {'x': 4, 'y': 0, 'direction': 'down'},
                {'x': 7, 'y': 0, 'direction': 'down'},
                {'x': 10, 'y': 0, 'direction': 'down'}
            ]
        }
        levels.append(level4)
        
        return levels
    
    def _generate_walls_1(self):
        walls = []
        width, height = 10, 8
        
        for x in range(width):
            walls.append((x, 0))
            walls.append((x, height - 1))
        for y in range(height):
            walls.append((0, y))
            walls.append((width - 1, y))
        
        walls.append((3, 2))
        walls.append((3, 3))
        walls.append((6, 4))
        walls.append((6, 5))
        
        return walls
    
    def _generate_walls_2(self):
        walls = []
        width, height = 12, 9
        
        for x in range(width):
            walls.append((x, 0))
            walls.append((x, height - 1))
        for y in range(height):
            walls.append((0, y))
            walls.append((width - 1, y))
        
        walls.append((4, 1))
        walls.append((4, 2))
        walls.append((4, 3))
        walls.append((4, 4))
        walls.append((8, 4))
        walls.append((8, 5))
        walls.append((8, 6))
        walls.append((2, 6))
        walls.append((3, 6))
        
        return walls
    
    def _generate_walls_3(self):
        walls = []
        width, height = 14, 10
        
        for x in range(width):
            walls.append((x, 0))
            walls.append((x, height - 1))
        for y in range(height):
            walls.append((0, y))
            walls.append((width - 1, y))
        
        walls.append((3, 3))
        walls.append((3, 4))
        walls.append((3, 5))
        walls.append((6, 2))
        walls.append((6, 3))
        walls.append((6, 7))
        walls.append((6, 8))
        walls.append((9, 4))
        walls.append((9, 5))
        walls.append((12, 2))
        walls.append((12, 3))
        
        return walls
    
    def _generate_walls_4(self):
        walls = []
        width, height = 15, 11
        
        for x in range(width):
            walls.append((x, 0))
            walls.append((x, height - 1))
        for y in range(height):
            walls.append((0, y))
            walls.append((width - 1, y))
        
        walls.append((2, 5))
        walls.append((3, 5))
        walls.append((5, 3))
        walls.append((5, 4))
        walls.append((5, 5))
        walls.append((7, 7))
        walls.append((7, 8))
        walls.append((9, 1))
        walls.append((9, 2))
        walls.append((9, 7))
        walls.append((9, 8))
        walls.append((11, 2))
        walls.append((11, 3))
        walls.append((11, 7))
        walls.append((11, 8))
        
        return walls
    
    def get_level(self, index):
        if 0 <= index < len(self.levels):
            return copy.deepcopy(self.levels[index])
        return None
    
    def get_level_count(self):
        return len(self.levels)
