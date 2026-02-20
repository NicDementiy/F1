import pygame
import math
import random

pygame.init()

WIDTH, HEIGHT = 1100, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("F1 Spa Style")

clock = pygame.time.Clock()

GREEN = (20,120,20)
TRACK = (60,60,60)
WHITE = (255,255,255)
RED = (220,0,0)
BLUE = (0,120,255)
YELLOW = (255,255,0)
BLACK = (0,0,0)

# === SPA STYLE WAYPOINTS (форма как на картинке) ===
waypoints = [
    (300,1200),(800,900),(1400,850),(2000,900),(2600,700),
    (3100,900),(3000,1400),(2400,1600),(1800,1500),
    (1200,1700),(700,1500),(400,1300)
]

TRACK_WIDTH = 180

def draw_track(surface, cam_x, cam_y):
    for i in range(len(waypoints)):
        start = waypoints[i]
        end = waypoints[(i+1)%len(waypoints)]
        pygame.draw.line(surface, TRACK,
            (start[0]-cam_x, start[1]-cam_y),
            (end[0]-cam_x, end[1]-cam_y),
            TRACK_WIDTH)

class Car:
    def __init__(self, x, y, color, is_ai=False):
        self.x = x
        self.y = y
        self.angle = 0
        self.speed = 0
        self.color = color
        self.target = 0
        self.is_ai = is_ai

    def move(self):
        self.x += math.cos(math.radians(self.angle)) * self.speed
        self.y += math.sin(math.radians(self.angle)) * self.speed

    def ai_drive(self):
        target_point = waypoints[self.target]
        dx = target_point[0] - self.x
        dy = target_point[1] - self.y
        target_angle = math.degrees(math.atan2(dy, dx))

        diff = (target_angle - self.angle + 180) % 360 - 180
        self.angle += max(min(diff,3),-3)

        self.speed = 6

        if math.hypot(dx,dy) < 120:
            self.target = (self.target+1) % len(waypoints)

    def draw(self, cam_x, cam_y):
        car_surface = pygame.Surface((70,30), pygame.SRCALPHA)

        # корпус
        pygame.draw.rect(car_surface, self.color, (10,10,50,10))
        pygame.draw.polygon(car_surface, self.color, [(60,10),(70,15),(60,20)])
        pygame.draw.rect(car_surface, BLACK, (0,8,15,14))  # заднее крыло

        # колёса
        pygame.draw.circle(car_surface, BLACK, (20,8),5)
        pygame.draw.circle(car_surface, BLACK, (50,8),5)
        pygame.draw.circle(car_surface, BLACK, (20,22),5)
        pygame.draw.circle(car_surface, BLACK, (50,22),5)

        rotated = pygame.transform.rotate(car_surface, -self.angle)
        rect = rotated.get_rect(center=(self.x-cam_x, self.y-cam_y))
        screen.blit(rotated, rect)

player = Car(300,1200,RED)
ai_cars = [Car(250,1200+i*60,BLUE,True) for i in range(4)]

running = True
while running:
    clock.tick(60)
    screen.fill(GREEN)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    # === Управление ===
    if keys[pygame.K_UP]:
        player.speed += 0.2
    else:
        player.speed *= 0.97

    if keys[pygame.K_LEFT]:
        player.angle -= 3
    if keys[pygame.K_RIGHT]:
        player.angle += 3

    # Турбо
    if keys[pygame.K_LSHIFT]:
        player.speed += 0.4

    # DRS (если близко к болиду впереди)
    for ai in ai_cars:
        dist = math.hypot(player.x-ai.x, player.y-ai.y)
        if dist < 100 and keys[pygame.K_d]:
            player.speed += 0.6

    player.speed = min(player.speed, 13)
    player.move()

    for ai in ai_cars:
        ai.ai_drive()
        ai.move()

    cam_x = player.x - WIDTH//2
    cam_y = player.y - HEIGHT//2

    draw_track(screen, cam_x, cam_y)


    player.draw(cam_x, cam_y)
    for ai in ai_cars:
        ai.draw(cam_x, cam_y)

    pygame.display.flip()

pygame.quit()