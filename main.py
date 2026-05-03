import pygame
import sys
from config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from game.game_engine import GameEngine
from ui.menu import Menu

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("时间暂停 - 科幻解谜实验室")
    clock = pygame.time.Clock()
    
    game_engine = GameEngine(screen)
    menu = Menu(screen, game_engine)
    
    current_state = "menu"
    
    while True:
        dt = clock.tick(FPS) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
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
        
        if current_state == "menu":
            menu.update(dt)
            menu.draw()
        elif current_state == "playing":
            game_engine.update(dt)
            game_engine.draw()
        
        pygame.display.flip()

if __name__ == "__main__":
    main()
