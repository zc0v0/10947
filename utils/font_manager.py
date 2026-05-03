import pygame
import os
import sys

class FontManager:
    _instance = None
    _pygame_initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.fonts = {}
        self._default_font_name = None
    
    @classmethod
    def ensure_pygame_ready(cls):
        if not cls._pygame_initialized:
            try:
                if not pygame.font.get_init():
                    pygame.font.init()
                cls._pygame_initialized = True
            except Exception as e:
                print(f"字体系统初始化失败: {e}")
    
    def _find_chinese_font(self):
        self.ensure_pygame_ready()
        
        common_fonts = [
            "msyh.ttc",
            "simhei.ttf",
            "simsun.ttc",
            "simkai.ttf",
            "STHeiti Medium.ttc",
            "PingFang SC.ttc",
            "NotoSansCJKsc-Regular.otf",
        ]
        
        if sys.platform == "win32":
            font_paths = [
                os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", font)
                for font in common_fonts
            ]
        elif sys.platform == "darwin":
            font_paths = [
                "/System/Library/Fonts/STHeiti Medium.ttc",
                "/Library/Fonts/SimHei.ttf",
            ]
        else:
            font_paths = [
                "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
                "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    test_font = pygame.font.Font(font_path, 12)
                    test_surface = test_font.render("测试", True, (255, 255, 255))
                    if test_surface.get_width() > 0:
                        self._default_font_name = font_path
                        return
                except:
                    continue
        
        self._default_font_name = None
    
    def _ensure_fonts_ready(self):
        if self._default_font_name is None and not hasattr(self, '_font_search_done'):
            self._find_chinese_font()
            self._font_search_done = True
    
    def get_font(self, size):
        self.ensure_pygame_ready()
        self._ensure_fonts_ready()
        
        if size in self.fonts:
            return self.fonts[size]
        
        try:
            if self._default_font_name:
                font = pygame.font.Font(self._default_font_name, size)
            else:
                font = pygame.font.SysFont(None, size)
        except:
            try:
                font = pygame.font.Font(None, size)
            except:
                font = None
        
        if font is None:
            font = pygame.font.Font(None, size)
        
        self.fonts[size] = font
        return font
    
    def render(self, text, size, color, antialias=True):
        try:
            font = self.get_font(size)
            try:
                return font.render(str(text), antialias, color)
            except:
                try:
                    fallback_font = pygame.font.Font(None, size)
                    return fallback_font.render(str(text), antialias, color)
                except:
                    return None
        except Exception as e:
            print(f"渲染文本失败: {e}")
            return None

_font_manager_instance = None

def get_font_manager():
    global _font_manager_instance
    if _font_manager_instance is None:
        _font_manager_instance = FontManager()
    return _font_manager_instance

def get_font(size):
    return get_font_manager().get_font(size)

def render_text(text, size, color, antialias=True):
    result = get_font_manager().render(text, size, color, antialias)
    if result is None:
        try:
            FontManager.ensure_pygame_ready()
            fallback = pygame.font.Font(None, size)
            return fallback.render(str(text), antialias, color)
        except:
            pass
    return result
