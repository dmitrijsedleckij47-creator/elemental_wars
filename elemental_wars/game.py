import pygame
import math
import random
import sys
import time 
from constants import COLORS, WINDOW_WIDTH, WINDOW_HEIGHT, FPS
from entities import Player, Monster, SkeletonArcher, SkeletonWarrior, ZombieTitan, DeathKnight, Projectile
from systems import Camera, TalentTree, UI
from assets.parallax_background import ParallaxBackground

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Elemental Wars")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.ui = UI(self.screen)
        self.camera = Camera(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.talents = TalentTree.get_all_talents()
        
        self.background = ParallaxBackground(self.screen)
        
        self.state = 'playing'
        self.victory_time = 0
        self.start_time = time.time()
        self.victory_buttons = None
        
        self.particles = []
        
        # Флаги боссов
        self.zombie_titan_spawned = False
        self.zombie_titan_defeated = False
        self.death_knight_spawned = False
        self.death_knight_defeated = False
        
        # Статистика
        self.total_kills = 0
        self.total_damage_dealt = 0
        self.total_damage_taken = 0
        
        self.notifications = []
        
        self.player = None
        self.monsters = []
        self.projectiles = []
        self.spawn_timer = 0
        self.death_buttons = None
        
        # Арена для босса 10 уровня
        self.boss_arena_active = False
        self.arena_left = 0
        self.arena_right = 0
        self.arena_top = 0
        self.arena_bottom = 0
        
        self.reset_game()
    
    def reset_game(self):
        print("🔄 Новая игра началась!")
        self.player = Player(400, 300)
        self.monsters = []
        self.projectiles = []
        self.particles = []
        self.spawn_timer = 0
        self.total_kills = 0
        self.total_damage_dealt = 0
        self.total_damage_taken = 0
        self.death_buttons = None
        self.start_time = time.time()
        
        self.zombie_titan_spawned = False
        self.zombie_titan_defeated = False
        self.death_knight_spawned = False
        self.death_knight_defeated = False
        
        self.boss_arena_active = False
        
        self.notifications.clear()
        
        for i in range(5):
            self.spawn_monster()
        
        self.add_notification("⚔️ Добро пожаловать в Elemental Wars!", (255, 255, 0), 3.0)
    
    def constrain_player(self):
        """Ограничение движения игрока (только арена босса)"""
        if self.boss_arena_active:
            self.player.x = max(self.arena_left + 75, min(self.arena_right - 25, self.player.x))
            self.player.y = max(self.arena_top + 75, min(self.arena_bottom - 25, self.player.y))
        # НЕТ ОГРАНИЧЕНИЙ МИРА - игрок может ходить где угодно
    
    def activate_boss_arena(self, boss):
        """Активация арены"""
        self.boss_arena_active = True
        self.arena_left = boss.x - 400
        self.arena_right = boss.x + 400
        self.arena_top = boss.y - 300
        self.arena_bottom = boss.y + 300
        self.add_notification("🏟️ АРЕНА АКТИВИРОВАНА!", (255, 100, 0), 3.0)
    
    def deactivate_boss_arena(self):
        """Деактивация арены"""
        self.boss_arena_active = False
        self.add_notification("🏟️ Арена деактивирована", (100, 255, 100), 2.0)
    
    def add_particle(self, x, y, color, velocity=(0, 0), lifetime=1.0):
        self.particles.append({'x': x, 'y': y, 'vx': velocity[0], 'vy': velocity[1], 'color': color, 'lifetime': lifetime, 'age': 0})
    
    def add_particle_effect(self, x, y, color, count=5):
        for i in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(50, 150)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.add_particle(x, y, color, (vx, vy), random.uniform(0.3, 0.8))
    
    def update_particles(self, dt):
        for p in self.particles[:]:
            p['x'] += p['vx'] * dt
            p['y'] += p['vy'] * dt
            p['age'] += dt
            if p['age'] >= p['lifetime']:
                self.particles.remove(p)
    
    def add_notification(self, text, color=(255,255,255), duration=3.0):
        self.notifications.append({'text': text, 'color': color, 'duration': duration, 'timer': duration})
    
    def update_notifications(self, dt):
        for n in self.notifications[:]:
            n['timer'] -= dt
            if n['timer'] <= 0:
                self.notifications.remove(n)
    
    def draw_notifications(self):
        y = 100
        for n in self.notifications:
            font = pygame.font.Font(None, 30)
            text = font.render(n['text'], True, n['color'])
            rect = text.get_rect(center=(WINDOW_WIDTH//2, y))
            bg = pygame.Surface((rect.width + 20, rect.height + 10))
            bg.fill((0,0,0))
            bg.set_alpha(128)
            self.screen.blit(bg, (rect.x - 10, rect.y - 5))
            self.screen.blit(text, rect)
            y += 50
    
    def spawn_monster(self):
        angle = random.uniform(0, 2 * math.pi)
        d = random.uniform(300, 500)
        x = self.player.x + math.cos(angle) * d
        y = self.player.y + math.sin(angle) * d
        level = random.randint(1, min(5, self.player.level + 2))
        name = random.choice(['Гоблин', 'Скелет', 'Зомби', 'Орк', 'Тролль'])
        monster = Monster(x, y, name, level)
        self.monsters.append(monster)
        self.add_particle_effect(x, y, (150,150,150), 8)
    
    def spawn_zombie_titan(self):
        angle = random.uniform(0, 2 * math.pi)
        x = self.player.x + math.cos(angle) * 400
        y = self.player.y + math.sin(angle) * 400
        boss = ZombieTitan(x, y)
        self.monsters.append(boss)
        self.zombie_titan_spawned = True
        print("🔥🔥🔥 ЗОМБИ-ТИТАН ПОЯВИЛСЯ! 🔥🔥🔥")
        self.add_notification("🔥 ЗОМБИ-ТИТАН ПОЯВИЛСЯ! 🔥", (255,100,0), 5.0)
        for i in range(30):
            self.add_particle_effect(x, y, (255,0,0), 20)
    
    def spawn_death_knight(self):
        angle = random.uniform(0, 2 * math.pi)
        x = self.player.x + math.cos(angle) * 400
        y = self.player.y + math.sin(angle) * 400
        boss = DeathKnight(x, y)
        self.monsters.append(boss)
        self.death_knight_spawned = True
        self.activate_boss_arena(boss)
        print("⚔️⚔️⚔️ РЫЦАРЬ СМЕРТИ ПОЯВИЛСЯ! ⚔️⚔️⚔️")
        self.add_notification("⚔️ РЫЦАРЬ СМЕРТИ ПОЯВИЛСЯ! ⚔️", (255,0,0), 5.0)
        for i in range(30):
            self.add_particle_effect(x, y, (150,0,150), 20)
    
    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == 'playing':
                        self.running = False
                    elif self.state == 'talent_tree':
                        self.state = 'playing'
                    elif self.state in ('dead', 'victory'):
                        self.running = False
                elif self.state == 'playing':
                    if event.key == pygame.K_t:
                        self.state = 'talent_tree'
                    elif event.key == pygame.K_1:
                        self.use_skill(0)
                    elif event.key == pygame.K_2:
                        self.use_skill(1)
                    elif event.key == pygame.K_3:
                        self.use_skill(2)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state == 'playing':
                    self.basic_attack()
                elif self.state == 'talent_tree':
                    self.handle_talent_click(mouse_pos)
                elif self.state == 'dead' and self.death_buttons:
                    retry, quit_ = self.death_buttons
                    if retry.collidepoint(event.pos):
                        self.reset_game()
                        self.state = 'playing'
                    elif quit_.collidepoint(event.pos):
                        self.running = False
                elif self.state == 'victory' and self.victory_buttons:
                    retry, quit_ = self.victory_buttons
                    if retry.collidepoint(event.pos):
                        self.reset_game()
                        self.state = 'playing'
                    elif quit_.collidepoint(event.pos):
                        self.running = False
    
    def handle_talent_click(self, mouse_pos):
        btns = self.ui.draw_talent_tree(self.player, self.talents, mouse_pos)
        for btn in btns:
            if btn['rect'].collidepoint(mouse_pos) and btn['can_learn']:
                self.player.learn_talent(btn['talent'])
                break
    
    def use_skill(self, idx):
        mx, my = pygame.mouse.get_pos()
        wx, wy = mx + self.camera.x, my + self.camera.y
        proj = self.player.use_skill(idx, wx, wy)
        if proj:
            self.projectiles.append(proj)
    
    def basic_attack(self):
        mx, my = pygame.mouse.get_pos()
        wx, wy = mx + self.camera.x, my + self.camera.y
        dx, dy = wx - self.player.x, wy - self.player.y
        d = math.sqrt(dx*dx + dy*dy)
        vx = (dx/d)*400 if d>0 else 0
        vy = (dy/d)*400 if d>0 else 0
        proj = Projectile(self.player.x, self.player.y, vx, vy, self.player.intelligence, COLORS['white'], 5, self.player)
        self.projectiles.append(proj)
    
    def update(self, dt):
        self.background.update(self.camera.x)
        self.update_particles(dt)
        self.update_notifications(dt)

        if self.state != 'playing':
            return

        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_w] or keys[pygame.K_UP]: dy = -1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: dy = 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: dx = -1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx = 1
        self.player.vx = dx * self.player.speed
        self.player.vy = dy * self.player.speed

        mp = pygame.mouse.get_pos()
        mwx, mwy = mp[0] + self.camera.x, mp[1] + self.camera.y
        self.player.update(dt, mwx, mwy)
        self.constrain_player()

        if self.player.hp <= 0:
            self.state = 'dead'
            self.death_buttons = None
            self.add_notification("💀 ВЫ УМЕРЛИ!", (255,0,0), 5.0)
            return

        if self.player.level >= 5 and not self.zombie_titan_spawned and not self.zombie_titan_defeated:
            self.spawn_zombie_titan()
        if self.player.level >= 10 and not self.death_knight_spawned and self.zombie_titan_defeated:
            self.spawn_death_knight()

        if self.boss_arena_active:
            for m in self.monsters:
                if isinstance(m, DeathKnight):
                    self.arena_left = m.x - 400
                    self.arena_right = m.x + 400
                    self.arena_top = m.y - 300
                    self.arena_bottom = m.y + 300
                    break

        self.camera.follow(self.player)

        new_monsters = []
        to_remove = []

        for m in self.monsters[:]:
            if isinstance(m, ZombieTitan):
                m.update(dt, self.player, self.projectiles, new_monsters)
            elif isinstance(m, DeathKnight):
                m.update(dt, self.player, self.projectiles, new_monsters)
            elif isinstance(m, SkeletonArcher):
                m.update(dt, self.player, self.projectiles)
            elif isinstance(m, SkeletonWarrior):
                m.update(dt, self.player, self.projectiles)
            else:
                m.update(dt, self.player)

            if m.hp <= 0:
                to_remove.append(m)
                self.player.add_exp(m.exp_reward)
                self.total_kills += 1
                self.add_particle_effect(m.x, m.y, (255,0,0), 10)
                if isinstance(m, ZombieTitan):
                    self.zombie_titan_defeated = True
                    self.add_notification("🎉 ЗОМБИ-ТИТАН ПОБЕЖДЕН! 🎉", (255,255,0), 5.0)
                elif isinstance(m, DeathKnight):
                    self.deactivate_boss_arena()
                    self.state = 'victory'
                    self.victory_time = time.time() - self.start_time
                    return

        self.monsters.extend(new_monsters)

        for p in self.projectiles[:]:
            if not p.update(dt):
                self.projectiles.remove(p)
                continue
            if p.owner == self.player:
                for m in self.monsters[:]:
                    if p.distance_to(m) < p.radius + m.radius:
                        if isinstance(m, DeathKnight) and hasattr(m, 'shield_active') and m.shield_active:
                            m.take_damage(p.damage)
                            self.add_particle_effect(m.x, m.y, (100,100,255), 8)
                        else:
                            m.take_damage(p.damage)
                            self.add_particle_effect(m.x, m.y, p.color, 5)
                        if p in self.projectiles:
                            self.projectiles.remove(p)
                        if m.hp <= 0 and m not in to_remove:
                            to_remove.append(m)
                            self.player.add_exp(m.exp_reward)
                            self.total_kills += 1
                            self.add_particle_effect(m.x, m.y, (255,0,0), 10)
                            if isinstance(m, ZombieTitan):
                                self.zombie_titan_defeated = True
                                self.add_notification("🎉 ЗОМБИ-ТИТАН ПОБЕЖДЕН! 🎉", (255,255,0), 5.0)
                            elif isinstance(m, DeathKnight):
                                self.deactivate_boss_arena()
                                self.state = 'victory'
                                self.victory_time = time.time() - self.start_time
                                return
                        break
            else:
                if p.distance_to(self.player) < p.radius + self.player.radius:
                    self.player.take_damage(p.damage)
                    self.add_particle_effect(self.player.x, self.player.y, (255,0,0), 8)
                    if p in self.projectiles:
                        self.projectiles.remove(p)

        for m in to_remove:
            if m in self.monsters:
                self.monsters.remove(m)

        has_death_knight = any(isinstance(m, DeathKnight) for m in self.monsters)
        if not has_death_knight:
            self.spawn_timer += dt
            normal = [m for m in self.monsters if not isinstance(m, (ZombieTitan, DeathKnight, SkeletonArcher, SkeletonWarrior))]
            if self.spawn_timer > 3.0 and len(normal) < 8:
                self.spawn_timer = 0
                self.spawn_monster()
    
    def draw_grid(self):
        g = 50
        c = (50,50,60,100)
        sx = int(self.camera.x) - (int(self.camera.x) % g)
        for x in range(sx, int(self.camera.x + WINDOW_WIDTH), g):
            sx_, _ = self.camera.world_to_screen(x, 0)
            if 0 <= sx_ <= WINDOW_WIDTH:
                surf = pygame.Surface((1, WINDOW_HEIGHT), pygame.SRCALPHA)
                surf.fill(c)
                self.screen.blit(surf, (sx_, 0))
        sy = int(self.camera.y) - (int(self.camera.y) % g)
        for y in range(sy, int(self.camera.y + WINDOW_HEIGHT), g):
            _, sy_ = self.camera.world_to_screen(0, y)
            if 0 <= sy_ <= WINDOW_HEIGHT:
                surf = pygame.Surface((WINDOW_WIDTH, 1), pygame.SRCALPHA)
                surf.fill(c)
                self.screen.blit(surf, (0, sy_))
    
    def draw_particles(self):
        for p in self.particles:
            a = int(255 * (1 - p['age'] / p['lifetime']))
            x, y = self.camera.world_to_screen(p['x'], p['y'])
            surf = pygame.Surface((4,4), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*p['color'], a), (2,2), 2)
            self.screen.blit(surf, (x-2, y-2))
    
    def draw_arena_boundaries(self):
        lx, _ = self.camera.world_to_screen(self.arena_left, 0)
        rx, _ = self.camera.world_to_screen(self.arena_right, 0)
        _, ty = self.camera.world_to_screen(0, self.arena_top)
        _, by = self.camera.world_to_screen(0, self.arena_bottom)
        c = (255,0,0)
        if 0 <= lx <= WINDOW_WIDTH:
            pygame.draw.line(self.screen, c, (lx, ty), (lx, by), 3)
        if 0 <= rx <= WINDOW_WIDTH:
            pygame.draw.line(self.screen, c, (rx, ty), (rx, by), 3)
        if 0 <= ty <= WINDOW_HEIGHT:
            pygame.draw.line(self.screen, c, (lx, ty), (rx, ty), 3)
        if 0 <= by <= WINDOW_HEIGHT:
            pygame.draw.line(self.screen, c, (lx, by), (rx, by), 3)
        font = pygame.font.Font(None, 36)
        if 0 <= lx-50 <= WINDOW_WIDTH:
            for i in range(3):
                y = ty + i*150

    
    def draw_boss_health_bar(self, boss, y_offset=36):
        if not boss:
            return
        bw, bh = 600, 30
        bx = WINDOW_WIDTH//2 - bw//2
        by = WINDOW_HEIGHT - y_offset
        pygame.draw.rect(self.screen, (60,60,60), (bx, by, bw, bh))
        hp = boss.hp / boss.max_hp
        if boss.phase == 1: col = (50,255,50)
        elif boss.phase == 2: col = (255,255,50)
        elif boss.phase == 3: col = (255,150,50)
        else: col = (255,50,50)
        pygame.draw.rect(self.screen, col, (bx, by, int(bw*hp), bh))
        pygame.draw.rect(self.screen, (255,255,255), (bx, by, bw, bh), 3)
        font = pygame.font.Font(None, 30)
        txt = font.render(f"{boss.name} [Фаза {boss.phase}]", True, (255,255,255))
        r = txt.get_rect(center=(WINDOW_WIDTH//2, by-20))
        self.screen.blit(txt, r)
        font2 = pygame.font.Font(None, 24)
        txt2 = font2.render(f"{int(boss.hp)}/{int(boss.max_hp)}", True, (255,255,255))
        r2 = txt2.get_rect(center=(WINDOW_WIDTH//2, by+bh+15))
        self.screen.blit(txt2, r2)
    
    def draw_victory_screen(self):
        o = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        o.fill((0,0,0,200))
        self.screen.blit(o, (0,0))
        ft = pygame.font.Font(None, 72)
        t = ft.render("ПОБЕДА!", True, (255,255,0))
        self.screen.blit(t, t.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2-100)))
        ft2 = pygame.font.Font(None, 36)
        tm = f"{int(self.victory_time//60)}:{int(self.victory_time%60):02d}"
        t2 = ft2.render(f"Время: {tm}", True, (255,255,255))
        self.screen.blit(t2, t2.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2-20)))
        t3 = ft2.render(f"Убито: {self.total_kills}", True, (255,255,255))
        self.screen.blit(t3, t3.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2+20)))
        t4 = ft2.render(f"Уровень: {self.player.level}", True, (255,255,255))
        self.screen.blit(t4, t4.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT//2+60)))
        bw, bh = 250, 60
        by = WINDOW_HEIGHT//2 + 150
        ret = pygame.Rect(WINDOW_WIDTH//2 - bw - 20, by, bw, bh)
        quit = pygame.Rect(WINDOW_WIDTH//2 + 20, by, bw, bh)
        mp = pygame.mouse.get_pos()
        pygame.draw.rect(self.screen, (100,200,100) if ret.collidepoint(mp) else (50,150,50), ret)
        pygame.draw.rect(self.screen, (200,100,100) if quit.collidepoint(mp) else (150,50,50), quit)
        pygame.draw.rect(self.screen, (255,255,255), ret, 3)
        pygame.draw.rect(self.screen, (255,255,255), quit, 3)
        ft2 = pygame.font.Font(None, 30)
        rt = ft2.render("ИГРАТЬ СНОВА", True, (255,255,255))
        qt = ft2.render("ВЫХОД", True, (255,255,255))
        self.screen.blit(rt, rt.get_rect(center=ret.center))
        self.screen.blit(qt, qt.get_rect(center=quit.center))
        self.victory_buttons = (ret, quit)
    
    def draw(self):
        self.screen.fill((30,30,40))
        if self.state == 'playing':
            self.background.draw()
            self.draw_grid()
            self.draw_particles()
            for m in self.monsters:
                m.player_pos = (self.player.x, self.player.y)
                m.draw(self.screen, self.camera)
            for p in self.projectiles:
                p.draw(self.screen, self.camera)
            self.player.draw(self.screen, self.camera, pygame.mouse.get_pos())
            # НЕТ ВЫЗОВА draw_world_boundaries
            self.ui.draw_player_ui(self.player)
            self.draw_notifications()
            self.ui.draw_text("T - таланты", COLORS['yellow'], WINDOW_WIDTH-100, 30, 'small', False)
            normal = [m for m in self.monsters if not isinstance(m, (ZombieTitan, DeathKnight, SkeletonArcher, SkeletonWarrior))]
            self.ui.draw_text(f"Монстров: {len(normal)}", COLORS['white'], 100, 30, 'small', False)
            if self.boss_arena_active:
                self.draw_arena_boundaries()
            if any(isinstance(m, (ZombieTitan, DeathKnight)) for m in self.monsters):
                if pygame.time.get_ticks() % 1000 < 500:
                    self.ui.draw_text("⚔ БИТВА С БОССОМ ⚔", COLORS['red'], WINDOW_WIDTH//2, 70, 'large')
                for m in self.monsters:
                    if isinstance(m, (ZombieTitan, DeathKnight)):
                        self.ui.draw_text(f"Фаза {m.phase}", COLORS['yellow'], WINDOW_WIDTH//2, 110, 'medium')
                        self.draw_boss_health_bar(m)
        elif self.state == 'talent_tree':
            o = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            o.fill((0,0,0,200))
            self.screen.blit(o, (0,0))
            self.ui.draw_talent_tree(self.player, self.talents, pygame.mouse.get_pos())
        elif self.state == 'dead':
            mp = pygame.mouse.get_pos()
            ret, quit = self.ui.draw_death_screen(self.player, self.total_kills, mp)
            self.death_buttons = (ret, quit)
        elif self.state == 'victory':
            self.draw_victory_screen()
    
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()
            pygame.display.flip()
        pygame.quit()
        sys.exit()