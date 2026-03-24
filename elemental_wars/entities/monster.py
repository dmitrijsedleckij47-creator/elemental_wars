import math
import random
import pygame
from entities.entity import Entity
from entities.attack_animation import AttackAnimation
from systems.sprite_manager import sprite_manager

class Monster(Entity):
    def __init__(self, x, y, name, level=1):
        super().__init__(x, y, 16)
        self.name = name
        self.level = level
        self.hp = 30 + level * 10
        self.max_hp = self.hp
        self.damage = 5 + level
        self.speed = 150
        self.exp_reward = 10000 + level * 2
        self.element = random.choice(['fire', 'water', 'lightning', 'neutral'])
        self.attack_cooldown = 0.5
        self.last_attack = 0
        self.chase_range = 4000
        self.attack_range = 40
        
        # Анимация
        self.attacks = []
        
        # Спрайт
        self.sprite = sprite_manager.get_monster_sprite(name, self.element)
        
        # Для глаз
        self.player_pos = None
        
    def update(self, dt, player, projectiles=None):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        
        # Сохраняем позицию игрока для глаз
        self.player_pos = (player.x, player.y)
        
        # Обновление анимаций
        for anim in self.attacks[:]:
            if not anim.update(dt):
                self.attacks.remove(anim)
        
        if dist < self.attack_range:
            # АТАКА
            self.vx = 0
            self.vy = 0
            self.last_attack += dt
            if self.last_attack >= self.attack_cooldown:
                self.last_attack = 0
                
                # Наносим урон игроку
                player.take_damage(self.damage)
                
                # Определяем направление к игроку
                if abs(dx) > abs(dy):
                    direction = 1 if dx < 0 else 2
                else:
                    direction = 0 if dy < 0 else 3
                
                # Создаем анимацию
                attack_anim = AttackAnimation(
                    player.x, player.y,
                    attack_type='melee',
                    direction=direction,
                    color=self.get_attack_color()
                )
                self.attacks.append(attack_anim)
                
        elif dist < self.chase_range:
            # ПРЕСЛЕДОВАНИЕ
            if dist > 0:
                self.vx = (dx / dist) * self.speed
                self.vy = (dy / dist) * self.speed
        else:
            # СТОИМ
            self.vx = 0
            self.vy = 0
        
        super().update(dt)
    
    def get_attack_color(self):
        """Цвет атаки в зависимости от элемента"""
        colors = {
            'fire': (255, 100, 0),
            'water': (0, 150, 255),
            'lightning': (255, 255, 100),
            'neutral': (255, 80, 80)
        }
        return colors.get(self.element, (255, 80, 80))
    
    def draw(self, screen, camera):
        """Полная отрисовка монстра со спрайтом, глазами и HP баром"""
        x, y = camera.world_to_screen(self.x, self.y)

        # ===== 1. РИСУЕМ СПРАЙТ =====
        if self.sprite:
            # Рисуем спрайт по центру
            sprite_rect = self.sprite.get_rect(center=(int(x), int(y)))
            screen.blit(self.sprite, sprite_rect)
        else:
            # Если нет спрайта - рисуем круг с цветом элемента
            color = self.get_attack_color()
            pygame.draw.circle(screen, color, (int(x), int(y)), self.radius)

            # Базовая мордочка
            pygame.draw.circle(screen, (255, 255, 255), (int(x - 5), int(y - 4)), 3)
            pygame.draw.circle(screen, (255, 255, 255), (int(x + 5), int(y - 4)), 3)
            pygame.draw.circle(screen, (0, 0, 0), (int(x - 5), int(y - 4)), 2)
            pygame.draw.circle(screen, (0, 0, 0), (int(x + 5), int(y - 4)), 2)
            pygame.draw.arc(screen, (0, 0, 0), (x-8, y-2, 16, 10), 0, math.pi, 2)

        # ===== 2. РИСУЕМ ГЛАЗА :) =====
        if self.player_pos:
            target_x, target_y = camera.world_to_screen(self.player_pos[0], self.player_pos[1])
            self.draw_eyes(screen, x, y, (target_x, target_y))

        # ===== 3. РИСУЕМ HP БАР =====
        self.draw_hp_bar(screen, x, y)

        # ===== 4. РИСУЕМ ИМЯ И УРОВЕНЬ =====
        font = pygame.font.Font(None, 16)
        text = font.render(f"{self.name} Lv.{self.level}", True, (255, 255, 255))
        text_rect = text.get_rect(center=(x, y - self.radius - 21))

        # Фон для текста
        text_bg = pygame.Surface((text_rect.width + 4, text_rect.height + 2))
        text_bg.fill((0, 0, 0))
        text_bg.set_alpha(128)
        screen.blit(text_bg, (text_rect.x - 2, text_rect.y - 1))
        screen.blit(text, text_rect)

        # ===== 5. РИСУЕМ АНИМАЦИИ АТАКИ =====
        for anim in self.attacks:
            anim.draw(screen, camera)

    def draw_eyes(self, screen, x, y, target_pos):
        """Отрисовка глаз, смотрящих на цель"""
        dx = target_pos[0] - x
        dy = target_pos[1] - y
        dist = math.sqrt(dx*dx + dy*dy)

        if dist > 0:
            dx /= dist
            dy /= dist

        # Позиции глаз (зависят от размера монстра)
        eye_offset = max(4, self.radius // 3)
        eye_size = max(2, self.radius // 5)

        left_eye_x = int(x - eye_offset + dx * 2)
        left_eye_y = int(y - 3 + dy * 2)
        right_eye_x = int(x + eye_offset + dx * 2)
        right_eye_y = int(y - 3 + dy * 2)

        # Белки глаз
        pygame.draw.circle(screen, (255, 255, 255), (left_eye_x, left_eye_y), eye_size)
        pygame.draw.circle(screen, (255, 255, 255), (right_eye_x, right_eye_y), eye_size)

        # Зрачки (цвет зависит от типа монстра)
        pupil_color = (0, 0, 0)
        if 'босс' in self.name.lower() or 'титан' in self.name.lower():
            pupil_color = (255, 0, 0)
        elif 'скелет' in self.name.lower():
            pupil_color = (255, 0, 0)

        pygame.draw.circle(screen, pupil_color, 
                          (int(left_eye_x + dx), int(left_eye_y + dy)), max(1, eye_size//2))
        pygame.draw.circle(screen, pupil_color, 
                          (int(right_eye_x + dx), int(right_eye_y + dy)), max(1, eye_size//2))

    def draw_hp_bar(self, screen, x, y):
        """Отрисовка полоски здоровья"""
        bar_width = 40
        bar_height = 4
        bar_x = x - bar_width // 2
        bar_y = y - self.radius - 8

        # Фон
        pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_width, bar_height))

        # Здоровье
        hp_percent = self.hp / self.max_hp
        hp_color = (220, 50, 50)
        if hp_percent > 0.6:
            hp_color = (50, 220, 50)
        elif hp_percent > 0.3:
            hp_color = (220, 220, 50)

        pygame.draw.rect(screen, hp_color, 
                        (bar_x, bar_y, int(bar_width * hp_percent), bar_height))

        # Рамка
        pygame.draw.rect(screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 1)