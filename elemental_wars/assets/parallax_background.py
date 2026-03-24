import pygame
import random
import math
from constants import WINDOW_WIDTH, WINDOW_HEIGHT

class ParallaxBackground:
    """Фон с параллакс-эффектом (много слоев)"""
    
    def __init__(self, screen):
        self.screen = screen
        self.width = WINDOW_WIDTH
        self.height = WINDOW_HEIGHT
        
        # Позиции слоев (смещение)
        self.layer_positions = [0, 0, 0, 0, 0]
        
        # Создаем все слои
        self.layers = self.create_layers()
        
    def create_layers(self):
        """Создание всех слоев фона"""
        layers = []
        
        # СЛОЙ 1: Звезды (самый дальний, скорость 0.1)
        star_layer = pygame.Surface((self.width * 2, self.height), pygame.SRCALPHA)
        self.stars = []  # Сохраняем звезды для анимации
        for i in range(100):
            x = random.randint(0, self.width * 2)
            y = random.randint(0, self.height // 2)
            brightness = random.randint(100, 255)
            size = random.randint(1, 2)
            twinkle_speed = random.uniform(0.5, 2.0)
            twinkle_offset = random.uniform(0, math.pi * 2)
            pygame.draw.circle(star_layer, (brightness, brightness, brightness), (x, y), size)
            self.stars.append({
                'x': x, 'y': y, 
                'base_brightness': brightness,
                'size': size,
                'twinkle_speed': twinkle_speed,
                'twinkle_offset': twinkle_offset
            })
        layers.append({
            'surface': star_layer,
            'speed': 0.1,
            'y_offset': 0,
            'name': 'stars'
        })
        
        # СЛОЙ 2: Облака дальние (скорость 0.2)
        cloud_layer_far = pygame.Surface((self.width * 3, self.height), pygame.SRCALPHA)
        self.far_clouds = []  # Сохраняем облака для анимации
        for i in range(8):
            x = random.randint(0, self.width * 3)
            y = random.randint(50, 150)
            size = random.randint(60, 100)
            drift_speed = random.uniform(2, 8)
            self.draw_cloud(cloud_layer_far, x, y, size, 100)
            self.far_clouds.append({
                'x': x, 'y': y, 'size': size, 
                'drift_speed': drift_speed,
                'alpha': 100
            })
        layers.append({
            'surface': cloud_layer_far,
            'speed': 0.2,
            'y_offset': 0,
            'name': 'far_clouds'
        })
        
        # СЛОЙ 3: Горы (скорость 0.3)
        mountain_layer = pygame.Surface((self.width * 3, self.height), pygame.SRCALPHA)
        for i in range(6):
            x = i * (self.width // 2) + random.randint(-100, 100)
            y = self.height - 200
            height = random.randint(150, 250)
            width = random.randint(200, 300)
            self.draw_mountain(mountain_layer, x, y, width, height, (60, 80, 60))
        layers.append({
            'surface': mountain_layer,
            'speed': 0.3,
            'y_offset': 50,
            'name': 'mountains'
        })
        
        # СЛОЙ 4: Облака ближние (скорость 0.5)
        cloud_layer_near = pygame.Surface((self.width * 4, self.height), pygame.SRCALPHA)
        self.near_clouds = []  # Сохраняем облака для анимации
        for i in range(12):
            x = random.randint(0, self.width * 4)
            y = random.randint(100, 250)
            size = random.randint(40, 70)
            drift_speed = random.uniform(5, 12)
            self.draw_cloud(cloud_layer_near, x, y, size, 180)
            self.near_clouds.append({
                'x': x, 'y': y, 'size': size,
                'drift_speed': drift_speed,
                'alpha': 180
            })
        layers.append({
            'surface': cloud_layer_near,
            'speed': 0.5,
            'y_offset': 20,
            'name': 'near_clouds'
        })
        
        # СЛОЙ 5: Деревья (самый ближний, скорость 0.8)
        tree_layer = pygame.Surface((self.width * 5, self.height), pygame.SRCALPHA)
        for i in range(20):
            x = i * 300 + random.randint(-100, 100)
            y = self.height - 150
            height = random.randint(80, 150)
            self.draw_tree(tree_layer, x, y, height, (40, 100, 40))
        layers.append({
            'surface': tree_layer,
            'speed': 0.8,
            'y_offset': 80,
            'name': 'trees'
        })
        
        return layers
    
    def draw_cloud(self, surface, x, y, size, alpha):
        """Рисование облака на поверхности"""
        # Основные части облака
        pygame.draw.circle(surface, (255, 255, 255, alpha), (int(x), int(y)), size//2)
        pygame.draw.circle(surface, (255, 255, 255, alpha), (int(x + size//2), int(y - size//4)), size//2)
        pygame.draw.circle(surface, (255, 255, 255, alpha), (int(x + size), int(y)), size//2)
        pygame.draw.circle(surface, (255, 255, 255, alpha), (int(x + size//2), int(y + size//4)), size//2)
        pygame.draw.circle(surface, (255, 255, 255, alpha), (int(x - size//4), int(y - size//6)), size//3)
    
    def draw_mountain(self, surface, x, y, width, height, color):
        """Рисование горы"""
        points = [
            (x, y - height),
            (x - width//2, y),
            (x + width//2, y)
        ]
        pygame.draw.polygon(surface, color, points)
        # Снежная вершина
        pygame.draw.circle(surface, (255, 255, 255), (int(x), int(y - height)), 20)
    
    def draw_tree(self, surface, x, y, height, color):
        """Рисование дерева"""
        # Ствол
        pygame.draw.rect(surface, (101, 67, 33), (x-5, y, 10, height))
        # Крона
        pygame.draw.circle(surface, color, (int(x), int(y - height//2)), height//2)
        pygame.draw.circle(surface, color, (int(x - height//3), int(y - height//3)), height//3)
        pygame.draw.circle(surface, color, (int(x + height//3), int(y - height//3)), height//3)
    
    # ===== ИСПРАВЛЕННЫЙ МЕТОД UPDATE =====
    def update(self, camera_x):
        """Обновление позиций слоев на основе камеры
        
        Args:
            camera_x (float): Позиция камеры по X
        """
        current_time = pygame.time.get_ticks() / 1000.0
        
        for i, layer in enumerate(self.layers):
            # Каждый слой движется со своей скоростью
            self.layer_positions[i] = -camera_x * layer['speed']
        
        # Анимация звезд (мерцание)
        if hasattr(self, 'stars'):
            # Создаем новую поверхность для звезд с обновленной яркостью
            star_layer = pygame.Surface((self.width * 2, self.height), pygame.SRCALPHA)
            for star in self.stars:
                # Мерцание звезд
                twinkle = math.sin(current_time * star['twinkle_speed'] + star['twinkle_offset'])
                brightness = int(star['base_brightness'] * (0.7 + 0.3 * twinkle))
                pygame.draw.circle(star_layer, (brightness, brightness, brightness), 
                                 (int(star['x']), int(star['y'])), star['size'])
            self.layers[0]['surface'] = star_layer
        
        # Анимация облаков (плавное движение)
        if hasattr(self, 'far_clouds'):
            cloud_layer_far = pygame.Surface((self.width * 3, self.height), pygame.SRCALPHA)
            for cloud in self.far_clouds:
                # Облака медленно плывут
                cloud['x'] += cloud['drift_speed'] * 0.016  # 0.016 ~= 1/60
                # Зацикливание облаков
                if cloud['x'] > self.width * 3 + 200:
                    cloud['x'] = -200
                self.draw_cloud(cloud_layer_far, cloud['x'], cloud['y'], cloud['size'], cloud['alpha'])
            self.layers[1]['surface'] = cloud_layer_far
        
        if hasattr(self, 'near_clouds'):
            cloud_layer_near = pygame.Surface((self.width * 4, self.height), pygame.SRCALPHA)
            for cloud in self.near_clouds:
                cloud['x'] += cloud['drift_speed'] * 0.016
                if cloud['x'] > self.width * 4 + 200:
                    cloud['x'] = -200
                self.draw_cloud(cloud_layer_near, cloud['x'], cloud['y'], cloud['size'], cloud['alpha'])
            self.layers[3]['surface'] = cloud_layer_near
    
    # ===== АЛЬТЕРНАТИВНЫЙ МЕТОД ДЛЯ ВЕРТИКАЛЬНОГО ДВИЖЕНИЯ =====
    def update_with_vertical(self, camera_x, camera_y):
        """Обновление с вертикальным движением (для будущего использования)
        
        Args:
            camera_x (float): Позиция камеры по X
            camera_y (float): Позиция камеры по Y
        """
        current_time = pygame.time.get_ticks() / 1000.0
        
        for i, layer in enumerate(self.layers):
            # Горизонтальное движение
            self.layer_positions[i] = -camera_x * layer['speed']
            # Вертикальное смещение (горизонт двигается медленнее)
            layer['y_offset'] = 50 - camera_y * layer['speed'] * 0.3
        
        # Та же анимация звезд и облаков
        if hasattr(self, 'stars'):
            star_layer = pygame.Surface((self.width * 2, self.height), pygame.SRCALPHA)
            for star in self.stars:
                twinkle = math.sin(current_time * star['twinkle_speed'] + star['twinkle_offset'])
                brightness = int(star['base_brightness'] * (0.7 + 0.3 * twinkle))
                pygame.draw.circle(star_layer, (brightness, brightness, brightness), 
                                 (int(star['x']), int(star['y'])), star['size'])
            self.layers[0]['surface'] = star_layer
        
        if hasattr(self, 'far_clouds'):
            cloud_layer_far = pygame.Surface((self.width * 3, self.height), pygame.SRCALPHA)
            for cloud in self.far_clouds:
                cloud['x'] += cloud['drift_speed'] * 0.016
                if cloud['x'] > self.width * 3 + 200:
                    cloud['x'] = -200
                self.draw_cloud(cloud_layer_far, cloud['x'], cloud['y'], cloud['size'], cloud['alpha'])
            self.layers[1]['surface'] = cloud_layer_far
        
        if hasattr(self, 'near_clouds'):
            cloud_layer_near = pygame.Surface((self.width * 4, self.height), pygame.SRCALPHA)
            for cloud in self.near_clouds:
                cloud['x'] += cloud['drift_speed'] * 0.016
                if cloud['x'] > self.width * 4 + 200:
                    cloud['x'] = -200
                self.draw_cloud(cloud_layer_near, cloud['x'], cloud['y'], cloud['size'], cloud['alpha'])
            self.layers[3]['surface'] = cloud_layer_near
    
    def draw(self):
        """Отрисовка всех слоев"""
        # Рисуем градиентную подложку (небо)
        self.draw_gradient()
        
        # Рисуем все слои по порядку (от дальнего к ближнему)
        for i, layer in enumerate(self.layers):
            pos = self.layer_positions[i] % layer['surface'].get_width()
            y_offset = layer['y_offset']
            
            # Рисуем основной слой
            self.screen.blit(layer['surface'], (pos, y_offset))
            
            # Рисуем дубликат для бесшовного зацикливания
            if pos > 0:
                self.screen.blit(layer['surface'], (pos - layer['surface'].get_width(), y_offset))
    
    def draw_gradient(self):
        """Рисуем градиент неба (подложка)"""
        for y in range(self.height):
            if y < self.height * 0.6:  # Небо
                t = y / (self.height * 0.6)
                r = int(20 + t * 30)
                g = int(20 + t * 40)
                b = int(40 + t * 60)
                pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))
            else:  # Земля
                t = (y - self.height * 0.6) / (self.height * 0.4)
                r = int(50 - t * 30)
                g = int(70 - t * 40)
                b = int(100 - t * 60)
                pygame.draw.line(self.screen, (r, g, b), (0, y), (self.width, y))