import pygame
import math
import random
from entities.entity import Entity
from entities.skeleton_archer import SkeletonArcher
from entities.projectile import Projectile
from entities.attack_animation import AttackAnimation
from constants import COLORS

class ZombieTitan(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 40)
        self.name = "ЗОМБИ-ТИТАН"
        self.level = 5
        self.hp = 1
        self.max_hp = 1
        self.damage = 70
        self.speed = 150
        self.exp_reward = 500
        
        # Фазы босса
        self.phase = 1
        self.phase_colors = {
            1: (100, 150, 100),  # Зеленый
            2: (150, 150, 50),   # Желто-зеленый
            3: (150, 100, 50),   # Оранжевый
            4: (150, 50, 50)     # Красный
        }
        
        # Атаки
        self.summon_cooldown = 4.0
        self.last_summon = 0
        self.poison_cooldown = 2.0
        self.last_poison = 0
        self.slam_cooldown = 2.5
        self.last_slam = 0
        
        # Дальности
        self.chase_range = 5000
        self.attack_range = 100
        
        # Анимация
        self.attacks = []
        
        # Для глаз (добавляем атрибут)
        self.player_pos = None  # Позиция игрока для глаз
        self.eye_target = None  # Цель для глаз
    
    def update(self, dt, player, projectiles, new_monsters):
        # Обновление анимаций
        for anim in self.attacks[:]:
            if not anim.update(dt):
                self.attacks.remove(anim)
        
        # Сохраняем позицию игрока для глаз
        self.player_pos = (player.x, player.y)
        self.eye_target = (player.x, player.y)  # Добавляем eye_target
        
        # Обновление фазы
        hp_percent = self.hp / self.max_hp
        old_phase = self.phase
        
        if hp_percent <= 0.7 and self.phase == 1:
            self.phase = 2
            self.speed = 180
            self.summon_cooldown = 4.0
            print("⚡ БОСС: Фаза 2 - Призыв скелетов!")
            
        elif hp_percent <= 0.4 and self.phase == 2:
            self.phase = 3
            self.speed = 200
            self.damage = 80
            print("⚡ БОСС: Фаза 3 - Ядовитые облака!")
            
        elif hp_percent <= 0.2 and self.phase == 3:
            self.phase = 4
            self.speed = 220
            self.damage = 100
            print("⚡ БОСС: Фаза 4 - ЯРОСТЬ!")
        
        # Если фаза изменилась - создаем анимацию
        if old_phase != self.phase:
            phase_anim = AttackAnimation(
                self.x, self.y,
                attack_type='boss_slam',
                color=self.phase_colors[self.phase]
            )
            self.attacks.append(phase_anim)
            print(f"🔥 БОСС переходит в фазу {self.phase}!")
        
        # Движение к игроку
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        
        if dist > self.attack_range:
            if dist > 0:
                self.vx = (dx / dist) * self.speed
                self.vy = (dy / dist) * self.speed
        else:
            self.vx = 0
            self.vy = 0
            
            # Ближняя атака
            player.take_damage(self.damage)
        
        super().update(dt)
        
        # Атаки в зависимости от фазы
        self.last_summon += dt
        self.last_poison += dt
        self.last_slam += dt
        
        # 1. Призыв скелетов-лучников
        if self.phase >= 2 and self.last_summon >= self.summon_cooldown:
            self.last_summon = 0
            count = 0 + self.phase
            
            # Анимация призыва
            summon_anim = AttackAnimation(
                self.x, self.y,
                attack_type='boss_slam',
                color=(150, 0, 150)
            )
            self.attacks.append(summon_anim)
            
            print(f"👥 БОСС призывает {count} скелетов!")
            for i in range(count):
                angle = random.random() * math.pi * 2
                spawn_x = self.x + math.cos(angle) * 150
                spawn_y = self.y + math.sin(angle) * 150
                archer = SkeletonArcher(spawn_x, spawn_y, self.level)
                new_monsters.append(archer)
        
        # 2. Ядовитое облако
        if self.phase >= 3 and self.last_poison >= self.poison_cooldown:
            self.last_poison = 0
            
            # Анимация яда
            poison_anim = AttackAnimation(
                self.x, self.y,
                attack_type='poison',
                color=(100, 255, 100)
            )
            self.attacks.append(poison_anim)
            
            print("💚 БОСС: Ядовитое облако!")
            for i in range(12):
                angle = (math.pi * 2 * i / 12) + random.random() * 0.3
                vx = math.cos(angle) * 350
                vy = math.sin(angle) * 350
                poison = Projectile(
                    self.x, self.y, vx, vy,
                    damage=self.damage // 2,
                    color=(100, 255, 100),
                    radius=12,
                    owner=self
                )
                projectiles.append(poison)
        
        # 3. Удар по земле
        if self.phase >= 2 and self.last_slam >= self.slam_cooldown and dist < 200:
            self.last_slam = 0
            
            # Анимация удара
            slam_anim = AttackAnimation(
                self.x, self.y,
                attack_type='boss_slam',
                color=(150, 50, 255)
            )
            self.attacks.append(slam_anim)
            
            print("💥 БОСС: Удар по земле!")
            for i in range(16):
                angle = math.pi * 2 * i / 16
                vx = math.cos(angle) * 320
                vy = math.sin(angle) * 320
                wave = Projectile(
                    self.x, self.y, vx, vy,
                    damage=self.damage,
                    color=(150, 150, 150),
                    radius=15,
                    owner=self
                )
                projectiles.append(wave)
    
    def draw(self, screen, camera):
        x, y = camera.world_to_screen(self.x, self.y)
        
        # Тело босса (цвет зависит от фазы)
        body_color = self.phase_colors.get(self.phase, (100, 50, 50))
        pygame.draw.circle(screen, body_color, (int(x), int(y)), self.radius)
        
        # Шрамы
        pygame.draw.line(screen, (150, 100, 100), (x - 30, y + 10), (x - 10, y + 25), 5)
        pygame.draw.line(screen, (150, 100, 100), (x + 10, y + 25), (x + 30, y + 10), 5)
        pygame.draw.line(screen, (150, 100, 100), (x - 20, y + 5), (x - 5, y + 15), 4)
        pygame.draw.line(screen, (150, 100, 100), (x + 5, y + 15), (x + 20, y + 5), 4)
        
        # Глаза (поворачиваются к игроку)
        if self.player_pos:
            target_x, target_y = camera.world_to_screen(self.player_pos[0], self.player_pos[1])
            
            dx = target_x - x
            dy = target_y - y
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 0:
                dx /= dist
                dy /= dist
            
            eye_offset = 20
            
            left_eye_x = int(x - eye_offset * 0.7 + dx * 5)
            left_eye_y = int(y - eye_offset * 0.5 + dy * 5)
            right_eye_x = int(x + eye_offset * 0.7 + dx * 5)
            right_eye_y = int(y - eye_offset * 0.5 + dy * 5)
            
            # Белки глаз (красные для босса)
            pygame.draw.circle(screen, (255, 100, 100), (left_eye_x, left_eye_y), 10)
            pygame.draw.circle(screen, (255, 100, 100), (right_eye_x, right_eye_y), 10)
            
            # Зрачки (черные, смотрят на игрока)
            left_pupil_x = int(left_eye_x + dx * 3)
            left_pupil_y = int(left_eye_y + dy * 3)
            right_pupil_x = int(right_eye_x + dx * 3)
            right_pupil_y = int(right_eye_y + dy * 3)
            
            pygame.draw.circle(screen, (0, 0, 0), (left_pupil_x, left_pupil_y), 5)
            pygame.draw.circle(screen, (0, 0, 0), (right_pupil_x, right_pupil_y), 5)
            
            # Блики
            pygame.draw.circle(screen, (255, 255, 255), (left_pupil_x - 2, left_pupil_y - 2), 2)
            pygame.draw.circle(screen, (255, 255, 255), (right_pupil_x - 2, right_pupil_y - 2), 2)
        
        # Полоска HP
        bar_width = 150
        bar_height = 15
        bar_x = x - bar_width // 2
        bar_y = y - self.radius - 30
        
        pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_width, bar_height))
        
        if self.phase == 1:
            hp_color = COLORS['green']
        elif self.phase == 2:
            hp_color = COLORS['yellow']
        elif self.phase == 3:
            hp_color = COLORS['orange']
        else:
            hp_color = COLORS['red']
        
        pygame.draw.rect(screen, hp_color, 
                        (bar_x, bar_y, int(bar_width * self.hp/self.max_hp), bar_height))
        
        # Имя и фаза
        name_font = pygame.font.Font(None, 30)
        name_text = name_font.render(f"{self.name} [Фаза {self.phase}]", True, COLORS['red'])
        name_rect = name_text.get_rect(center=(x, bar_y - 20))
        screen.blit(name_text, name_rect)
        
        # Рисуем анимации
        for anim in self.attacks:
            anim.draw(screen, camera)