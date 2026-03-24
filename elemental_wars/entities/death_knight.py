import pygame
import math
import random
from entities.entity import Entity
from entities.skeleton_warrior import SkeletonWarrior
from entities.projectile import Projectile
from entities.attack_animation import AttackAnimation
from constants import COLORS, WINDOW_WIDTH, WINDOW_HEIGHT

class DeathKnight(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 55)
        self.name = "РЫЦАРЬ СМЕРТИ"
        self.level = 10
        self.hp = 4000
        self.max_hp = 4000
        self.damage = 60
        self.speed = 100
        self.exp_reward = 1000
        
        # Фазы
        self.phase = 1
        self.phase_colors = {
            1: (80, 80, 140),
            2: (120, 80, 160),
            3: (160, 80, 180),
            4: (200, 50, 100)
        }
        
        # Кулдауны способностей
        self.scythe_cooldown = 3.0
        self.last_scythe = 0
        self.summon_cooldown = 7.0
        self.last_summon = 0
        self.wave_cooldown = 4.0
        self.last_wave = 0
        self.shield_cooldown = 12.0
        self.last_shield = 0
        self.teleport_cooldown = 10.0
        self.last_teleport = 0
        self.dark_rain_cooldown = 10.0
        self.last_dark_rain = 0
        self.soul_steal_cooldown = 15.0
        self.last_soul_steal = 0
        
        self.chase_range = 450
        self.attack_range = 90
        
        # Состояния
        self.attacks = []
        self.player_pos = None
        self.shield_active = False
        self.shield_time = 0
        self.shield_radius = 80
        
        self.scythe_swing = False
        self.scythe_swing_timer = 0
        self.scythe_swing_angle = 0
        
        self.teleport_effect = False
        self.teleport_timer = 0
        self.teleport_target = None
        
        self.is_dying = False
        self.death_timer = 0
        self.death_particles = []
        
        self.shield_particles = []
        self.dark_rain_particles = []
        self.aura_particles = []
        self.look_angle = 0
        
        self.glow_intensity = 0
        self.rage_mode = False
        
        self.create_aura()
    
    def create_aura(self):
        """Создание ауры вокруг босса"""
        for i in range(60):
            angle = random.uniform(0, 2 * math.pi)
            radius = random.uniform(40, 75)
            speed = random.uniform(0.5, 2.5)
            self.aura_particles.append({
                'angle': angle,
                'radius': radius,
                'speed': speed,
                'offset': random.uniform(0, 2 * math.pi)
            })
    
    def update_aura(self, dt):
        """Обновление ауры"""
        for p in self.aura_particles:
            p['angle'] += p['speed'] * dt
            if p['angle'] > 2 * math.pi:
                p['angle'] -= 2 * math.pi
    
    def teleport(self, player):
        """Телепортация на безопасное расстояние от игрока"""
        self.teleport_effect = True
        self.teleport_timer = 0.4
        
        attempts = 0
        valid_position = False
        distance = 250
        
        while not valid_position and attempts < 15:
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(200, 400)
            new_x = player.x + math.cos(angle) * distance
            new_y = player.y + math.sin(angle) * distance
            
            check_dist = math.sqrt((new_x - player.x)**2 + (new_y - player.y)**2)
            if check_dist >= 150 and check_dist <= 450:
                valid_position = True
                self.x = new_x
                self.y = new_y
                break
            attempts += 1
        
        if not valid_position:
            angle = random.uniform(0, 2 * math.pi)
            self.x = player.x + math.cos(angle) * 300
            self.y = player.y + math.sin(angle) * 300
        
        self.x = max(80, min(1920, self.x))
        self.y = max(80, min(1920, self.y))
        
        for i in range(40):
            self.shield_particles.append({
                'x': self.x + random.uniform(-60, 60),
                'y': self.y + random.uniform(-60, 60),
                'life': random.uniform(0.5, 1.2)
            })
    
    def dark_rain(self, player, projectiles):
        """Темный дождь - снаряды падают сверху"""
        for i in range(14):
            angle = random.uniform(-math.pi/3, math.pi/3)
            distance = random.uniform(200, 380)
            target_x = player.x + math.cos(angle) * distance
            target_y = player.y - 80
            target_x = max(50, min(1950, target_x))
            
            vx = 0
            vy = 320
            dark_bolt = Projectile(
                target_x, target_y - 200, vx, vy,
                damage=self.damage // 2,
                color=(100, 50, 150),
                radius=12,
                owner=self
            )
            projectiles.append(dark_bolt)
            
            self.dark_rain_particles.append({
                'x': target_x,
                'y': target_y - 200,
                'life': 1.0
            })
    
    def soul_steal(self, player):
        """Кража души - восстанавливает HP"""
        damage = self.damage
        player.take_damage(damage)
        self.hp = min(self.max_hp, self.hp + damage // 2)
        
        for i in range(25):
            self.shield_particles.append({
                'x': player.x + random.uniform(-40, 40),
                'y': player.y + random.uniform(-40, 40),
                'life': random.uniform(0.5, 1.0)
            })
    
    def update_shield_particles(self, dt):
        """Обновление частиц щита"""
        self.shield_particles = []
        for i in range(45):
            ang = random.uniform(0, 2 * math.pi)
            d = random.uniform(50, self.shield_radius)
            x = self.x + math.cos(ang) * d
            y = self.y + math.sin(ang) * d
            self.shield_particles.append({'x': x, 'y': y, 'life': random.uniform(0.5, 1.0)})
    
    def take_damage(self, damage):
        if self.shield_active:
            damage = damage // 2
        return super().take_damage(damage)
    
    def update(self, dt, player, projectiles, new_monsters):
        # Анимации
        for a in self.attacks[:]:
            if not a.update(dt):
                self.attacks.remove(a)
        
        self.update_aura(dt)
        self.glow_intensity = 0.5 + 0.3 * math.sin(pygame.time.get_ticks() / 300)
        
        # Взмах косы
        if self.scythe_swing:
            self.scythe_swing_timer += dt
            self.scythe_swing_angle = self.scythe_swing_timer * 20
            if self.scythe_swing_timer >= 0.4:
                self.scythe_swing = False
                self.scythe_swing_timer = 0
        
        # Телепортация эффект
        if self.teleport_effect:
            self.teleport_timer -= dt
            if self.teleport_timer <= 0:
                self.teleport_effect = False
        
        # Смерть
        if self.hp <= 0 and not self.is_dying:
            self.is_dying = True
            self.death_timer = 0
            for i in range(80):
                angle = random.uniform(0, 2 * math.pi)
                speed = random.uniform(100, 300)
                self.death_particles.append({
                    'x': self.x + random.uniform(-80, 80),
                    'y': self.y + random.uniform(-80, 80),
                    'vx': math.cos(angle) * speed,
                    'vy': math.sin(angle) * speed - 200,
                    'life': random.uniform(0.8, 1.5),
                    'color': random.choice([(255,0,0), (150,0,150), (100,0,100)])
                })
        
        if self.is_dying:
            self.death_timer += dt
            for p in self.death_particles:
                p['x'] += p['vx'] * dt
                p['y'] += p['vy'] * dt
                p['life'] -= dt
            self.death_particles = [p for p in self.death_particles if p['life'] > 0]
            if self.death_timer >= 2.5:
                return
            return
        
        self.player_pos = (player.x, player.y)
        
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        if dx != 0 or dy != 0:
            self.look_angle = math.atan2(dy, dx)
        
        # Фазы
        hp_percent = self.hp / self.max_hp
        old_phase = self.phase
        
        if hp_percent <= 0.7 and self.phase == 1:
            self.phase = 2
            self.speed = 115
            self.damage = 70
            for i in range(40):
                self.shield_particles.append({
                    'x': self.x + random.uniform(-60, 60),
                    'y': self.y + random.uniform(-60, 60),
                    'life': random.uniform(0.5, 1.0)
                })
        
        elif hp_percent <= 0.4 and self.phase == 2:
            self.phase = 3
            self.speed = 125
            self.damage = 80
            self.rage_mode = True
            wave = Projectile(self.x, self.y, 0, 0, 30, (200, 0, 200), 40, self)
            projectiles.append(wave)
            for i in range(60):
                angle = random.uniform(0, 2 * math.pi)
                self.death_particles.append({
                    'x': self.x, 'y': self.y,
                    'vx': math.cos(angle) * 150,
                    'vy': math.sin(angle) * 150,
                    'life': 0.5,
                    'color': (150, 0, 150)
                })
        
        elif hp_percent <= 0.2 and self.phase == 3:
            self.phase = 4
            self.speed = 145
            self.damage = 90
            for i in range(80):
                angle = random.uniform(0, 2 * math.pi)
                self.death_particles.append({
                    'x': self.x, 'y': self.y,
                    'vx': math.cos(angle) * 200,
                    'vy': math.sin(angle) * 200,
                    'life': 0.8,
                    'color': (200, 0, 0)
                })
        
        if old_phase != self.phase:
            a = AttackAnimation(self.x, self.y, 'boss_slam', color=self.phase_colors[self.phase])
            self.attacks.append(a)
            for i in range(8):
                angle = i * math.pi * 2 / 8
                vx = math.cos(angle) * 300
                vy = math.sin(angle) * 300
                shock = Projectile(self.x, self.y, vx, vy, 20, (200, 100, 200), 15, self)
                projectiles.append(shock)
        
        # энерго щит
        if self.shield_active:
            self.shield_time -= dt
            if self.shield_time <= 0:
                self.shield_active = False
            else:
                self.update_shield_particles(dt)
        
        # Дождь частицы
        for p in self.dark_rain_particles[:]:
            p['life'] -= dt
            if p['life'] <= 0:
                self.dark_rain_particles.remove(p)
        
        # Движение
        if dist > self.attack_range:
            if dist > 0:
                self.vx = (dx / dist) * self.speed
                self.vy = (dy / dist) * self.speed
        else:
            self.vx = 0
            self.vy = 0
        
        super().update(dt)
        
        # Кулдауны
        self.last_scythe += dt
        self.last_summon += dt
        self.last_wave += dt
        self.last_shield += dt
        self.last_teleport += dt
        self.last_dark_rain += dt
        self.last_soul_steal += dt
        
        # Удар косой
        if self.last_scythe >= self.scythe_cooldown and dist < self.attack_range + 70:
            self.last_scythe = 0
            self.scythe_swing = True
            player.take_damage(self.damage)
            for i in range(3):
                offset = i * 15
                a = AttackAnimation(
                    self.x + math.cos(self.look_angle) * (70 + offset),
                    self.y + math.sin(self.look_angle) * (70 + offset),
                    'boss_slam',
                    color=(200, 0, 200)
                )
                self.attacks.append(a)
        
        # Волна тьмы
        if self.last_wave >= self.wave_cooldown and dist < 400:
            self.last_wave = 0
            if dist > 0:
                vx = (dx / dist) * 700
                vy = (dy / dist) * 700
            else:
                vx = vy = 0
            for i in range(2):
                offset = i * 15
                w = Projectile(
                    self.x + math.cos(self.look_angle) * (50 + offset),
                    self.y + math.sin(self.look_angle) * (50 + offset),
                    vx, vy,
                    self.damage,
                    (180, 50, 220),
                    22,
                    self
                )
                projectiles.append(w)
            a = AttackAnimation(self.x, self.y, 'boss_slam', color=(180, 50, 220))
            self.attacks.append(a)
        
        # Призыв воинов
        if self.last_summon >= self.summon_cooldown:
            self.last_summon = 0
            count = 2 + (self.phase // 2)
            a = AttackAnimation(self.x, self.y, 'boss_slam', color=(100, 0, 100))
            self.attacks.append(a)
            for i in range(20):
                angle = random.uniform(0, 2 * math.pi)
                self.shield_particles.append({
                    'x': self.x + math.cos(angle) * 80,
                    'y': self.y + math.sin(angle) * 80,
                    'life': random.uniform(0.5, 1.0)
                })
            for i in range(count):
                ang = random.random() * 2 * math.pi
                sx = self.x + math.cos(ang) * 120
                sy = self.y + math.sin(ang) * 120
                warrior = SkeletonWarrior(sx, sy, self.level)
                new_monsters.append(warrior)
        
        # Энергетическое поле
        if self.phase >= 2 and self.last_shield >= self.shield_cooldown:
            self.last_shield = 0
            self.shield_active = True
            self.shield_time = 5.0
            self.shield_particles = []
            a = AttackAnimation(self.x, self.y, 'boss_slam', color=(100, 200, 255))
            self.attacks.append(a)
        
        # Телепортация НЕ в игрока(желательно)
        if self.phase >= 2 and self.last_teleport >= self.teleport_cooldown:
            if dist > 120 and dist < 550:
                self.last_teleport = 0
                self.teleport(player)
        
        # Темный дождь
        if self.phase >= 3 and self.last_dark_rain >= self.dark_rain_cooldown:
            self.last_dark_rain = 0
            self.dark_rain(player, projectiles)
        
        # Кража души
        if self.phase >= 3 and self.last_soul_steal >= self.soul_steal_cooldown and dist < 180:
            self.last_soul_steal = 0
            self.soul_steal(player)
        
        # Кольцо тьмы (фаза 4)
        if self.phase >= 4 and self.last_scythe % 2 < 0.1:
            for i in range(12):
                angle = i * math.pi * 2 / 12
                vx = math.cos(angle) * 350
                vy = math.sin(angle) * 350
                ring = Projectile(
                    self.x, self.y, vx, vy,
                    damage=self.damage // 2,
                    color=(150, 0, 150),
                    radius=12,
                    owner=self
                )
                projectiles.append(ring)
    
    def draw(self, screen, camera):
        x, y = camera.world_to_screen(self.x, self.y)
        
        # Смерть
        if self.is_dying:
            for p in self.death_particles:
                px, py = camera.world_to_screen(p['x'], p['y'])
                alpha = int(255 * p['life'])
                pygame.draw.circle(screen, (*p['color'], alpha), (int(px), int(py)), 4)
            return
        
        # Телепортация эффект
        if self.teleport_effect:
            alpha = int(255 * (self.teleport_timer / 0.4))
            for i in range(5):
                r = 30 + i * 10
                pygame.draw.circle(screen, (200, 0, 200, alpha), (int(x), int(y)), r, 3)
        
        # Авичи аура666
        for p in self.aura_particles:
            ax = x + math.cos(p['angle']) * p['radius']
            ay = y + math.sin(p['angle']) * p['radius']
            alpha = int(100 * self.glow_intensity)
            pygame.draw.circle(screen, (150, 0, 150, alpha), (int(ax), int(ay)), 2)
        
        # Щит
        if self.shield_active:
            for i in range(3):
                r = self.shield_radius - i * 8
                alpha = 150 - i * 40
                pygame.draw.circle(screen, (100, 200, 255, alpha), (int(x), int(y)), r, 4)
            for p in self.shield_particles:
                px, py = camera.world_to_screen(p['x'], p['y'])
                pygame.draw.circle(screen, (100, 200, 255, 150), (int(px), int(py)), 2)
        
        # Темный дождь
        for p in self.dark_rain_particles:
            px, py = camera.world_to_screen(p['x'], p['y'])
            alpha = int(255 * p['life'])
            pygame.draw.circle(screen, (100, 50, 150, alpha), (int(px), int(py)), 6)
        
        # Тело
        body_color = self.phase_colors.get(self.phase, (80, 80, 140))
        glow = int(30 * self.glow_intensity)
        body_color = (min(255, body_color[0] + glow),
                      min(255, body_color[1] + glow),
                      min(255, body_color[2] + glow))
        pygame.draw.circle(screen, body_color, (int(x), int(y)), self.radius)
        
        # Броня
        pygame.draw.rect(screen, (100, 100, 130), (int(x - 28), int(y - 45), 56, 35))
        pygame.draw.rect(screen, (120, 120, 150), (int(x - 22), int(y - 55), 44, 30))
        
        # Шлем с рогами
        for i in [-1, 1]:
            pygame.draw.line(screen, (180, 120, 120),
                           (x + i*22, y - 58),
                           (x + i*40, y - 80), 6)
            pygame.draw.circle(screen, (180, 120, 120),
                             (int(x + i*40), int(y - 80)), 8)
        
        # Коса
        sl = 85
        sa = self.look_angle
        if self.scythe_swing:
            sa += math.radians(self.scythe_swing_angle * 2)
        
        ex = x + math.cos(sa) * sl
        ey = y + math.sin(sa) * sl
        
        pygame.draw.line(screen, (80, 40, 20), (x + 15, y - 15), (ex, ey), 8)
        ba = sa + math.pi / 2
        for i in [-1, 1]:
            bx = ex + math.cos(ba + i*0.5) * 25
            by = ey + math.sin(ba + i*0.5) * 25
            pygame.draw.line(screen, (220, 220, 250), (ex, ey), (bx, by), 8)
        
        if self.scythe_swing:
            for j in range(3):
                gr = 35 + int(15 * math.sin(self.scythe_swing_timer * 30))
                s = pygame.Surface((gr*2, gr*2), pygame.SRCALPHA)
                pygame.draw.circle(s, (200, 0, 200, 120 - j*30), (gr, gr), gr - j*8)
                screen.blit(s, (ex - gr, ey - gr))
        
        # Глаза
        if self.player_pos:
            tx, ty = camera.world_to_screen(self.player_pos[0], self.player_pos[1])
            dx, dy = tx - x, ty - y
            d = math.sqrt(dx*dx + dy*dy)
            if d > 0:
                dx /= d
                dy /= d
            eo = 22
            lx = int(x - eo + dx*5)
            ly = int(y - 15 + dy*5)
            rx = int(x + eo + dx*5)
            ry = int(y - 15 + dy*5)
            for i in range(3):
                r = 12 + i * 3
                alpha = 100 - i * 30
                pygame.draw.circle(screen, (255, 50, 50, alpha), (lx, ly), r)
                pygame.draw.circle(screen, (255, 50, 50, alpha), (rx, ry), r)
            pygame.draw.circle(screen, (255, 0, 0), (lx, ly), 12)
            pygame.draw.circle(screen, (255, 0, 0), (rx, ry), 12)
            pygame.draw.circle(screen, (255, 255, 100),
                             (int(lx + dx*4), int(ly + dy*4)), 4)
            pygame.draw.circle(screen, (255, 255, 100),
                             (int(rx + dx*4), int(ry + dy*4)), 4)
        
        # Имя и фаза
        f = pygame.font.Font(None, 36)
        phase_symbols = ["⚔", "🌙", "💀", "🔥"]
        t = f.render(f"{phase_symbols[self.phase-1]} {self.name} [Фаза {self.phase}] {phase_symbols[self.phase-1]}",
                     True, COLORS['red'])
        r = t.get_rect(center=(x, y - self.radius - 25))
        ts = f.render(f"{phase_symbols[self.phase-1]} {self.name} [Фаза {self.phase}] {phase_symbols[self.phase-1]}",
                      True, (0, 0, 0))
        screen.blit(ts, (r.x + 2, r.y + 2))
        screen.blit(t, r)
        
        # Полоска HP
        bw, bh = 180, 14
        bx = x - bw//2
        by = y - self.radius - 55
        pygame.draw.rect(screen, (40, 40, 40), (bx, by, bw, bh))
        hp = self.hp / self.max_hp
        if self.phase == 1:
            hc = (50, 200, 50)
        elif self.phase == 2:
            hc = (200, 200, 50)
        elif self.phase == 3:
            hc = (200, 100, 50)
        else:
            hc = (200, 50, 50)
        pygame.draw.rect(screen, hc, (bx, by, int(bw*hp), bh))
        pygame.draw.rect(screen, (255, 215, 0), (bx, by, bw, bh), 2)
        f2 = pygame.font.Font(None, 20)
        ht = f2.render(f"{int(self.hp)} / {self.max_hp}", True, (255, 255, 255))
        hr = ht.get_rect(center=(x, by + bh + 12))
        screen.blit(ht, hr)
        
        # Анимации атак
        for a in self.attacks:
            a.draw(screen, camera)