import pygame
from constants import COLORS, WINDOW_WIDTH, WINDOW_HEIGHT

class UI:
    def __init__(self, screen):
        self.screen = screen
        self.font_small = pygame.font.Font(None, 20)
        self.font_medium = pygame.font.Font(None, 30)
        self.font_large = pygame.font.Font(None, 48)
        self.font_huge = pygame.font.Font(None, 72)
        
    def draw_text(self, text, color, x, y, size='medium', center=True):
        font = self.font_medium
        if size == 'small':
            font = self.font_small
        elif size == 'large':
            font = self.font_large
        elif size == 'huge':
            font = self.font_huge
            
        surf = font.render(text, True, color)
        rect = surf.get_rect()
        if center:
            rect.center = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(surf, rect)
    
    def draw_bar(self, x, y, width, height, percent, color):
        pygame.draw.rect(self.screen, (60, 60, 60), (x, y, width, height))
        pygame.draw.rect(self.screen, color, (x, y, int(width * percent), height))
    
    def draw_player_ui(self, player):
        pygame.draw.rect(self.screen, (30, 30, 30), (0, WINDOW_HEIGHT - 100, WINDOW_WIDTH, 100))
        
        y = WINDOW_HEIGHT - 80
        x = 20
        
        self.draw_text(f"Ур.{player.level}", COLORS['white'], x, y, 'medium', False)
        if player.talent_points > 0:
            self.draw_text(f"★{player.talent_points}", COLORS['yellow'], x + 60, y, 'medium', False)
        
        self.draw_bar(x + 100, y - 20, 200, 15, player.hp/player.max_hp, COLORS['hp_bar'])
        self.draw_text(f"HP: {player.hp:.0f}/{player.max_hp}", COLORS['white'], x + 200, y - 13, 'small')
        
        self.draw_bar(x + 100, y, 200, 15, player.mp/player.max_mp, COLORS['mp_bar'])
        self.draw_text(f"MP: {player.mp:.0f}/{player.max_mp}", COLORS['white'], x + 200, y + 7, 'small')
        
        exp_percent = player.exp / player.exp_next
        self.draw_bar(x + 100, y + 25, 200, 8, exp_percent, COLORS['exp_bar'])
        self.draw_text(f"EXP: {player.exp}/{player.exp_next}", COLORS['white'], x + 200, y + 29, 'small')
        
        for i, skill in enumerate(player.skills[:4]):
            color = skill['color']
            if skill['id'] in player.skill_cooldowns:
                color = (100, 100, 100)
            self.draw_text(f"{i+1}:{skill['name']}", color, WINDOW_WIDTH - 600 + i*150, y, 'small', False)
    
    def draw_talent_button(self, talent, x, y, player, mouse_pos):
        is_learned = talent['id'] in player.learned_talents
        can_learn = player.can_learn_talent(talent)
        
        if is_learned:
            bg_color = COLORS['talent_learned']
        elif can_learn:
            bg_color = COLORS['talent_available']
        else:
            bg_color = COLORS['talent_locked']
        
        button_rect = pygame.Rect(x - 70, y - 20, 140, 60)
        
        if button_rect.collidepoint(mouse_pos) and can_learn and not is_learned:
            pygame.draw.rect(self.screen, COLORS['button_hover'], button_rect)
            pygame.draw.rect(self.screen, COLORS['white'], button_rect, 3)
        else:
            pygame.draw.rect(self.screen, bg_color, button_rect)
            pygame.draw.rect(self.screen, COLORS['white'], button_rect, 2)
        
        self.draw_text(f"{talent['icon']} {talent['name']}", talent['color'], x, y-5, 'small')
        self.draw_text(talent['desc'], COLORS['white'], x, y+15, 'small')
        self.draw_text(f"Ур.{talent['level_req']}", (150, 150, 150), x + 50, y - 15, 'small', False)
        
        return {
            'rect': button_rect,
            'talent': talent,
            'can_learn': can_learn and not is_learned
        }
    
    def draw_talent_tree(self, player, talents, mouse_pos):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        self.draw_text("ДЕРЕВО ТАЛАНТОВ", COLORS['yellow'], WINDOW_WIDTH//2, 50, 'large')
        self.draw_text(f"Очки талантов: {player.talent_points}", COLORS['white'], 
                      WINDOW_WIDTH//2, 90, 'medium')
        
        talent_buttons = []
        
        branches = [
            (WINDOW_WIDTH//4, 150, 'ОГОНЬ', COLORS['fire']),
            (WINDOW_WIDTH//2, 150, 'ВОДА', COLORS['water']),
            (3*WINDOW_WIDTH//4, 150, 'МОЛНИЯ', COLORS['lightning'])
        ]
        
        for bx, by, name, color in branches:
            self.draw_text(name, color, bx, by-20, 'medium')
        
        fire_talents = ['fire_1', 'fire_2', 'fire_3']
        for i, talent_id in enumerate(fire_talents):
            if talent_id in talents:
                btn = self.draw_talent_button(
                    talents[talent_id], WINDOW_WIDTH//4, 200 + i * 80, player, mouse_pos
                )
                if btn:
                    talent_buttons.append(btn)
        
        water_talents = ['water_1', 'water_2', 'water_3']
        for i, talent_id in enumerate(water_talents):
            if talent_id in talents:
                btn = self.draw_talent_button(
                    talents[talent_id], WINDOW_WIDTH//2, 200 + i * 80, player, mouse_pos
                )
                if btn:
                    talent_buttons.append(btn)
        
        lightning_talents = ['lightning_1', 'lightning_2', 'lightning_3']
        for i, talent_id in enumerate(lightning_talents):
            if talent_id in talents:
                btn = self.draw_talent_button(
                    talents[talent_id], 3*WINDOW_WIDTH//4, 200 + i * 80, player, mouse_pos
                )
                if btn:
                    talent_buttons.append(btn)
        
        self.draw_text("Клик ЛКМ по таланту для изучения", COLORS['white'], 
                      WINDOW_WIDTH//2, WINDOW_HEIGHT-80, 'medium')
        self.draw_text("ESC - назад", COLORS['white'], 
                      WINDOW_WIDTH//2, WINDOW_HEIGHT-50, 'medium')
        
        return talent_buttons
    
    def draw_death_screen(self, player, total_kills, mouse_pos):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        self.draw_text("ВЫ УМЕРЛИ!", COLORS['red'], WINDOW_WIDTH//2, WINDOW_HEIGHT//2-100, 'huge')
        self.draw_text(f"Достигнутый уровень: {player.level}", COLORS['white'], 
                      WINDOW_WIDTH//2, WINDOW_HEIGHT//2-20, 'large')
        self.draw_text(f"Убито монстров: {total_kills}", COLORS['white'], 
                      WINDOW_WIDTH//2, WINDOW_HEIGHT//2+20, 'large')
        
        button_width = 250
        button_height = 60
        button_y = WINDOW_HEIGHT//2 + 100
        
        retry_rect = pygame.Rect(WINDOW_WIDTH//2 - button_width - 20, button_y, button_width, button_height)
        if retry_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, (100, 200, 100), retry_rect)
        else:
            pygame.draw.rect(self.screen, (50, 150, 50), retry_rect)
        pygame.draw.rect(self.screen, COLORS['white'], retry_rect, 3)
        self.draw_text("ИГРАТЬ СНОВА", COLORS['white'], retry_rect.centerx, retry_rect.centery, 'medium')
        
        quit_rect = pygame.Rect(WINDOW_WIDTH//2 + 20, button_y, button_width, button_height)
        if quit_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, (200, 100, 100), quit_rect)
        else:
            pygame.draw.rect(self.screen, (150, 50, 50), quit_rect)
        pygame.draw.rect(self.screen, COLORS['white'], quit_rect, 3)
        self.draw_text("ВЫХОД", COLORS['white'], quit_rect.centerx, quit_rect.centery, 'medium')
        
        return retry_rect, quit_rect
    
    # ===== НОВЫЙ МЕТОД =====
    def draw_victory_screen(self, player, total_kills, play_time, mouse_pos):
        """Отрисовка экрана победы"""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        # Заголовок
        self.draw_text("ПОБЕДА!", COLORS['yellow'], WINDOW_WIDTH//2, WINDOW_HEIGHT//2-150, 'huge')
        self.draw_text("ЗОМБИ-ТИТАН ПОВЕРЖЕН!", COLORS['red'], WINDOW_WIDTH//2, WINDOW_HEIGHT//2-80, 'large')
        
        # Статистика
        minutes = int(play_time // 60)
        seconds = int(play_time % 60)
        
        stats = [
            f"Достигнутый уровень: {player.level}",
            f"Убито монстров: {total_kills}",
            f"Время прохождения: {minutes:02d}:{seconds:02d}",
            f"Изучено талантов: {len(player.learned_talents)}"
        ]
        
        y = WINDOW_HEIGHT//2
        for stat in stats:
            self.draw_text(stat, COLORS['white'], WINDOW_WIDTH//2, y, 'medium')
            y += 50
        
        # Кнопки
        button_width = 250
        button_height = 60
        button_y = WINDOW_HEIGHT//2 + 150
        
        # Кнопка "Играть снова"
        retry_rect = pygame.Rect(WINDOW_WIDTH//2 - button_width - 20, button_y, button_width, button_height)
        if retry_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, (100, 200, 100), retry_rect)
        else:
            pygame.draw.rect(self.screen, (50, 150, 50), retry_rect)
        pygame.draw.rect(self.screen, COLORS['white'], retry_rect, 3)
        self.draw_text("ИГРАТЬ СНОВА", COLORS['white'], retry_rect.centerx, retry_rect.centery, 'medium')
        
        # Кнопка "Выход"
        quit_rect = pygame.Rect(WINDOW_WIDTH//2 + 20, button_y, button_width, button_height)
        if quit_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, (200, 100, 100), quit_rect)
        else:
            pygame.draw.rect(self.screen, (150, 50, 50), quit_rect)
        pygame.draw.rect(self.screen, COLORS['white'], quit_rect, 3)
        self.draw_text("ВЫХОД", COLORS['white'], quit_rect.centerx, quit_rect.centery, 'medium')
        
        return retry_rect, quit_rect