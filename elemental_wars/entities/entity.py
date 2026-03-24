import math

class Entity:
    def __init__(self, x, y, radius=16):
        self.x = x
        self.y = y
        self.radius = radius
        self.vx = 0
        self.vy = 0
        self.hp = 100
        self.max_hp = 100
        self.speed = 200
        self.damage = 10
        
    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        
    def distance_to(self, other):
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
    
    def take_damage(self, damage):
        self.hp -= damage
        if self.hp < 0:
            self.hp = 0
        return damage