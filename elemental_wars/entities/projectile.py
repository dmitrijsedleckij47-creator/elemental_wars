import pygame
from entities.entity import Entity
from constants import COLORS

class Projectile(Entity):
    def __init__(self, x, y, vx, vy, damage, color, radius, owner):
        super().__init__(x, y, radius)
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.color = color
        self.owner = owner
        self.lifetime = 3
        self.time_alive = 0
        self.trail_positions = []
        self.trail_length = 5
        
    def update(self, dt):
        self.trail_positions.append((self.x, self.y))
        if len(self.trail_positions) > self.trail_length:
            self.trail_positions.pop(0)
        
        super().update(dt)
        self.time_alive += dt
        return self.time_alive < self.lifetime
    
    def draw(self, screen, camera):
        # Рисуем хвост
        for i, pos in enumerate(self.trail_positions):
            alpha = int(200 * (i / len(self.trail_positions)))
            trail_x, trail_y = camera.world_to_screen(pos[0], pos[1])
            trail_radius = int(self.radius * (i / len(self.trail_positions)))
            if trail_radius > 0:
                color_with_alpha = (*self.color, alpha)
                trail_surf = pygame.Surface((trail_radius*2, trail_radius*2), pygame.SRCALPHA)
                pygame.draw.circle(trail_surf, color_with_alpha, 
                                 (trail_radius, trail_radius), trail_radius)
                screen.blit(trail_surf, (trail_x - trail_radius, trail_y - trail_radius))
        
        # Рисуем саму пулю
        x, y = camera.world_to_screen(self.x, self.y)
        pygame.draw.circle(screen, self.color, (int(x), int(y)), self.radius)
        
        # Блик
        highlight_x = int(x - self.radius * 0.3)
        highlight_y = int(y - self.radius * 0.3)
        pygame.draw.circle(screen, COLORS['white'], (highlight_x, highlight_y), self.radius // 3)