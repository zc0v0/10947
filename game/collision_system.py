class CollisionSystem:
    def is_wall(self, x, y, level_data):
        try:
            if level_data is None:
                return True
            
            walls = level_data.get('walls', [])
            width = level_data.get('width', 0)
            height = level_data.get('height', 0)
            
            if x < 0 or x >= width or y < 0 or y >= height:
                return True
            
            for wall_pos in walls:
                if len(wall_pos) >= 2:
                    wx, wy = wall_pos[0], wall_pos[1]
                    if wx == x and wy == y:
                        return True
            
            return False
        except Exception as e:
            print(f"碰撞检测（墙壁）错误: {e}")
            return True
    
    def get_box_at(self, x, y, boxes):
        try:
            if boxes is None:
                return None
            
            for i, box in enumerate(boxes):
                if box is None:
                    continue
                bx = box.get('x', -1)
                by = box.get('y', -1)
                if bx == x and by == y:
                    return i
            return None
        except Exception as e:
            print(f"获取箱子位置错误: {e}")
            return None
    
    def has_box(self, x, y, boxes):
        return self.get_box_at(x, y, boxes) is not None
    
    def can_move_box(self, x, y, level_data, box_index=None):
        try:
            if self.is_wall(x, y, level_data):
                return False
            
            if level_data is None:
                return False
            
            boxes = level_data.get('boxes', [])
            for i, box in enumerate(boxes):
                if box is None:
                    continue
                if box_index is not None and i == box_index:
                    continue
                bx = box.get('x', -1)
                by = box.get('y', -1)
                if bx == x and by == y:
                    return False
            
            return True
        except Exception as e:
            print(f"箱子移动检测错误: {e}")
            return False
    
    def is_player_in_laser(self, player_x, player_y, laser, level_data):
        try:
            if laser is None or level_data is None:
                return False
            
            start_x = laser.get('x', 0)
            start_y = laser.get('y', 0)
            direction = laser.get('direction', 'right')
            width = level_data.get('width', 0)
            height = level_data.get('height', 0)
            boxes = level_data.get('boxes', [])
            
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
            
            max_iterations = max(width, height) + 10
            iteration = 0
            
            while iteration < max_iterations:
                iteration += 1
                current_x += dx
                current_y += dy
                
                if (current_x < 0 or current_x >= width or
                    current_y < 0 or current_y >= height):
                    break
                
                if self.is_wall(current_x, current_y, level_data):
                    break
                
                if self.has_box(current_x, current_y, boxes):
                    break
                
                if current_x == player_x and current_y == player_y:
                    return True
            
            return False
        except Exception as e:
            print(f"激光碰撞检测错误: {e}")
            return False
