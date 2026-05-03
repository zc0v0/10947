class CollisionSystem:
    def is_wall(self, x, y, level_data):
        walls = level_data['walls']
        width = level_data['width']
        height = level_data['height']
        
        if x < 0 or x >= width or y < 0 or y >= height:
            return True
        
        for wx, wy in walls:
            if wx == x and wy == y:
                return True
        
        return False
    
    def get_box_at(self, x, y, boxes):
        for i, box in enumerate(boxes):
            if box['x'] == x and box['y'] == y:
                return i
        return None
    
    def has_box(self, x, y, boxes):
        return self.get_box_at(x, y, boxes) is not None
    
    def can_move_box(self, x, y, level_data, box_index=None):
        if self.is_wall(x, y, level_data):
            return False
        
        boxes = level_data['boxes']
        for i, box in enumerate(boxes):
            if box_index is not None and i == box_index:
                continue
            if box['x'] == x and box['y'] == y:
                return False
        
        return True
    
    def is_player_in_laser(self, player_x, player_y, laser, level_data):
        start_x = laser['x']
        start_y = laser['y']
        direction = laser['direction']
        
        dx, dy = 0, 0
        if direction == 'right':
            dx = 1
        elif direction == 'left':
            dx = -1
        elif direction == 'down':
            dy = 1
        elif direction == 'up':
            dy = -1
        
        current_x, current_y = start_x, start_y
        
        while True:
            current_x += dx
            current_y += dy
            
            if (current_x < 0 or current_x >= level_data['width'] or
                current_y < 0 or current_y >= level_data['height']):
                break
            
            if self.is_wall(current_x, current_y, level_data):
                break
            
            if self.has_box(current_x, current_y, level_data['boxes']):
                break
            
            if current_x == player_x and current_y == player_y:
                return True
        
        return False
