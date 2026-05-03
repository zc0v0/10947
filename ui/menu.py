import pygame
from config import COLORS, SCREEN_WIDTH, SCREEN_HEIGHT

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
        if event.type == pygame.KEYDOWN:
            if self.level_selection:
                return self.handle_level_selection_event(event)
            else:
                return self.handle_main_menu_event(event)
        return None
    
    def handle_main_menu_event(self, event):
        if event.key == pygame.K_UP or event.key == pygame.K_w:
            self.selected_option = (self.selected_option - 1) % len(self.options)
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            self.selected_option = (self.selected_option + 1) % len(self.options)
        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            return self.select_option()
        return None
    
    def handle_level_selection_event(self, event):
        level_count = self.game_engine.level_manager.get_level_count()
        
        if event.key == pygame.K_ESCAPE:
            self.level_selection = False
            return None
        elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
            self.selected_level = (self.selected_level - 1) % level_count
        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
            self.selected_level = (self.selected_level + 1) % level_count
        elif event.key == pygame.K_UP or event.key == pygame.K_w:
            new_level = self.selected_level - 3
            if new_level >= 0:
                self.selected_level = new_level
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            new_level = self.selected_level + 3
            if new_level < level_count:
                self.selected_level = new_level
        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            self.game_engine.load_level(self.selected_level)
            return "play"
        
        return None
    
    def select_option(self):
        if self.selected_option == 0:
            self.game_engine.load_level(0)
            return "play"
        elif self.selected_option == 1:
            self.level_selection = True
            self.selected_level = 0
            return None
        elif self.selected_option == 2:
            return "quit"
        return None
    
    def update(self, dt):
        self.animation_time += dt
    
    def draw(self):
        self.screen.fill(COLORS['background'])
        
        if self.level_selection:
            self.draw_level_selection()
        else:
            self.draw_main_menu()
    
    def draw_main_menu(self):
        title_font = pygame.font.Font(None, 72)
        menu_font = pygame.font.Font(None, 48)
        hint_font = pygame.font.Font(None, 28)
        
        title = title_font.render("时间暂停", True, (0, 200, 255))
        subtitle = title_font.render("科幻解谜实验室", True, (100, 150, 200))
        
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 120))
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 200))
        
        glow_surface = pygame.Surface((SCREEN_WIDTH, 300), pygame.SRCALPHA)
        for i in range(5):
            alpha = 50 - i * 10
            pygame.draw.rect(
                glow_surface, 
                (0, 100, 200, alpha),
                (SCREEN_WIDTH // 2 - 300, 100 - i * 10, 600, 150 + i * 20),
                border_radius=10
            )
        self.screen.blit(glow_surface, (0, 0))
        
        self.screen.blit(title, title_rect)
        self.screen.blit(subtitle, subtitle_rect)
        
        start_y = 320
        spacing = 70
        
        for i, option in enumerate(self.options):
            color = (255, 255, 255) if i == self.selected_option else (100, 100, 150)
            
            if i == self.selected_option:
                import math
                pulse = math.sin(self.animation_time * 4) * 0.3 + 1.0
                text = menu_font.render(option, True, color)
                scale = int(52 * pulse)
                pulse_font = pygame.font.Font(None, scale)
                text = pulse_font.render(option, True, (0, 255, 255))
            else:
                text = menu_font.render(option, True, color)
            
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, start_y + i * spacing))
            
            if i == self.selected_option:
                pointer = menu_font.render(">", True, (0, 255, 255))
                pointer_rect = pointer.get_rect(
                    midright=(text_rect.left - 20, text_rect.centery)
                )
                self.screen.blit(pointer, pointer_rect)
                
                pointer2 = menu_font.render("<", True, (0, 255, 255))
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
            hint_text = hint_font.render(hint, True, (80, 80, 120))
            hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80 + i * 30))
            self.screen.blit(hint_text, hint_rect)
    
    def draw_level_selection(self):
        title_font = pygame.font.Font(None, 56)
        level_font = pygame.font.Font(None, 48)
        hint_font = pygame.font.Font(None, 28)
        
        title = title_font.render("选择关卡", True, (0, 200, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        level_count = self.game_engine.level_manager.get_level_count()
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
                import math
                pulse = math.sin(self.animation_time * 4) * 5
                rect = pygame.Rect(x - 50 + pulse, y - 50 + pulse, 100, 100)
                pygame.draw.rect(self.screen, (0, 255, 255), rect, border_radius=10)
                inner_rect = pygame.Rect(x - 45, y - 45, 90, 90)
                pygame.draw.rect(self.screen, (20, 40, 80), inner_rect, border_radius=8)
            else:
                rect = pygame.Rect(x - 45, y - 45, 90, 90)
                pygame.draw.rect(self.screen, (40, 50, 80), rect, border_radius=8)
            
            level_text = level_font.render(f"{level_idx + 1}", True, (255, 255, 255))
            level_rect = level_text.get_rect(center=(x, y))
            self.screen.blit(level_text, level_rect)
        
        hints = [
            "方向键/WASD: 选择关卡",
            "Enter/空格: 开始游戏",
            "ESC: 返回主菜单"
        ]
        
        for i, hint in enumerate(hints):
            hint_text = hint_font.render(hint, True, (80, 80, 120))
            hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100 + i * 30))
            self.screen.blit(hint_text, hint_rect)
