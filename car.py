import math

import pygame

from config import AI_SPEED, AI_TARGET_DISTANCE, AI_TURN_RATE, BLACK, WAYPOINTS


class Car:
    def __init__(self, x: float, y: float, color: tuple[int, int, int], is_ai: bool = False):
        self.x = x
        self.y = y
        self.angle = 0.0
        self.speed = 0.0
        self.color = color
        self.target = 0
        self.is_ai = is_ai

    def move(self) -> None:
        self.x += math.cos(math.radians(self.angle)) * self.speed
        self.y += math.sin(math.radians(self.angle)) * self.speed

    def ai_drive(self) -> None:
        target_point = WAYPOINTS[self.target]
        dx = target_point[0] - self.x
        dy = target_point[1] - self.y
        target_angle = math.degrees(math.atan2(dy, dx))

        diff = (target_angle - self.angle + 180) % 360 - 180
        self.angle += max(min(diff, AI_TURN_RATE), -AI_TURN_RATE)

        self.speed = AI_SPEED

        if math.hypot(dx, dy) < AI_TARGET_DISTANCE:
            self.target = (self.target + 1) % len(WAYPOINTS)

    def draw(self, surface: pygame.Surface, cam_x: float, cam_y: float) -> None:
        car_surface = pygame.Surface((70, 30), pygame.SRCALPHA)

        pygame.draw.rect(car_surface, self.color, (10, 10, 50, 10))
        pygame.draw.polygon(car_surface, self.color, [(60, 10), (70, 15), (60, 20)])
        pygame.draw.rect(car_surface, BLACK, (0, 8, 15, 14))

        pygame.draw.circle(car_surface, BLACK, (20, 8), 5)
        pygame.draw.circle(car_surface, BLACK, (50, 8), 5)
        pygame.draw.circle(car_surface, BLACK, (20, 22), 5)
        pygame.draw.circle(car_surface, BLACK, (50, 22), 5)

        rotated = pygame.transform.rotate(car_surface, -self.angle)
        rect = rotated.get_rect(center=(self.x - cam_x, self.y - cam_y))
        surface.blit(rotated, rect)
