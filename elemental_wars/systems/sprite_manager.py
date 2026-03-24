import pygame
import os
import math
import random

class SpriteManager:
    """Класс для загрузки и управления спрайтами"""
    
    _instance = None
    _sprites = {}
    _animations = {}  # Для хранения анимаций
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.load_sprites()
    
    def load_sprites(self):
        """Загрузка всех спрайтов из папки assets"""
        self.create_all_sprites()
        self.load_png_sprites()  # загрузка PNG из папки
    
    def load_png_sprites(self):
        """Загрузка PNG спрайтов из папки assets/sprites"""
        sprite_dir = os.path.join(os.path.dirname(__file__), '..', 'assets', 'death_knight')
        
        if not os.path.exists(sprite_dir):
            print(f"⚠️ Папка со спрайтами не найдена: {sprite_dir}")
            return
        
        print(f"📁 Поиск PNG в: {sprite_dir}")
        
        # Ищем файлы в корне папки sprites
        for filename in os.listdir(sprite_dir):
            if filename.endswith('.png'):
                name = filename[:-4]
                path = os.path.join(sprite_dir, filename)
                self.load_single_sprite(path, name)
        
        # Ищем файлы в подпапке death_knight
        boss_dir = os.path.join(sprite_dir, 'death_knight')
        if os.path.exists(boss_dir):
            print(f"📁 Поиск спрайтов босса в: {boss_dir}")
            for filename in os.listdir(boss_dir):
                if filename.endswith('.png'):
                    name = filename[:-4]
                    path = os.path.join(boss_dir, filename)
                    self.load_single_sprite(path, name)
    
    def load_single_sprite(self, path, name):
        """Загрузка одного PNG спрайта"""
        try:
            original = pygame.image.load(path).convert_alpha()
            width = original.get_width()
            height = original.get_height()
            
            print(f"📷 Найден PNG: {name} ({width}x{height})")
            
            # Проверяем, является ли это спрайт-листом босса
            if width == 1000 and height == 200:
                self.process_boss_sprite_sheet(original, name, 10, 100, 200)
            elif width == 800 and height == 200:
                self.process_boss_sprite_sheet(original, name, 8, 100, 200)
            elif width == 600 and height == 300:
                self.process_boss_sprite_sheet(original, name, 8, 75, 300)
            elif width == 500 and height == 100:
                self.process_boss_sprite_sheet(original, name, 5, 100, 100)
            elif width == 400 and height == 200:
                self.process_boss_sprite_sheet(original, name, 4, 100, 200)
            elif width % 100 == 0 and height == 200:
                frames_count = width // 100
                self.process_boss_sprite_sheet(original, name, frames_count, 100, 200)
                print(f"   🎬 Автоопределение: {frames_count} кадров по 100x200")
            else:
                self.process_regular_sprite(original, name, width, height)
                
        except Exception as e:
            print(f"❌ Ошибка загрузки {path}: {e}")
    
    def process_boss_sprite_sheet(self, sprite_sheet, name, frames_count, frame_width, frame_height):
        """Обработка спрайт-листа босса"""
        frames = []
        
        print(f"   🎬 Обработка спрайт-листа: {frames_count} кадров по {frame_width}x{frame_height}")
        
        for i in range(frames_count):
            try:
                frame = sprite_sheet.subsurface(i * frame_width, 0, frame_width, frame_height)
                target_size = 90
                scaled_frame = pygame.transform.smoothscale(frame, (target_size, target_size))
                frames.append(scaled_frame)
            except Exception as e:
                print(f"   ⚠️ Ошибка вырезания кадра {i}: {e}")
                break
        
        if frames:
            self._animations[name] = frames
            self._sprites[name] = frames[0]
            print(f"   ✅ Создана анимация '{name}': {len(frames)} кадров")
    
    def process_regular_sprite(self, sprite, name, width, height):
        """Обработка обычного спрайта"""
        if 'scythe' in name.lower():
            scaled = pygame.transform.smoothscale(sprite, (40, 40))
            self._sprites[name] = scaled
            print(f"   ✅ Масштабирована коса: {width}x{height} → 40x40")
        elif 'shield' in name.lower():
            scaled = pygame.transform.smoothscale(sprite, (50, 50))
            self._sprites[name] = scaled
            print(f"   ✅ Масштабирован щит: {width}x{height} → 50x50")
        elif any(x in name.lower() for x in ['goblin', 'skeleton', 'zombie', 'orc', 'troll']):
            scaled = pygame.transform.smoothscale(sprite, (32, 32))
            self._sprites[name] = scaled
            print(f"   ✅ Масштабирован монстр: {width}x{height} → 32x32")
        elif 'player' in name.lower():
            scaled = pygame.transform.smoothscale(sprite, (36, 36))
            self._sprites[name] = scaled
            print(f"   ✅ Масштабирован игрок: {width}x{height} → 36x36")
        else:
            scaled = pygame.transform.smoothscale(sprite, (32, 32))
            self._sprites[name] = scaled
            print(f"   ✅ Масштабирован спрайт: {width}x{height} → 32x32")
    
    def create_all_sprites(self):
        """Создание спрайтов для всех типов монстров"""
        
        # ===== ОБЫЧНЫЕ МОНСТРЫ =====
        self._sprites['goblin'] = self.create_goblin_sprite(32)
        self._sprites['skeleton'] = self.create_skeleton_sprite(32)
        self._sprites['zombie'] = self.create_zombie_sprite(32)
        self._sprites['orc'] = self.create_orc_sprite(36)
        self._sprites['troll'] = self.create_troll_sprite(40)
        
        # ===== ЭЛЕМЕНТАЛЬНЫЕ МОНСТРЫ =====
        self._sprites['fire_elemental'] = self.create_fire_elemental_sprite(32)
        self._sprites['water_elemental'] = self.create_water_elemental_sprite(32)
        self._sprites['lightning_elemental'] = self.create_lightning_elemental_sprite(32)
        
        # ===== СПЕЦИАЛЬНЫЕ =====
        self._sprites['skeleton_archer'] = self.create_skeleton_archer_sprite(32)
        self._sprites['zombie_titan'] = self.create_zombie_titan_sprite(80)
        self._sprites['player'] = self.create_player_sprite(36)
        self._sprites['death_knight'] = self.create_death_knight_sprite(90)
    
    def create_goblin_sprite(self, size):
        """Создание спрайта гоблина"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.ellipse(surf, (50, 150, 50), (center-12, center-10, 24, 20))
        pygame.draw.circle(surf, (60, 160, 60), (center, center-8), 10)
        pygame.draw.polygon(surf, (50, 140, 50), [(center-12, center-15), (center-18, center-20), (center-12, center-10)])
        pygame.draw.polygon(surf, (50, 140, 50), [(center+12, center-15), (center+18, center-20), (center+12, center-10)])
        pygame.draw.arc(surf, (150, 50, 50), (center-6, center-5, 12, 8), 0, math.pi, 2)
        pygame.draw.rect(surf, (101, 67, 33), (center-8, center+2, 16, 8))
        return surf
    
    def create_skeleton_sprite(self, size):
        """Создание спрайта скелета"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.circle(surf, (240, 240, 240), (center, center-4), 10)
        pygame.draw.rect(surf, (220, 220, 220), (center-8, center, 16, 6))
        pygame.draw.circle(surf, (0, 0, 0), (center-5, center-8), 3)
        pygame.draw.circle(surf, (0, 0, 0), (center+5, center-8), 3)
        for i in range(3):
            x = center - 8 + i*8
            pygame.draw.line(surf, (220, 220, 220), (x, center+2), (x-4, center+12), 2)
            pygame.draw.line(surf, (220, 220, 220), (x, center+2), (x+4, center+12), 2)
        return surf
    
    def create_zombie_sprite(self, size):
        """Создание спрайта зомби"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.ellipse(surf, (70, 100, 70), (center-12, center-6, 24, 18))
        pygame.draw.circle(surf, (80, 120, 80), (center, center-8), 10)
        pygame.draw.line(surf, (150, 50, 50), (center-8, center-15), (center-2, center-13), 3)
        return surf
    
    def create_orc_sprite(self, size):
        """Создание спрайта орка"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.ellipse(surf, (100, 100, 100), (center-14, center-8, 28, 22))
        pygame.draw.circle(surf, (120, 120, 120), (center, center-10), 12)
        pygame.draw.polygon(surf, (255, 255, 255), [(center-6, center-2), (center-10, center+2), (center-6, center+2)])
        pygame.draw.polygon(surf, (255, 255, 255), [(center+6, center-2), (center+10, center+2), (center+6, center+2)])
        return surf
    
    def create_troll_sprite(self, size):
        """Создание спрайта тролля"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.ellipse(surf, (100, 150, 200), (center-16, center-10, 32, 26))
        pygame.draw.circle(surf, (120, 170, 220), (center, center-12), 14)
        pygame.draw.circle(surf, (80, 130, 180), (center-8, center-16), 3)
        pygame.draw.circle(surf, (80, 130, 180), (center+8, center-16), 3)
        return surf
    
    def create_fire_elemental_sprite(self, size):
        """Создание спрайта огненного элементаля"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        for r in range(12, 0, -2):
            pygame.draw.circle(surf, (255, 100 + r*5, 0), (center, center), r)
        return surf
    
    def create_water_elemental_sprite(self, size):
        """Создание спрайта водного элементаля"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.circle(surf, (0, 150, 255), (center, center), 12)
        pygame.draw.circle(surf, (100, 200, 255), (center-2, center-2), 8)
        return surf
    
    def create_lightning_elemental_sprite(self, size):
        """Создание спрайта элементаля молнии"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.ellipse(surf, (200, 200, 220), (center-12, center-6, 24, 12))
        points = [(center-5, center-10), (center, center-15), (center+3, center-8), (center+8, center-12),
                  (center+5, center-5), (center+12, center-2), (center+3, center), (center+8, center+8),
                  (center, center+3), (center-5, center+10), (center-3, center), (center-10, center-2),
                  (center-5, center-10)]
        for i in range(len(points)-1):
            pygame.draw.line(surf, (255, 255, 0), points[i], points[i+1], 2)
        return surf
    
    def create_skeleton_archer_sprite(self, size):
        """Создание спрайта скелета-лучника"""
        surf = self.create_skeleton_sprite(size)
        center = size // 2
        pygame.draw.line(surf, (150, 100, 50), (center-12, center-2), (center-22, center-12), 3)
        pygame.draw.line(surf, (150, 100, 50), (center-12, center-2), (center-22, center+8), 3)
        return surf
    
    def create_zombie_titan_sprite(self, size):
        """Создание спрайта босса Зомби-Титан"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.ellipse(surf, (100, 150, 100), (center-30, center-20, 60, 45))
        pygame.draw.circle(surf, (120, 170, 120), (center, center-25), 20)
        pygame.draw.line(surf, (150, 100, 100), (center-20, center-10), (center-5, center), 5)
        pygame.draw.line(surf, (150, 100, 100), (center+5, center), (center+20, center-10), 5)
        return surf
    
    def create_player_sprite(self, size):
        """Создание спрайта игрока"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.circle(surf, (50, 255, 50), (center, center), center)
        pygame.draw.polygon(surf, (100, 50, 150), [(center-12, center+5), (center+12, center+5), (center, center+20)])
        pygame.draw.rect(surf, (150, 75, 0), (center-10, center-25, 20, 10))
        pygame.draw.circle(surf, (150, 75, 0), (center, center-30), 8)
        pygame.draw.line(surf, (139, 69, 19), (center+15, center-5), (center+25, center-20), 4)
        return surf
    
    def create_death_knight_sprite(self, size):
        """Создание спрайта Рыцаря Смерти (заглушка)"""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        center = size // 2
        pygame.draw.ellipse(surf, (80, 80, 100), (center-25, center-20, 50, 40))
        pygame.draw.circle(surf, (100, 100, 120), (center, center-25), 20)
        pygame.draw.rect(surf, (100, 100, 120), (center-15, center-35, 30, 20))
        pygame.draw.line(surf, (150, 100, 100), (center-15, center-45), (center-25, center-55), 4)
        pygame.draw.line(surf, (150, 100, 100), (center+15, center-45), (center+25, center-55), 4)
        return surf
    
    def get_sprite(self, name):
        """Получение спрайта по имени"""
        return self._sprites.get(name)
    
    def get_animation(self, name):
        """Получение анимации по имени"""
        return self._animations.get(name, [])
    
    def get_monster_sprite(self, monster_name, element=None):
        """Получение спрайта для монстра по имени и элементу"""
        name_lower = monster_name.lower()
        
        if name_lower in self._sprites:
            return self._sprites[name_lower]
        
        if element:
            if element == 'fire':
                return self._sprites.get('fire_elemental')
            elif element == 'water':
                return self._sprites.get('water_elemental')
            elif element == 'lightning':
                return self._sprites.get('lightning_elemental')
        
        return self._sprites.get('goblin')
    
    def draw_with_eyes(self, screen, sprite, x, y, eye_target=None, eye_color=(255, 255, 255)):
        """Отрисовка спрайта с глазами, смотрящими на цель"""
        if not sprite:
            return
        screen.blit(sprite, (x - sprite.get_width()//2, y - sprite.get_height()//2))
        if eye_target:
            self.draw_eyes(screen, x, y, eye_target, eye_color)
    
    def draw_eyes(self, screen, x, y, target_pos, eye_color=(255, 255, 255)):
        """Отрисовка глаз, смотрящих на цель"""
        dx = target_pos[0] - x
        dy = target_pos[1] - y
        dist = math.sqrt(dx*dx + dy*dy)
        
        if dist > 0:
            dx /= dist
            dy /= dist
        
        eye_offset = 8
        left_eye_x = int(x - eye_offset * 0.7 + dx * 3)
        left_eye_y = int(y - eye_offset * 0.5 + dy * 3)
        right_eye_x = int(x + eye_offset * 0.7 + dx * 3)
        right_eye_y = int(y - eye_offset * 0.5 + dy * 3)
        
        pygame.draw.circle(screen, (255, 255, 255), (left_eye_x, left_eye_y), 4)
        pygame.draw.circle(screen, (255, 255, 255), (right_eye_x, right_eye_y), 4)
        
        pupil_offset = 2
        left_pupil_x = int(left_eye_x + dx * pupil_offset)
        left_pupil_y = int(left_eye_y + dy * pupil_offset)
        right_pupil_x = int(right_eye_x + dx * pupil_offset)
        right_pupil_y = int(right_eye_y + dy * pupil_offset)
        
        pupil_color = (0, 0, 0) if eye_color == (255, 255, 255) else eye_color
        pygame.draw.circle(screen, pupil_color, (left_pupil_x, left_pupil_y), 2)
        pygame.draw.circle(screen, pupil_color, (right_pupil_x, right_pupil_y), 2)

# Глобальный экземпляр
sprite_manager = SpriteManager()