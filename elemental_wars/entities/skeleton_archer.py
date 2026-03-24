import pygame
import math
import random
from entities.entity import Entity
from entities.projectile import Projectile
from entities.attack_animation import AttackAnimation

class SkeletonArcher(Entity):
    def __init__(self, x, y, level=1):
        super().__init__(x, y, 16)
        self.name = "Скелет-лучник"
        self.level = level
        self.hp = 1
        self.max_hp = self.hp
        self.damage = 25 + level
        self.speed = 120
        self.exp_reward = 30 + level * 5
        
        self.attack_cooldown = 1
        self.last_shot = 0
        self.arrow_speed = 400
        self.chase_range = 4000
        self.attack_range = 3000
        self.preferred_distance = 200
        
        # Анимация
        self.attacks = []
        self.color = (220, 220, 220)
        
        # Для глаз
        self.player_pos = None
        
    def update(self, dt, player, projectiles):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        
        # Сохраняем позицию игрока для глаз
        self.player_pos = (player.x, player.y)
        
        # Обновление анимаций
        for anim in self.attacks[:]:
            if not anim.update(dt):
                self.attacks.remove(anim)
        
        # Движение (держат оптимальную дистанцию)
        if dist < self.preferred_distance:
            if dist > 0:
                self.vx = -(dx / dist) * self.speed * 0.7
                self.vy = -(dy / dist) * self.speed * 0.7
        elif dist > self.preferred_distance and dist < self.chase_range:
            if dist > 0:
                self.vx = (dx / dist) * self.speed * 0.5
                self.vy = (dy / dist) * self.speed * 0.5
        else:
            self.vx = 0
            self.vy = 0
        
        super().update(dt)
        
        # Стрельба
        self.last_shot += dt
        if self.last_shot >= self.attack_cooldown and dist < self.attack_range:
            self.last_shot = 0
            
            # АНИМАЦИЯ ВЫСТРЕЛА
            attack_anim = AttackAnimation(
                self.x, self.y,
                attack_type='ranged',
                direction=0,
                color=(128, 0, 32)
            )
            self.attacks.append(attack_anim)
            
            # Создаем стрелу
            if dist > 0:
                vx = (dx / dist) * self.arrow_speed
                vy = (dy / dist) * self.arrow_speed
            else:
                vx, vy = 0, 0
            
            arrow = Projectile(
                self.x, self.y, vx, vy,
                damage=self.damage,
                color=(128, 0, 32),
                radius=5,
                owner=self
            )
            projectiles.append(arrow)
    
    # ===== ДОБАВЛЯЕМ МЕТОД DRAW =====
    def draw(self, screen, camera):
        """Отрисовка скелета-лучника"""
        x, y = camera.world_to_screen(self.x, self.y)
        
        # Тело скелета
        pygame.draw.circle(screen, self.color, (int(x), int(y)), self.radius)
        
        # Глаза (красные, смотрят на игрока)
        if self.player_pos:
            target_x, target_y = camera.world_to_screen(self.player_pos[0], self.player_pos[1])
            
            dx = target_x - x
            dy = target_y - y
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 0:
                dx /= dist
                dy /= dist
            
            left_eye_x = int(x - 5 + dx * 2)
            left_eye_y = int(y - 3 + dy * 2)
            right_eye_x = int(x + 5 + dx * 2)
            right_eye_y = int(y - 3 + dy * 2)
            
            pygame.draw.circle(screen, (255, 0, 0), (left_eye_x, left_eye_y), 3)
            pygame.draw.circle(screen, (255, 0, 0), (right_eye_x, right_eye_y), 3)
            pygame.draw.circle(screen, (0, 0, 0), (left_eye_x, left_eye_y), 2)
            pygame.draw.circle(screen, (0, 0, 0), (right_eye_x, right_eye_y), 2)
        else:
            # Простые глаза, если нет позиции игрока
            pygame.draw.circle(screen, (255, 0, 0), (int(x - 5), int(y - 3)), 3)
            pygame.draw.circle(screen, (255, 0, 0), (int(x + 5), int(y - 3)), 3)
            pygame.draw.circle(screen, (0, 0, 0), (int(x - 5), int(y - 3)), 2)
            pygame.draw.circle(screen, (0, 0, 0), (int(x + 5), int(y - 3)), 2)
        
        # Лук
        pygame.draw.line(screen, (150, 100, 50), 
                        (x - 10, y), (x - 25, y - 10), 3)
        pygame.draw.line(screen, (150, 100, 50), 
                        (x - 10, y), (x - 25, y + 10), 3)
        pygame.draw.line(screen, (150, 100, 50), 
                        (x - 25, y - 10), (x - 25, y + 10), 2)
        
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
        text = font.render(self.name, True, (255, 255, 255))
        text_rect = text.get_rect(center=(x, bar_y - 8))
        
        # Фон для текста
        text_bg = pygame.Surface((text_rect.width + 4, text_rect.height + 2))
        text_bg.fill((0, 0, 0))
        text_bg.set_alpha(128)
        screen.blit(text_bg, (text_rect.x - 2, text_rect.y - 1))
        screen.blit(text, text_rect)
        
        # Рисуем анимации
        for anim in self.attacks:
            anim.draw(screen, camera)