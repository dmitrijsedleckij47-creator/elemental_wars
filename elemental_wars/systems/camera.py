class Camera:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.x = 0
        self.y = 0
        
    def follow(self, target):
        self.x = target.x - self.width // 2
        self.y = target.y - self.height // 2
        
    def world_to_screen(self, world_x, world_y):
        return world_x - self.x, world_y - self.y