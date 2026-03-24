from constants import COLORS

class TalentTree:
    @staticmethod
    def get_all_talents():
        return {
            # ===== ВЕТКА ОГНЯ =====
            'fire_1': {
                'id': 'fire_1',
                'name': 'Мастерство Огня I',
                'desc': 'Урон огнем +20%',
                'type': 'mastery',
                'element': 'fire',
                'value': 2,
                'level_req': 1,
                'prev': None,
                'icon': '🔥',
                'color': COLORS['fire']
            },
            'fire_2': {
                'id': 'fire_2',
                'name': 'Огненный Шар',
                'desc': 'Улучшает Огненную Стрелу',
                'type': 'skill',
                'replaces': 1,
                'skill_data': {
                    'id': 2,
                    'name': 'Огненный Шар',
                    'element': 'fire',
                    'mana_cost': 10,
                    'cooldown': 1.0,
                    'damage_mult': 1.8,
                    'color': COLORS['fire']
                },
                'level_req': 3,
                'prev': 'fire_1',
                'icon': '🔴',
                'color': COLORS['fire']
            },
            'fire_3': {
                'id': 'fire_3',
                'name': 'Пирокинез',
                'desc': 'Интеллект +5',
                'type': 'attribute',
                'attr': 'intelligence',
                'value': 5,
                'level_req': 5,
                'prev': 'fire_2',
                'icon': '🧠',
                'color': COLORS['fire']
            },
            
            # ===== ВЕТКА ВОДЫ =====
            'water_1': {
                'id': 'water_1',
                'name': 'Мастерство Воды I',
                'desc': 'Урон водой +20%',
                'type': 'mastery',
                'element': 'water',
                'value': 2,
                'level_req': 1,
                'prev': None,
                'icon': '💧',
                'color': COLORS['water']
            },
            'water_2': {
                'id': 'water_2',
                'name': 'Заморозка',
                'desc': 'Улучшает Водяную Стрелу',
                'type': 'skill',
                'replaces': 4,
                'skill_data': {
                    'id': 5,
                    'name': 'Заморозка',
                    'element': 'water',
                    'mana_cost': 12,
                    'cooldown': 1.5,
                    'damage_mult': 1.4,
                    'color': (150, 150, 255)
                },
                'level_req': 3,
                'prev': 'water_1',
                'icon': '❄️',
                'color': COLORS['water']
            },
            'water_3': {
                'id': 'water_3',
                'name': 'Крепкое тело',
                'desc': 'Макс. HP +50',
                'type': 'attribute',
                'attr': 'max_hp',
                'value': 50,
                'level_req': 5,
                'prev': 'water_2',
                'icon': '❤️',
                'color': COLORS['water']
            },
            
            # ===== ВЕТКА МОЛНИИ =====
            'lightning_1': {
                'id': 'lightning_1',
                'name': 'Мастерство Молнии I',
                'desc': 'Урон молнией +20%',
                'type': 'mastery',
                'element': 'lightning',
                'value': 2,
                'level_req': 1,
                'prev': None,
                'icon': '⚡',
                'color': COLORS['lightning']
            },
            'lightning_2': {
                'id': 'lightning_2',
                'name': 'Цепная Молния',
                'desc': 'Улучшает Разряд',
                'type': 'skill',
                'replaces': 7,
                'skill_data': {
                    'id': 8,
                    'name': 'Цепная Молния',
                    'element': 'lightning',
                    'mana_cost': 12,
                    'cooldown': 1.5,
                    'damage_mult': 1.6,
                    'color': COLORS['lightning']
                },
                'level_req': 3,
                'prev': 'lightning_1',
                'icon': '⚡⚡',
                'color': COLORS['lightning']
            },
            'lightning_3': {
                'id': 'lightning_3',
                'name': 'Быстрота',
                'desc': 'Скорость +15%',
                'type': 'attribute',
                'attr': 'speed',
                'value': 37,
                'level_req': 5,
                'prev': 'lightning_2',
                'icon': '💨',
                'color': COLORS['lightning']
            }
        }