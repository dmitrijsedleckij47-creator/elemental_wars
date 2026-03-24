import pygame
import math
from entities.entity import Entity

class AttackAnimation(Entity):
    """Визуальный эффект атаки монстра"""
    def __init__(self, x, y, attack_type='melee', direction=0, color=(255, 100, 100)):
        super().__init__(x, y, 20)
        self.attack_type = attack_type
        self.direction = direction  # 0-3: вниз, влево, вправо, вверх
        self.color = color
        self.lifetime = 0.3  # Анимация длится 0.3 секунды
        self.time_alive = 0
        
    def update(self, dt):
        self.time_alive += dt
        return self.time_alive < self.lifetime
    
    def draw(self, screen, camera):
        x, y = camera.world_to_screen(self.x, self.y)
        alpha = int(255 * (1 - self.time_alive / self.lifetime))
        
        if self.attack_type == 'melee':
            # Рисуем "следы от когтей"
            points = []
            if self.direction == 0:  # Вниз
                points = [(x-15, y-5), (x, y+20), (x+15, y-5)]
            elif self.direction == 1:  # Влево
                points = [(x+5, y-15), (x-20, y), (x+5, y+15)]
            elif self.direction == 2:  # Вправо
                points = [(x-5, y-15), (x+20, y), (x-5, y+15)]
            else:  # Вверх
                points = [(x-15, y+5), (x, y-20), (x+15, y+5)]
            
            # Рисуем линии атаки
            for i in range(len(points)):
                start = points[i]
                end = points[(i+1) % len(points)]
                color_with_alpha = (*self.color[:3], alpha)
                # ПРОЗРАЧНАЯ ПОВЕРХНОСТЬ
                line_surf = pygame.Surface((abs(end[0]-start[0])+10, abs(end[1]-start[1])+10), pygame.SRCALPHA)
                pygame.draw.line(line_surf, color_with_alpha, 
                               (start[0]-x+5, start[1]-y+5), 
                               (end[0]-x+5, end[1]-y+5), 
                               max(1, int(5 * (1 - self.time_alive/self.lifetime))))
                screen.blit(line_surf, (min(start[0], end[0])-5, min(start[1], end[1])-5))
        
        elif self.attack_type == 'ranged':
            # Рисуем "волну" для дальних атак
            radius = 30 * (1 - self.time_alive / self.lifetime)
            surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
            color_with_alpha = (*self.color[:3], alpha)
            pygame.draw.circle(surf, color_with_alpha, (radius, radius), radius, 2)
            screen.blit(surf, (x - radius, y - radius))
        
        elif self.attack_type == 'poison':
            # Ядовитое облако
            radius = 40 * (1 - self.time_alive / self.lifetime * 0.5)
            for i in range(3):
                r = radius - i*5
                if r > 0:
                    alpha_i = alpha - i*50
                    color_with_alpha = (*self.color[:3], max(0, alpha_i))
                    surf = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
                    pygame.draw.circle(surf, color_with_alpha, (r, r), r, 2)
                    screen.blit(surf, (x - r, y - r))
        
        elif self.attack_type == 'boss_slam':
            # Ударная волна для босса
            radius = 60 * (1 - self.time_alive / self.lifetime * 0.3)
            for i in range(4):
                r = radius - i*8
                if r > 0:
                    alpha_i = alpha - i*40
                    color_with_alpha = (*self.color[:3], max(0, alpha_i))
                    surf = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
                    pygame.draw.circle(surf, color_with_alpha, (r, r), r, 3)
                    screen.blit(surf, (x - r, y - r))