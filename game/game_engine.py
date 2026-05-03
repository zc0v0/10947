import pygame
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE
from game.time_system import TimeSystem
from game.player import Player
from game.level_manager import LevelManager
from game.collision_system import CollisionSystem

class GameEngine:
    def __init__(self, screen):
        self.screen = screen
        self.time_system = TimeSystem()
        self.level_manager = LevelManager()
        self.collision_system = CollisionSystem()
        self.player = Player()
        
        self.current_level = 0
        self.game_state = "playing"  # playing, failed, completed
        self.message = ""
        self.message_timer = 0
        
        self.load_level(self.current_level)
    
    def load_level(self, level_index):
        if level_index >= len(self.level_manager.levels):
            self.game_state = "all_completed"
            self.message = "恭喜！你完成了所有关卡！"
            self.message_timer = 5.0
            return
        
        self.current_level = level_index
        level_data = self.level_manager.get_level(level_index)
        
        self.player.set_position(level_data['player_start'][0], level_data['player_start'][1])
        self.time_system.reset()
        self.game_state = "playing"
        self.message = f"关卡 {level_index + 1}"
        self.message_timer = 2.0
    
    def reset_current_level(self):
        self.load_level(self.current_level)
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "menu"
            
            if self.game_state == "playing":
                if event.key == pygame.K_SPACE:
                    self.time_system.activate_time_pause()
                
                dx, dy = 0, 0
                if event.key == pygame.K_UP or event.key == pygame.K_w:
                    dy = -1
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    dy = 1
                elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    dx = -1
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    dx = 1
                
                if dx != 0 or dy != 0:
                    self.move_player(dx, dy)
            
            if self.game_state == "failed":
                if event.key == pygame.K_r:
                    self.reset_current_level()
            
            if self.game_state == "completed" or self.game_state == "all_completed":
                if event.key == pygame.K_RETURN:
                    if self.game_state == "completed":
                        self.load_level(self.current_level + 1)
                    else:
                        self.load_level(0)
        
        return None
    
    def move_player(self, dx, dy):
        level_data = self.level_manager.get_level(self.current_level)
        new_x = self.player.grid_x + dx
        new_y = self.player.grid_y + dy
        
        if self.collision_system.is_wall(new_x, new_y, level_data):
            return
        
        boxes = level_data['boxes']
        box_index = self.collision_system.get_box_at(new_x, new_y, boxes)
        
        if box_index is not None:
            box = boxes[box_index]
            new_box_x = box['x'] + dx
            new_box_y = box['y'] + dy
            
            if not self.collision_system.can_move_box(new_box_x, new_box_y, level_data, box_index):
                return
            
            boxes[box_index]['x'] = new_box_x
            boxes[box_index]['y'] = new_box_y
            self.update_switches(level_data)
        
        self.player.set_position(new_x, new_y)
    
    def update_switches(self, level_data):
        switches = level_data['switches']
        boxes = level_data['boxes']
        
        for switch in switches:
            switch['activated'] = False
            for box in boxes:
                if box['x'] == switch['x'] and box['y'] == switch['y']:
                    switch['activated'] = True
                    break
        
        all_activated = all(s['activated'] for s in switches)
        level_data['exit_open'] = all_activated if switches else True
    
    def check_win_condition(self, level_data):
        exit_pos = level_data['exit']
        if (self.player.grid_x == exit_pos[0] and 
            self.player.grid_y == exit_pos[1] and 
            level_data.get('exit_open', True)):
            return True
        return False
    
    def check_death_condition(self, level_data):
        if self.time_system.is_time_paused:
            return False
        
        lasers = level_data['lasers']
        for laser in lasers:
            if self.collision_system.is_player_in_laser(
                self.player.grid_x, self.player.grid_y, laser, level_data
            ):
                return True
        
        return False
    
    def update(self, dt):
        if self.message_timer > 0:
            self.message_timer -= dt
            if self.message_timer <= 0:
                self.message = ""
        
        self.time_system.update(dt)
        
        if self.game_state == "playing":
            level_data = self.level_manager.get_level(self.current_level)
            
            if self.check_death_condition(level_data):
                self.game_state = "failed"
                self.message = "被激光击中！按 R 重试"
                self.message_timer = 0
            elif self.check_win_condition(level_data):
                self.game_state = "completed"
                self.message = "关卡完成！按 Enter 继续"
                self.message_timer = 0
    
    def draw(self):
        level_data = self.level_manager.get_level(self.current_level)
        
        self.screen.fill(COLORS['background'])
        
        offset_x = (SCREEN_WIDTH - level_data['width'] * TILE_SIZE) // 2
        offset_y = (SCREEN_HEIGHT - level_data['height'] * TILE_SIZE) // 2
        
        for y in range(level_data['height']):
            for x in range(level_data['width']):
                rect = pygame.Rect(
                    offset_x + x * TILE_SIZE,
                    offset_y + y * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE
                )
                pygame.draw.rect(self.screen, COLORS['floor'], rect)
                pygame.draw.rect(self.screen, (30, 35, 55), rect, 1)
        
        walls = level_data['walls']
        for wx, wy in walls:
            rect = pygame.Rect(
                offset_x + wx * TILE_SIZE,
                offset_y + wy * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE
            )
            pygame.draw.rect(self.screen, COLORS['wall'], rect)
        
        switches = level_data['switches']
        for switch in switches:
            rect = pygame.Rect(
                offset_x + switch['x'] * TILE_SIZE,
                offset_y + switch['y'] * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE
            )
            color = COLORS['switch_on'] if switch['activated'] else COLORS['switch_off']
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
        
        exit_pos = level_data['exit']
        exit_rect = pygame.Rect(
            offset_x + exit_pos[0] * TILE_SIZE,
            offset_y + exit_pos[1] * TILE_SIZE,
            TILE_SIZE,
            TILE_SIZE
        )
        exit_color = COLORS['exit_open'] if level_data.get('exit_open', True) else COLORS['exit_closed']
        pygame.draw.rect(self.screen, exit_color, exit_rect)
        pygame.draw.rect(self.screen, (255, 255, 255), exit_rect, 3)
        
        boxes = level_data['boxes']
        for box in boxes:
            rect = pygame.Rect(
                offset_x + box['x'] * TILE_SIZE + 4,
                offset_y + box['y'] * TILE_SIZE + 4,
                TILE_SIZE - 8,
                TILE_SIZE - 8
            )
            pygame.draw.rect(self.screen, COLORS['box'], rect)
            pygame.draw.rect(self.screen, (255, 200, 100), rect, 2)
        
        lasers = level_data['lasers']
        for laser in lasers:
            self.draw_laser(laser, offset_x, offset_y, level_data)
        
        player_rect = pygame.Rect(
            offset_x + self.player.grid_x * TILE_SIZE + 8,
            offset_y + self.player.grid_y * TILE_SIZE + 8,
            TILE_SIZE - 16,
            TILE_SIZE - 16
        )
        pygame.draw.circle(
            self.screen, 
            COLORS['player'], 
            player_rect.center, 
            (TILE_SIZE - 16) // 2
        )
        pygame.draw.circle(
            self.screen, 
            (150, 255, 255), 
            player_rect.center, 
            (TILE_SIZE - 16) // 2,
            2
        )
        
        if self.time_system.is_time_paused:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((30, 30, 60, 100))
            self.screen.blit(overlay, (0, 0))
            
            self.draw_time_pause_ui()
        
        self.draw_hud()
        
        if self.message:
            self.draw_message(self.message)
        
        if self.game_state == "failed":
            self.draw_failed_overlay()
        elif self.game_state == "completed":
            self.draw_completed_overlay()
    
    def draw_laser(self, laser, offset_x, offset_y, level_data):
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
        
        color = COLORS['laser_paused'] if self.time_system.is_time_paused else COLORS['laser_normal']
        
        while True:
            current_x += dx
            current_y += dy
            
            if (current_x < 0 or current_x >= level_data['width'] or
                current_y < 0 or current_y >= level_data['height']):
                break
            
            if self.collision_system.is_wall(current_x, current_y, level_data):
                break
            
            if self.collision_system.has_box(current_x, current_y, level_data['boxes']):
                break
            
            if not self.time_system.is_time_paused:
                import time
                pulse = (time.time() * 3) % 1
                alpha = int(200 + 55 * pulse)
                current_color = (
                    min(255, color[0] + 50),
                    min(255, color[1] + 50),
                    min(255, color[2] + 50)
                )
            else:
                current_color = color
            
            rect = pygame.Rect(
                offset_x + current_x * TILE_SIZE + TILE_SIZE // 2 - 3,
                offset_y + current_y * TILE_SIZE + TILE_SIZE // 2 - 3,
                6,
                6
            )
            pygame.draw.rect(self.screen, current_color, rect)
            
            if direction in ['left', 'right']:
                long_rect = pygame.Rect(
                    offset_x + current_x * TILE_SIZE,
                    offset_y + current_y * TILE_SIZE + TILE_SIZE // 2 - 2,
                    TILE_SIZE,
                    4
                )
            else:
                long_rect = pygame.Rect(
                    offset_x + current_x * TILE_SIZE + TILE_SIZE // 2 - 2,
                    offset_y + current_y * TILE_SIZE,
                    4,
                    TILE_SIZE
                )
            pygame.draw.rect(self.screen, current_color, long_rect)
    
    def draw_time_pause_ui(self):
        font = pygame.font.Font(None, 36)
        text = font.render("[ 时间暂停中 ]", True, (100, 200, 255))
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        
        s = pygame.Surface((text_rect.width + 20, text_rect.height + 10), pygame.SRCALPHA)
        s.fill((0, 50, 100, 180))
        self.screen.blit(s, (text_rect.x - 10, text_rect.y - 5))
        self.screen.blit(text, text_rect)
    
    def draw_hud(self):
        font = pygame.font.Font(None, 28)
        
        pause_text = f"时间暂停 (空格键): "
        if self.time_system.is_time_paused:
            remaining = self.time_system.time_pause_remaining
            pause_text += f"激活中 {remaining:.1f}s"
            color = (100, 200, 255)
        elif self.time_system.is_on_cooldown:
            cooldown = self.time_system.cooldown_remaining
            pause_text += f"冷却中 {cooldown:.1f}s"
            color = (150, 150, 150)
        else:
            pause_text += "就绪"
            color = (0, 255, 100)
        
        text = font.render(pause_text, True, color)
        self.screen.blit(text, (20, 20))
        
        level_text = font.render(f"关卡: {self.current_level + 1}", True, COLORS['text'])
        self.screen.blit(level_text, (SCREEN_WIDTH - 120, 20))
        
        controls_text = font.render("方向键/WASD移动 | 空格时间暂停 | ESC菜单", True, (100, 100, 150))
        self.screen.blit(controls_text, (20, SCREEN_HEIGHT - 40))
    
    def draw_message(self, message):
        font = pygame.font.Font(None, 48)
        text = font.render(message, True, (255, 255, 255))
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        
        s = pygame.Surface((text_rect.width + 40, text_rect.height + 20), pygame.SRCALPHA)
        s.fill((0, 0, 0, 200))
        self.screen.blit(s, (text_rect.x - 20, text_rect.y - 10))
        self.screen.blit(text, text_rect)
    
    def draw_failed_overlay(self):
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((100, 0, 0, 100))
        self.screen.blit(s, (0, 0))
        
        font = pygame.font.Font(None, 64)
        text = font.render("任务失败", True, (255, 100, 100))
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text, text_rect)
        
        font_small = pygame.font.Font(None, 32)
        retry_text = font_small.render("按 R 重试", True, (200, 200, 200))
        retry_rect = retry_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(retry_text, retry_rect)
    
    def draw_completed_overlay(self):
        s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        s.fill((0, 100, 50, 100))
        self.screen.blit(s, (0, 0))
        
        font = pygame.font.Font(None, 64)
        text = font.render("关卡完成!", True, (100, 255, 150))
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(text, text_rect)
        
        font_small = pygame.font.Font(None, 32)
        next_text = font_small.render("按 Enter 进入下一关", True, (200, 200, 200))
        next_rect = next_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(next_text, next_rect)
