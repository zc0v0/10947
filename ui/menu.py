import pygame
import math
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT
from utils.font_manager import render_text

class Menu:
    def __init__(self, screen, game_engine):
        self.screen = screen
        self.game_engine = game_engine
        self.selected_option = 0
        self.options = ["开始游戏", "关卡选择", "退出游戏"]
        self.animation_time = 0
        
        self.level_selection = False
        self.selected_level = 0
    
    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return None
        
        if self.level_selection:
            return self.handle_level_selection_event(event)
        else:
            return self.handle_main_menu_event(event)
    
    def handle_main_menu_event(self, event):
        if event.key in (pygame.K_UP, pygame.K_w):
            self.selected_option = (self.selected_option - 1) % len(self.options)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected_option = (self.selected_option + 1) % len(self.options)
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self.select_option()
        elif event.key == pygame.K_SPACE:
            return self.select_option()
        
        return None
    
    def handle_level_selection_event(self, event):
        level_count = self.game_engine.level_manager.get_level_count()
        if level_count == 0:
            return None
        
        if event.key == pygame.K_ESCAPE:
            self.level_selection = False
            return None
        elif event.key in (pygame.K_LEFT, pygame.K_a):
            self.selected_level = (self.selected_level - 1) % level_count
        elif event.key in (pygame.K_RIGHT, pygame.K_d):
            self.selected_level = (self.selected_level + 1) % level_count
        elif event.key in (pygame.K_UP, pygame.K_w):
            new_level = self.selected_level - 3
            if new_level >= 0:
                self.selected_level = new_level
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            new_level = self.selected_level + 3
            if new_level < level_count:
                self.selected_level = new_level
        elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            try:
                self.game_engine.load_level(self.selected_level)
                return "play"
            except Exception as e:
                print(f"加载关卡失败: {e}")
                return None
        elif event.key == pygame.K_SPACE:
            try:
                self.game_engine.load_level(self.selected_level)
                return "play"
            except Exception as e:
                print(f"加载关卡失败: {e}")
                return None
        
        return None
    
    def select_option(self):
        try:
            if self.selected_option == 0:
                self.game_engine.load_level(0)
                return "play"
            elif self.selected_option == 1:
                self.level_selection = True
                self.selected_level = 0
                return None
            elif self.selected_option == 2:
                return "quit"
        except Exception as e:
            print(f"菜单选择失败: {e}")
        
        return None
    
    def update(self, dt):
        if dt > 0:
            self.animation_time += dt
    
    def draw(self):
        try:
            self.screen.fill(COLORS['background'])
            
            if self.level_selection:
                self.draw_level_selection()
            else:
                self.draw_main_menu()
        except Exception as e:
            print(f"菜单绘制错误: {e}")
    
    def draw_main_menu(self):
        title_size = 72
        menu_size = 48
        hint_size = 28
        
        title_text1 = "时间暂停"
        title_text2 = "科幻解谜实验室"
        
        title1 = render_text(title_text1, title_size, (0, 200, 255))
        title2 = render_text(title_text2, title_size - 10, (100, 150, 200))
        
        title1_rect = title1.get_rect(center=(SCREEN_WIDTH // 2, 120))
        title2_rect = title2.get_rect(center=(SCREEN_WIDTH // 2, 200))
        
        glow_surface = pygame.Surface((SCREEN_WIDTH, 300), pygame.SRCALPHA)
        for i in range(5):
            alpha = max(0, 50 - i * 10)
            try:
                pygame.draw.rect(
                    glow_surface, 
                    (0, 100, 200, alpha),
                    (SCREEN_WIDTH // 2 - 300, 100 - i * 10, 600, 150 + i * 20),
                    border_radius=10
                )
            except:
                pygame.draw.rect(
                    glow_surface, 
                    (0, 100, 200, alpha),
                    (SCREEN_WIDTH // 2 - 300, 100 - i * 10, 600, 150 + i * 20)
                )
        
        self.screen.blit(glow_surface, (0, 0))
        
        self.screen.blit(title1, title1_rect)
        self.screen.blit(title2, title2_rect)
        
        start_y = 320
        spacing = 70
        
        for i, option in enumerate(self.options):
            is_selected = (i == self.selected_option)
            color = (255, 255, 255) if is_selected else (100, 100, 150)
            
            if is_selected:
                pulse = math.sin(self.animation_time * 4) * 0.15 + 1.0
                current_size = int(menu_size * pulse)
                current_size = max(40, min(60, current_size))
                text = render_text(option, current_size, (0, 255, 255))
            else:
                text = render_text(option, menu_size, color)
            
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, start_y + i * spacing))
            
            if is_selected:
                pointer_text = ">"
                pointer = render_text(pointer_text, menu_size, (0, 255, 255))
                pointer_rect = pointer.get_rect(
                    midright=(text_rect.left - 20, text_rect.centery)
                )
                self.screen.blit(pointer, pointer_rect)
                
                pointer2_text = "<"
                pointer2 = render_text(pointer2_text, menu_size, (0, 255, 255))
                pointer2_rect = pointer2.get_rect(
                    midleft=(text_rect.right + 20, text_rect.centery)
                )
                self.screen.blit(pointer2, pointer2_rect)
            
            self.screen.blit(text, text_rect)
        
        hints = [
            "方向键/WASD: 选择选项",
            "Enter/空格: 确认选择"
        ]
        
        for i, hint in enumerate(hints):
            hint_text = render_text(hint, hint_size, (80, 80, 120))
            hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80 + i * 30))
            self.screen.blit(hint_text, hint_rect)
    
    def draw_level_selection(self):
        title_size = 56
        level_size = 48
        hint_size = 28
        
        title_text = "选择关卡"
        title = render_text(title_text, title_size, (0, 200, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        level_count = self.game_engine.level_manager.get_level_count()
        if level_count == 0:
            no_level_text = render_text("暂无关卡", 36, (200, 200, 200))
            no_level_rect = no_level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(no_level_text, no_level_rect)
            return
        
        cols = 3
        rows = (level_count + cols - 1) // cols
        
        start_x = (SCREEN_WIDTH - cols * 150) // 2
        start_y = 180
        spacing_x = 150
        spacing_y = 120
        
        for level_idx in range(level_count):
            col = level_idx % cols
            row = level_idx // cols
            
            x = start_x + col * spacing_x + 75
            y = start_y + row * spacing_y + 60
            
            is_selected = (level_idx == self.selected_level)
            
            if is_selected:
                pulse = math.sin(self.animation_time * 4) * 5
                rect = pygame.Rect(x - 50 + pulse, y - 50 + pulse, 100, 100)
                try:
                    pygame.draw.rect(self.screen, (0, 255, 255), rect, border_radius=10)
                except:
                    pygame.draw.rect(self.screen, (0, 255, 255), rect)
                inner_rect = pygame.Rect(x - 45, y - 45, 90, 90)
                try:
                    pygame.draw.rect(self.screen, (20, 40, 80), inner_rect, border_radius=8)
                except:
                    pygame.draw.rect(self.screen, (20, 40, 80), inner_rect)
            else:
                rect = pygame.Rect(x - 45, y - 45, 90, 90)
                try:
                    pygame.draw.rect(self.screen, (40, 50, 80), rect, border_radius=8)
                except:
                    pygame.draw.rect(self.screen, (40, 50, 80), rect)
            
            level_text_str = f"{level_idx + 1}"
            level_text = render_text(level_text_str, level_size, (255, 255, 255))
            level_rect = level_text.get_rect(center=(x, y))
            self.screen.blit(level_text, level_rect)
        
        hints = [
            "方向键/WASD: 选择关卡",
            "Enter/空格: 开始游戏",
            "ESC: 返回主菜单"
        ]
        
        for i, hint in enumerate(hints):
            hint_text = render_text(hint, hint_size, (80, 80, 120))
            hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100 + i * 30))
            self.screen.blit(hint_text, hint_rect)
