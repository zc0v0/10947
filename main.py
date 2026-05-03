import pygame
import sys
import traceback
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS

def main():
    try:
        pygame.init()
        
        if not pygame.font.get_init():
            pygame.font.init()
        
        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("时间暂停 - 科幻解谜实验室")
        clock = pygame.time.Clock()
        
        from utils.font_manager import FontManager
        FontManager.ensure_pygame_ready()
        
        from game.game_engine import GameEngine
        from ui.menu import Menu
        
        game_engine = GameEngine(screen)
        menu = Menu(screen, game_engine)
        
        current_state = "menu"
        
        print("游戏初始化完成！")
        print("操作说明:")
        print("  - 方向键/WASD: 移动")
        print("  - 空格键: 时间暂停/菜单确认")
        print("  - ESC: 返回菜单")
        print("  - R: 失败后重试")
        
        while True:
            try:
                dt = clock.tick(FPS) / 1000.0
                if dt > 0.1:
                    dt = 0.016
                
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    
                    try:
                        if current_state == "menu":
                            result = menu.handle_event(event)
                            if result == "play":
                                current_state = "playing"
                            elif result == "quit":
                                pygame.quit()
                                sys.exit()
                        elif current_state == "playing":
                            result = game_engine.handle_event(event)
                            if result == "menu":
                                current_state = "menu"
                    except Exception as e:
                        print(f"事件处理错误: {e}")
                        traceback.print_exc()
                
                try:
                    if current_state == "menu":
                        menu.update(dt)
                        menu.draw()
                    elif current_state == "playing":
                        game_engine.update(dt)
                        game_engine.draw()
                except Exception as e:
                    print(f"更新/绘制错误: {e}")
                    traceback.print_exc()
                    try:
                        screen.fill((20, 20, 40))
                        from utils.font_manager import render_text
                        error_text = render_text("游戏运行错误", 48, (255, 100, 100))
                        if error_text:
                            screen.blit(error_text, (SCREEN_WIDTH // 2 - error_text.get_width() // 2, 
                                                     SCREEN_HEIGHT // 2 - 50))
                        restart_text = render_text("按 ESC 返回菜单 或 R 重试", 28, (200, 200, 200))
                        if restart_text:
                            screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 
                                                       SCREEN_HEIGHT // 2 + 20))
                    except:
                        pass
                
                pygame.display.flip()
                
            except Exception as e:
                print(f"游戏循环错误: {e}")
                traceback.print_exc()
                try:
                    pygame.time.delay(100)
                except:
                    pass
    
    except Exception as e:
        print(f"游戏初始化失败: {e}")
        traceback.print_exc()
        try:
            pygame.quit()
        except:
            pass
        sys.exit(1)

if __name__ == "__main__":
    main()
