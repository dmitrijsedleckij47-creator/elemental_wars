import pygame
import math
import random
from entities.entity import Entity
from entities.attack_animation import AttackAnimation

class SkeletonWarrior(Entity):
    def __init__(self, x, y, level=1):
        super().__init__(x, y, 16)
        self.name = "Скелет-воин"
        self.level = level
        self.hp = 1
        self.max_hp = self.hp
        self.damage = 15 + level
        self.speed = 200
        self.exp_reward = 40 + level * 3
        
        self.attack_cooldown = 1.5
        self.last_attack = 0
        self.chase_range = 3000
        self.attack_range = 35
        
        # Анимации
        self.attacks = []
        self.color = (180, 180, 180)
        
        # Для глаз
        self.player_pos = None
        
        # Анимации появления и смерти
        self.spawn_animation_frame = 0
        self.spawn_animation_duration = 0.5
        self.spawn_animation_timer = 0
        self.is_spawning = True
        
        self.death_animation_frame = 0
        self.death_animation_duration = 0.5
        self.death_animation_timer = 0
        self.is_dying = False
        self.remove_after_death = False
    
    def update(self, dt, player, projectiles=None):
        # Обновление анимации появления
        if self.is_spawning:
            self.spawn_animation_timer += dt
            if self.spawn_animation_timer >= self.spawn_animation_duration:
                self.is_spawning = False
            return
        
        # Обновление анимации смерти
        if self.is_dying:
            self.death_animation_timer += dt
            if self.death_animation_timer >= self.death_animation_duration:
                self.remove_after_death = True
            return
        
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        
        self.player_pos = (player.x, player.y)
        
        for anim in self.attacks[:]:
            if not anim.update(dt):
                self.attacks.remove(anim)
        
        # Движение к игроку
        if dist < self.attack_range:
            self.vx = 0
            self.vy = 0
            self.last_attack += dt
            if self.last_attack >= self.attack_cooldown:
                self.last_attack = 0
                player.take_damage(self.damage)
                
                # Анимация атаки
                if abs(dx) > abs(dy):
                    direction = 1 if dx < 0 else 2
                else:
                    direction = 0 if dy < 0 else 3
                
                attack_anim = AttackAnimation(
                    player.x, player.y,
                    attack_type='melee',
                    direction=direction,
                    color=self.color
                )
                self.attacks.append(attack_anim)
                
        elif dist < self.chase_range:
            if dist > 0:
                self.vx = (dx / dist) * self.speed
                self.vy = (dy / dist) * self.speed
        else:
            self.vx = 0
            self.vy = 0
        
        super().update(dt)
    
    def take_damage(self, damage):
        """Получение урона с анимацией смерти"""
        if self.is_spawning or self.is_dying:
            return 0
        
        self.hp -= damage
        if self.hp <= 0:
            self.hp = 0
            self.is_dying = True
            self.death_animation_timer = 0
        return damage
    
    def draw(self, screen, camera):
        x, y = camera.world_to_screen(self.x, self.y)
        
        # Анимация появления
        if self.is_spawning:
            alpha = int(255 * (self.spawn_animation_timer / self.spawn_animation_duration))
            pygame.draw.circle(screen, (100, 100, 100, alpha), (int(x), int(y)), self.radius)
            return
        
        # Анимация смерти
        if self.is_dying:
            alpha = int(255 * (1 - self.death_animation_timer / self.death_animation_duration))
            pygame.draw.circle(screen, (100, 100, 100, alpha), (int(x), int(y)), self.radius)
            return
        
        # Тело воина
        pygame.draw.circle(screen, self.color, (int(x), int(y)), self.radius)
        
        # Шлем
        pygame.draw.rect(screen, (150, 150, 150), (int(x - 8), int(y - 12), 16, 10))
        
        # Глаза (красные)
        if self.player_pos:
            target_x, target_y = camera.world_to_screen(self.player_pos[0], self.player_pos[1])
            
            dx = target_x - x
            dy = target_y - y
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 0:
                dx /= dist
                dy /= dist
            
            left_eye_x = int(x - 4 + dx * 2)
            left_eye_y = int(y - 4 + dy * 2)
            right_eye_x = int(x + 4 + dx * 2)
            right_eye_y = int(y - 4 + dy * 2)
            
            pygame.draw.circle(screen, (255, 0, 0), (left_eye_x, left_eye_y), 2)
            pygame.draw.circle(screen, (255, 0, 0), (right_eye_x, right_eye_y), 2)
        
        # Меч
        pygame.draw.line(screen, (200, 200, 200), (x + 10, y - 5), (x + 25, y - 15), 3)
        
        # Полоска HP
        bar_width = 40
        bar_height = 4
        bar_x = x - bar_width // 2
        bar_y = y - self.radius - 8
        
        pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(screen, (220, 50, 50), 
                        (bar_x, bar_y, int(bar_width * self.hp/self.max_hp), bar_height))
        
        # Имя
        font = pygame.font.Font(None, 16)
        name_surf = font.render(self.name, True, (255, 255, 255))
        name_rect = name_surf.get_rect(center=(x, bar_y - 8))
        screen.blit(name_surf, name_rect)
        
        # Анимации атаки
        for anim in self.attacks:
            anim.draw(screen, camera)