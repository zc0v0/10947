import pygame
import time as time_module
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE
from game.time_system import TimeSystem
from game.player import Player
from game.level_manager import LevelManager
from game.collision_system import CollisionSystem
from utils.font_manager import render_text

class GameEngine:
    def __init__(self, screen):
        self.screen = screen
        self.time_system = TimeSystem()
        self.level_manager = LevelManager()
        self.collision_system = CollisionSystem()
        self.player = Player()
        
        self.current_level = 0
        self.game_state = "playing"
        self.message = ""
        self.message_timer = 0
        
        self._pending_level_load = None
        
        try:
            self.load_level(self.current_level)
        except Exception as e:
            print(f"初始化关卡失败: {e}")
            self.game_state = "playing"
    
    def load_level(self, level_index):
        self._pending_level_load = level_index
        
        if level_index < 0:
            return
        
        if level_index >= self.level_manager.get_level_count():
            self.game_state = "all_completed"
            self.message = "恭喜！你完成了所有关卡！"
            self.message_timer = 5.0
            return
        
        try:
            self.current_level = level_index
            level_data = self.level_manager.get_level(level_index)
            
            if level_data is None:
                raise ValueError(f"无法获取关卡 {level_index}")
            
            start_pos = level_data.get('player_start', (1, 1))
            self.player.set_position(start_pos[0], start_pos[1])
            self.time_system.reset()
            self.game_state = "playing"
            self.message = f"关卡 {level_index + 1}"
            self.message_timer = 2.0
            self._pending_level_load = None
            
        except Exception as e:
            print(f"加载关卡 {level_index} 失败: {e}")
            self.game_state = "failed"
            self.message = "关卡加载失败"
            self.message_timer = 3.0
    
    def reset_current_level(self):
        self.load_level(self.current_level)
    
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return None
        
        try:
            if event.key == pygame.K_ESCAPE:
                return "menu"
            
            if self.game_state == "playing":
                dx, dy = 0, 0
                
                if event.key in (pygame.K_UP, pygame.K_w):
                    dy = -1
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    dy = 1
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    dx = -1
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    dx = 1
                elif event.key == pygame.K_SPACE:
                    self.time_system.activate_time_pause()
                
                if dx != 0 or dy != 0:
                    self.move_player(dx, dy)
            
            elif self.game_state == "failed":
                if event.key == pygame.K_r:
                    self.reset_current_level()
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    self.reset_current_level()
            
            elif self.game_state in ("completed", "all_completed"):
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    if self.game_state == "completed":
                        self.load_level(self.current_level + 1)
                    else:
                        self.load_level(0)
        
        except Exception as e:
            print(f"事件处理错误: {e}")
        
        return None
    
    def move_player(self, dx, dy):
        try:
            level_data = self.level_manager.get_level(self.current_level)
            if level_data is None:
                return
            
            new_x = self.player.grid_x + dx
            new_y = self.player.grid_y + dy
            
            if self.collision_system.is_wall(new_x, new_y, level_data):
                return
            
            boxes = level_data.get('boxes', [])
            box_index = self.collision_system.get_box_at(new_x, new_y, boxes)
            
            if box_index is not None:
                if box_index < 0 or box_index >= len(boxes):
                    return
                
                box = boxes[box_index]
                new_box_x = box['x'] + dx
                new_box_y = box['y'] + dy
                
                if not self.collision_system.can_move_box(new_box_x, new_box_y, level_data, box_index):
                    return
                
                boxes[box_index]['x'] = new_box_x
                boxes[box_index]['y'] = new_box_y
                self.update_switches(level_data)
            
            self.player.set_position(new_x, new_y)
            
        except Exception as e:
            print(f"移动玩家失败: {e}")
    
    def update_switches(self, level_data):
        try:
            switches = level_data.get('switches', [])
            boxes = level_data.get('boxes', [])
            
            for switch in switches:
                switch['activated'] = False
                for box in boxes:
                    if box['x'] == switch['x'] and box['y'] == switch['y']:
                        switch['activated'] = True
                        break
            
            all_activated = all(s.get('activated', False) for s in switches)
            level_data['exit_open'] = all_activated if switches else True
            
        except Exception as e:
            print(f"更新开关状态失败: {e}")
    
    def check_win_condition(self, level_data):
        try:
            if level_data is None:
                return False
            
            exit_pos = level_data.get('exit')
            if exit_pos is None or len(exit_pos) < 2:
                return False
            
            if (self.player.grid_x == exit_pos[0] and 
                self.player.grid_y == exit_pos[1] and 
                level_data.get('exit_open', True)):
                return True
            return False
        except Exception as e:
            print(f"检查胜利条件失败: {e}")
            return False
    
    def check_death_condition(self, level_data):
        try:
            if self.time_system.is_time_paused:
                return False
            
            if level_data is None:
                return False
            
            lasers = level_data.get('lasers', [])
            for laser in lasers:
                if self.collision_system.is_player_in_laser(
                    self.player.grid_x, self.player.grid_y, laser, level_data
                ):
                    return True
            
            return False
        except Exception as e:
            print(f"检查死亡条件失败: {e}")
            return False
    
    def update(self, dt):
        try:
            if dt <= 0:
                dt = 0.016
            
            if self._pending_level_load is not None:
                self.load_level(self._pending_level_load)
                return
            
            if self.message_timer > 0:
                self.message_timer -= dt
                if self.message_timer <= 0:
                    self.message = ""
                    self.message_timer = 0
            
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
        
        except Exception as e:
            print(f"游戏更新失败: {e}")
    
    def draw(self):
        try:
            level_data = self.level_manager.get_level(self.current_level)
            
            if level_data is None:
                self._draw_error_screen()
                return
            
            self.screen.fill(COLORS['background'])
            
            width = level_data.get('width', 10)
            height = level_data.get('height', 8)
            
            offset_x = max(0, (SCREEN_WIDTH - width * TILE_SIZE) // 2)
            offset_y = max(0, (SCREEN_HEIGHT - height * TILE_SIZE) // 2)
            
            for y in range(height):
                for x in range(width):
                    rect = pygame.Rect(
                        offset_x + x * TILE_SIZE,
                        offset_y + y * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                    pygame.draw.rect(self.screen, COLORS['floor'], rect)
                    pygame.draw.rect(self.screen, (30, 35, 55), rect, 1)
            
            walls = level_data.get('walls', [])
            for wall_pos in walls:
                if len(wall_pos) >= 2:
                    wx, wy = wall_pos[0], wall_pos[1]
                    rect = pygame.Rect(
                        offset_x + wx * TILE_SIZE,
                        offset_y + wy * TILE_SIZE,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                    pygame.draw.rect(self.screen, COLORS['wall'], rect)
            
            switches = level_data.get('switches', [])
            for switch in switches:
                sx = switch.get('x', 0)
                sy = switch.get('y', 0)
                rect = pygame.Rect(
                    offset_x + sx * TILE_SIZE,
                    offset_y + sy * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE
                )
                color = COLORS['switch_on'] if switch.get('activated', False) else COLORS['switch_off']
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)
            
            exit_pos = level_data.get('exit', (0, 0))
            if len(exit_pos) >= 2:
                exit_rect = pygame.Rect(
                    offset_x + exit_pos[0] * TILE_SIZE,
                    offset_y + exit_pos[1] * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE
                )
                exit_color = COLORS['exit_open'] if level_data.get('exit_open', True) else COLORS['exit_closed']
                pygame.draw.rect(self.screen, exit_color, exit_rect)
                pygame.draw.rect(self.screen, (255, 255, 255), exit_rect, 3)
            
            boxes = level_data.get('boxes', [])
            for box in boxes:
                bx = box.get('x', 0)
                by = box.get('y', 0)
                rect = pygame.Rect(
                    offset_x + bx * TILE_SIZE + 4,
                    offset_y + by * TILE_SIZE + 4,
                    TILE_SIZE - 8,
                    TILE_SIZE - 8
                )
                pygame.draw.rect(self.screen, COLORS['box'], rect)
                pygame.draw.rect(self.screen, (255, 200, 100), rect, 2)
            
            lasers = level_data.get('lasers', [])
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
                try:
                    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                    overlay.fill((30, 30, 60, 100))
                    self.screen.blit(overlay, (0, 0))
                except:
                    pass
                
                self.draw_time_pause_ui()
            
            self.draw_hud()
            
            if self.message:
                self.draw_message(self.message)
            
            if self.game_state == "failed":
                self.draw_failed_overlay()
            elif self.game_state == "completed":
                self.draw_completed_overlay()
        
        except Exception as e:
            print(f"绘制游戏失败: {e}")
            self._draw_error_screen()
    
    def _draw_error_screen(self):
        self.screen.fill((20, 20, 40))
        error_text = render_text("游戏出现错误", 48, (255, 100, 100))
        restart_text = render_text("按 R 重试或 ESC 返回菜单", 28, (200, 200, 200))
        
        error_rect = error_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        
        self.screen.blit(error_text, error_rect)
        self.screen.blit(restart_text, restart_rect)
    
    def draw_laser(self, laser, offset_x, offset_y, level_data):
        try:
            start_x = laser.get('x', 0)
            start_y = laser.get('y', 0)
            direction = laser.get('direction', 'right')
            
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
            
            base_color = COLORS['laser_paused'] if self.time_system.is_time_paused else COLORS['laser_normal']
            width = level_data.get('width', 10)
            height = level_data.get('height', 8)
            boxes = level_data.get('boxes', [])
            
            max_iterations = width + height
            iteration = 0
            
            while iteration < max_iterations:
                iteration += 1
                current_x += dx
                current_y += dy
                
                if (current_x < 0 or current_x >= width or
                    current_y < 0 or current_y >= height):
                    break
                
                if self.collision_system.is_wall(current_x, current_y, level_data):
                    break
                
                if self.collision_system.has_box(current_x, current_y, boxes):
                    break
                
                if not self.time_system.is_time_paused:
                    pulse = (time_module.time() * 3) % 1
                    current_color = (
                        min(255, base_color[0] + 50),
                        min(255, base_color[1] + 50),
                        min(255, base_color[2] + 50)
                    )
                else:
                    current_color = base_color
                
                dot_rect = pygame.Rect(
                    offset_x + current_x * TILE_SIZE + TILE_SIZE // 2 - 3,
                    offset_y + current_y * TILE_SIZE + TILE_SIZE // 2 - 3,
                    6,
                    6
                )
                pygame.draw.rect(self.screen, current_color, dot_rect)
                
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
        
        except Exception as e:
            print(f"绘制激光失败: {e}")
    
    def draw_time_pause_ui(self):
        try:
            text = render_text("[ 时间暂停中 ]", 36, (100, 200, 255))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 50))
            
            try:
                s = pygame.Surface((text_rect.width + 20, text_rect.height + 10), pygame.SRCALPHA)
                s.fill((0, 50, 100, 180))
                self.screen.blit(s, (text_rect.x - 10, text_rect.y - 5))
            except:
                pass
            
            self.screen.blit(text, text_rect)
        except Exception as e:
            print(f"绘制时间暂停UI失败: {e}")
    
    def draw_hud(self):
        try:
            pause_text = "时间暂停 (空格键): "
            if self.time_system.is_time_paused:
                remaining = max(0, self.time_system.time_pause_remaining)
                pause_text += f"激活中 {remaining:.1f}s"
                color = (100, 200, 255)
            elif self.time_system.is_on_cooldown:
                cooldown = max(0, self.time_system.cooldown_remaining)
                pause_text += f"冷却中 {cooldown:.1f}s"
                color = (150, 150, 150)
            else:
                pause_text += "就绪"
                color = (0, 255, 100)
            
            text = render_text(pause_text, 28, color)
            self.screen.blit(text, (20, 20))
            
            level_text = render_text(f"关卡: {self.current_level + 1}", 28, COLORS['text'])
            self.screen.blit(level_text, (SCREEN_WIDTH - 120, 20))
            
            controls_text = render_text("方向键/WASD移动 | 空格时间暂停 | ESC菜单", 28, (100, 100, 150))
            self.screen.blit(controls_text, (20, SCREEN_HEIGHT - 40))
        except Exception as e:
            print(f"绘制HUD失败: {e}")
    
    def draw_message(self, message):
        try:
            text = render_text(message, 48, (255, 255, 255))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            
            try:
                s = pygame.Surface((text_rect.width + 40, text_rect.height + 20), pygame.SRCALPHA)
                s.fill((0, 0, 0, 200))
                self.screen.blit(s, (text_rect.x - 20, text_rect.y - 10))
            except:
                pass
            
            self.screen.blit(text, text_rect)
        except Exception as e:
            print(f"绘制消息失败: {e}")
    
    def draw_failed_overlay(self):
        try:
            try:
                s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                s.fill((100, 0, 0, 100))
                self.screen.blit(s, (0, 0))
            except:
                pass
            
            text = render_text("任务失败", 64, (255, 100, 100))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(text, text_rect)
            
            retry_text = render_text("按 R 或 空格 重试", 32, (200, 200, 200))
            retry_rect = retry_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(retry_text, retry_rect)
        except Exception as e:
            print(f"绘制失败覆盖层失败: {e}")
    
    def draw_completed_overlay(self):
        try:
            try:
                s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
                s.fill((0, 100, 50, 100))
                self.screen.blit(s, (0, 0))
            except:
                pass
            
            text = render_text("关卡完成!", 64, (100, 255, 150))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(text, text_rect)
            
            next_text = render_text("按 Enter 或 空格 进入下一关", 32, (200, 200, 200))
            next_rect = next_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(next_text, next_rect)
        except Exception as e:
            print(f"绘制完成覆盖层失败: {e}")
