from config import TIME_PAUSE_DURATION, TIME_PAUSE_COOLDOWN

class TimeSystem:
    def __init__(self):
        self.is_time_paused = False
        self.is_on_cooldown = False
        self.time_pause_remaining = 0.0
        self.cooldown_remaining = 0.0
    
    def reset(self):
        self.is_time_paused = False
        self.is_on_cooldown = False
        self.time_pause_remaining = 0.0
        self.cooldown_remaining = 0.0
    
    def activate_time_pause(self):
        if self.is_time_paused or self.is_on_cooldown:
            return False
        
        self.is_time_paused = True
        self.time_pause_remaining = TIME_PAUSE_DURATION
        self.is_on_cooldown = False
        self.cooldown_remaining = 0.0
        return True
    
    def update(self, dt):
        try:
            if dt <= 0:
                dt = 0.001
            
            if self.is_time_paused:
                self.time_pause_remaining = max(0.0, self.time_pause_remaining - dt)
                if self.time_pause_remaining <= 0.0:
                    self.is_time_paused = False
                    self.time_pause_remaining = 0.0
                    self.is_on_cooldown = True
                    self.cooldown_remaining = TIME_PAUSE_COOLDOWN
            
            if self.is_on_cooldown:
                self.cooldown_remaining = max(0.0, self.cooldown_remaining - dt)
                if self.cooldown_remaining <= 0.0:
                    self.is_on_cooldown = False
                    self.cooldown_remaining = 0.0
        except Exception as e:
            print(f"时间系统更新错误: {e}")
