import math
import pygame
from entities.entity import Entity
from entities.projectile import Projectile
from constants import COLORS

class Player(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 18)
        self.name = "Маг"
        self.level = 1
        self.exp = 0
        self.exp_next = 100
        self.talent_points = 0
        self.skill_points = 0
        
        self.max_hp = 100
        self.hp = 100
        self.max_mp = 100
        self.mp = 100
        self.speed = 250
        
        self.intelligence = 10
        self.wisdom = 10
        
        self.fire_mastery = 0
        self.water_mastery = 0
        self.lightning_mastery = 0
        
        self.skills = []
        self.skill_cooldowns = {}
        self.learned_talents = []
        
        self.hp_regen_timer = 0
        self.mp_regen_timer = 0
        self.regen_interval = 1.0
        
        # Для анимации
        self.animation_timer = 0
        self.is_hit = False
        self.hit_timer = 0
        
        # Направление взгляда (в градусах)
        self.look_angle = 0
        
        # Позиция мыши для глаз
        self.mouse_world_x = x
        self.mouse_world_y = y
        
        # ===== ЭЛЕМЕНТЫ ГЕРОЯ =====
        self.elements = []
        self.create_elements()
        
        # Начальные навыки
        self.skills.append({
            'id': 1,
            'name': 'Огненная Стрела',
            'element': 'fire',
            'mana_cost': 5,
            'cooldown': 0.5,
            'damage_mult': 1.2,
            'color': COLORS['fire']
        })
        self.skills.append({
            'id': 4,
            'name': 'Водяная Стрела',
            'element': 'water',
            'mana_cost': 5,
            'cooldown': 0.5,
            'damage_mult': 1.1,
            'color': COLORS['water']
        })
        self.skills.append({
            'id': 7,
            'name': 'Разряд',
            'element': 'lightning',
            'mana_cost': 6,
            'cooldown': 0.5,
            'damage_mult': 1.3,
            'color': COLORS['lightning']
        })
    
    def create_elements(self):
        """Создание всех элементов героя"""
        self.elements = [
            # Плащ (самый нижний)
#            {
#                'id': 'cloak',
#                'type': 'cloak',
#                'offset_x': 0,
#                'offset_y': 5,       # Чуть выше, чтобы не мешал
#                'width': 35,         # Очень широкий
#                'height': 50,        # Длинный
#                'color': (100, 50, 150, 180),
#                'follow_mouse': True,
#                'sway_factor': 0.5   # Больше развевается
#            },
            # Посох
            {
                'id': 'staff',
                'type': 'staff',
                'offset_x': 12,
                'offset_y': -4,
                'length': 40,
                'width': 5,
                'color': (139, 69, 19),
                'gem_color': COLORS['fire'],
                'follow_mouse': True
            },
            # Левый глаз
            {
                'id': 'eye_left',
                'type': 'eye',
                'offset_x': -6,
                'offset_y': -4,
                'radius': 4,
                'color': (255, 255, 255),
                'pupil': True,
                'pupil_offset': 2,
                'follow_mouse': True
            },
            # Правый глаз
            {
                'id': 'eye_right',
                'type': 'eye',
                'offset_x': 6,
                'offset_y': -4,
                'radius': 4,
                'color': (255, 255, 255),
                'pupil': True,
                'pupil_offset': 2,
                'follow_mouse': True
            },
            # Шляпа
            {
                'id': 'hat',
                'type': 'hat',
                'offset_x': 0,
                'offset_y': -18,
                'width': 32,
                'height': 14,
                'color': (150, 75, 0),
                'follow_mouse': True,
                'sway_factor': 0.2
            },
            # Верхушка шляпы
            {
                'id': 'hat_top',
                'type': 'hat_top',
                'offset_x': 0,
                'offset_y': -26,
                'radius': 8,
                'color': (150, 75, 0),
                'follow_mouse': True,
                'sway_factor': 0.2
            }
        ]
    
    # ===== МЕТОДЫ ДЛЯ ТАЛАНТОВ =====
    def can_learn_talent(self, talent):
        """Проверка возможности изучения таланта"""
        if self.level < talent['level_req']:
            return False
        if self.talent_points < 1:
            return False
        if talent['id'] in self.learned_talents:
            return False
        if talent.get('prev') and talent['prev'] not in self.learned_talents:
            return False
        return True
    
    def learn_talent(self, talent):
        """Изучение таланта"""
        if not self.can_learn_talent(talent):
            return False
        
        self.talent_points -= 1
        self.learned_talents.append(talent['id'])
        
        if talent['type'] == 'mastery':
            if talent['element'] == 'fire':
                self.fire_mastery += talent['value']
                # Меняем цвет кристалла
                for element in self.elements:
                    if element['type'] == 'staff':
                        element['gem_color'] = COLORS['fire']
            elif talent['element'] == 'water':
                self.water_mastery += talent['value']
                for element in self.elements:
                    if element['type'] == 'staff':
                        element['gem_color'] = COLORS['water']
            elif talent['element'] == 'lightning':
                self.lightning_mastery += talent['value']
                for element in self.elements:
                    if element['type'] == 'staff':
                        element['gem_color'] = COLORS['lightning']
        
        elif talent['type'] == 'skill':
            if 'replaces' in talent:
                old_id = talent['replaces']
                for i, skill in enumerate(self.skills):
                    if skill['id'] == old_id:
                        self.skills[i] = talent['skill_data']
                        print(f"⚡ Навык улучшен: {skill['name']} → {talent['skill_data']['name']}")
                        break
            else:
                self.skills.append(talent['skill_data'])
        
        elif talent['type'] == 'attribute':
            if talent['attr'] == 'intelligence':
                self.intelligence += talent['value']
            elif talent['attr'] == 'wisdom':
                self.wisdom += talent['value']
            elif talent['attr'] == 'max_hp':
                self.max_hp += talent['value']
                self.hp += talent['value']
            elif talent['attr'] == 'speed':
                self.speed += talent['value']
        
        return True
    # =================================
    
    def update(self, dt, mouse_world_x=None, mouse_world_y=None):
        """Обновление состояния игрока"""
        super().update(dt)
        
        # Сохраняем позицию мыши для глаз
        if mouse_world_x is not None and mouse_world_y is not None:
            self.mouse_world_x = mouse_world_x
            self.mouse_world_y = mouse_world_y
            
            # Обновляем угол взгляда на основе мыши
            dx = mouse_world_x - self.x
            dy = mouse_world_y - self.y
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 0:
                self.look_angle = math.degrees(math.atan2(-dy, dx))
        
        # Обновление кулдаунов
        for skill_id in list(self.skill_cooldowns.keys()):
            self.skill_cooldowns[skill_id] -= dt
            if self.skill_cooldowns[skill_id] <= 0:
                del self.skill_cooldowns[skill_id]
        
        # Регенерация HP
        self.hp_regen_timer += dt
        if self.hp_regen_timer >= self.regen_interval and self.hp < self.max_hp:
            self.hp_regen_timer = 0
            regen = 2 + self.water_mastery
            self.hp = min(self.max_hp, self.hp + regen)
        
        # Регенерация MP
        self.mp_regen_timer += dt
        if self.mp_regen_timer >= self.regen_interval and self.mp < self.max_mp:
            self.mp_regen_timer = 0
            regen = 3 + self.wisdom // 2
            self.mp = min(self.max_mp, self.mp + regen)
        
        # Анимация получения урона
        if self.is_hit:
            self.hit_timer += dt
            if self.hit_timer > 0.2:
                self.is_hit = False
                self.hit_timer = 0
    
    def get_element_position(self, element, center_x, center_y):
        """Получение позиции элемента с учетом следования за мышью"""
        base_x = center_x + element['offset_x']
        base_y = center_y + element['offset_y']
        
        if element.get('follow_mouse', False):
            dx = self.mouse_world_x - self.x
            dy = self.mouse_world_y - self.y
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 0:
                dx /= dist
                dy /= dist
                
                sway = element.get('sway_factor', 1.0)
                rotated_x = base_x + dx * 8 * sway
                rotated_y = base_y + dy * 8 * sway
                
                if element['type'] == 'staff':
                    rotated_x += dx * 15
                    rotated_y += dy * 15
                elif element['type'] == 'cloak':
                    rotated_x -= dx * 10
                    rotated_y -= dy * 10
                
                return rotated_x, rotated_y
        
        return base_x, base_y
    
    def draw(self, screen, camera, mouse_pos):
        """Отрисовка игрока со всеми элементами"""
        # Получаем экранные координаты центра
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        center_x, center_y = int(screen_x), int(screen_y)
        
        # Сохраняем позицию мыши для всех элементов
        self.mouse_world_x = mouse_pos[0] + camera.x
        self.mouse_world_y = mouse_pos[1] + camera.y
        
        # Эффект получения урона
        body_color = (50, 255, 50)
        if self.is_hit:
            if int(self.hit_timer * 10) % 2 == 0:
                body_color = (255, 100, 100)
        
        # ===== 1. ТЕЛО =====
        pygame.draw.circle(screen, body_color, (center_x, center_y), self.radius)
        
        # ===== 2. ГЛАЗА (ПОВЕРХ ТЕЛА) =====
        eyes = [e for e in self.elements if e['type'] == 'eye']
        for eye in eyes:
            eye_x, eye_y = self.get_element_position(eye, center_x, center_y)
            
            # Белок глаза
            pygame.draw.circle(screen, eye['color'], (int(eye_x), int(eye_y)), eye['radius'])
            
            if eye.get('pupil'):
                # Зрачок смотрит на мышь
                mouse_screen_x, mouse_screen_y = mouse_pos
                
                dx = mouse_screen_x - eye_x
                dy = mouse_screen_y - eye_y
                dist = math.sqrt(dx*dx + dy*dy)
                
                if dist > 0:
                    dx /= dist
                    dy /= dist
                
                pupil_x = eye_x + dx * eye['pupil_offset']
                pupil_y = eye_y + dy * eye['pupil_offset']
                
                pygame.draw.circle(screen, (0, 0, 0), (int(pupil_x), int(pupil_y)), 2)
                pygame.draw.circle(screen, (255, 255, 255), (int(eye_x - 1), int(eye_y - 1)), 1)
        
        # ===== 3. ШЛЯПА (ПОВЕРХ ТЕЛА) =====
        hat = next((e for e in self.elements if e['type'] == 'hat'), None)
        if hat:
            hat_x, hat_y = self.get_element_position(hat, center_x, center_y)
            
            # Наклоняем шляпу в сторону мыши
            dx = self.mouse_world_x - self.x
            dy = self.mouse_world_y - self.y
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 0:
                dx /= dist
                dy /= dist
            
            # Наклоняем шляпу
            tilted_x = hat_x + dx * 3
            tilted_y = hat_y + dy * 2
            
            hat_rect = pygame.Rect(
                tilted_x - hat['width']//2,
                tilted_y - hat['height']//2,
                hat['width'], hat['height']
            )
            pygame.draw.ellipse(screen, hat['color'], hat_rect)
        
        # Верхушка шляпы
        hat_top = next((e for e in self.elements if e['type'] == 'hat_top'), None)
        if hat_top:
            top_x, top_y = self.get_element_position(hat_top, center_x, center_y)
            
            dx = self.mouse_world_x - self.x
            dy = self.mouse_world_y - self.y
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 0:
                dx /= dist
                dy /= dist
            
            tilted_top_x = top_x + dx * 4
            tilted_top_y = top_y + dy * 3
            
            pygame.draw.circle(screen, hat_top['color'], (int(tilted_top_x), int(tilted_top_y)), hat_top['radius'])
        
        # ===== 4. ПОСОХ (ПОВЕРХ ВСЕГО) =====
        staff = next((e for e in self.elements if e['type'] == 'staff'), None)
        if staff:
            staff_x, staff_y = self.get_element_position(staff, center_x, center_y)
            
            # Направление посоха строго на мышь
            dx = self.mouse_world_x - self.x
            dy = self.mouse_world_y - self.y
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 0:
                dx /= dist
                dy /= dist
            else:
                dx, dy = 1, 0
            
            # Конец посоха указывает на мышь
            end_x = staff_x + dx * staff['length']
            end_y = staff_y + dy * staff['length']
            
            # Рисуем древко
            pygame.draw.line(screen, staff['color'], (staff_x, staff_y), (end_x, end_y), staff['width'])
            
            # Кристалл
            pygame.draw.circle(screen, staff['gem_color'], (int(end_x), int(end_y)), 6)
            pygame.draw.circle(screen, (255, 255, 255), (int(end_x - 1), int(end_y - 1)), 2)
        
        # ===== 5. ПОЛОСКА HP =====
        self.draw_hp_bar(screen, center_x, center_y)
    
    def draw_hp_bar(self, screen, x, y):
        """Отрисовка полоски здоровья"""
        bar_width = 50
        bar_height = 6
        bar_x = x - bar_width // 2
        bar_y = y - self.radius - 15
        
        pygame.draw.rect(screen, (60, 60, 60), (bar_x, bar_y, bar_width, bar_height))
        
        hp_percent = self.hp / self.max_hp
        if hp_percent < 0.3:
            hp_color = (255, 50, 50)
        elif hp_percent < 0.6:
            hp_color = (255, 255, 50)
        else:
            hp_color = (50, 255, 50)
        
        pygame.draw.rect(screen, hp_color, 
                        (bar_x, bar_y, int(bar_width * hp_percent), bar_height))
        pygame.draw.rect(screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 1)
        
        font = pygame.font.Font(None, 14)
        hp_text = f"{int(self.hp)}/{self.max_hp}"
        text = font.render(hp_text, True, (255, 255, 255))
        text_rect = text.get_rect(center=(x, bar_y - 8))
        screen.blit(text, text_rect)
    
    def use_skill(self, index, target_x, target_y):
        """Использование навыка"""
        if index >= len(self.skills):
            return None
        
        skill = self.skills[index]
        
        if skill['id'] in self.skill_cooldowns:
            return None
        if self.mp < skill['mana_cost']:
            return None
        
        self.mp -= skill['mana_cost']
        self.skill_cooldowns[skill['id']] = skill['cooldown']
        
        dx = target_x - self.x
        dy = target_y - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        
        if dist > 0:
            vx = (dx / dist) * 500
            vy = (dy / dist) * 500
        else:
            vx, vy = 0, 0
        
        base_damage = self.intelligence * 2
        if skill['element'] == 'fire':
            bonus = self.fire_mastery * 3
        elif skill['element'] == 'water':
            bonus = self.water_mastery * 3
        else:
            bonus = self.lightning_mastery * 3
        
        damage = int((base_damage + bonus) * skill['damage_mult'])
        
        return Projectile(
            self.x, self.y, vx, vy,
            damage, skill['color'], 8, self
        )
    
    def level_up(self):
        """Повышение уровня"""
        self.level += 1
        self.exp -= self.exp_next
        self.exp_next = int(self.exp_next * 1.5)
        self.talent_points += 1
        self.skill_points += 1
        
        self.max_hp += 20
        self.max_mp += 10
        self.hp = self.max_hp
        self.mp = self.max_mp
        
        print(f"✨ Уровень повышен! Теперь {self.level} уровень!")
        return True
    
    def add_exp(self, amount):
        """Добавление опыта"""
        self.exp += amount
        leveled_up = False
        while self.exp >= self.exp_next:
            self.level_up()
            leveled_up = True
        return leveled_up
    
    def take_damage(self, damage):
        """Получение урона"""
        self.is_hit = True
        self.hit_timer = 0
        return super().take_damage(damage)
    
    def to_dict(self):
        """Сериализация для сохранения"""
        return {
            'name': self.name,
            'level': self.level,
            'exp': self.exp,
            'exp_next': self.exp_next,
            'talent_points': self.talent_points,
            'hp': self.hp,
            'max_hp': self.max_hp,
            'mp': self.mp,
            'max_mp': self.max_mp,
            'intelligence': self.intelligence,
            'wisdom': self.wisdom,
            'fire_mastery': self.fire_mastery,
            'water_mastery': self.water_mastery,
            'lightning_mastery': self.lightning_mastery,
            'learned_talents': self.learned_talents,
            'skills': self.skills
        }