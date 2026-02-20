import math

import pygame

from car import Car
from config import (
    BLUE,
    DRS_ACCEL,
    DRS_DISTANCE,
    FPS,
    GREEN,
    PLAYER_ACCEL,
    PLAYER_FRICTION,
    PLAYER_MAX_SPEED,
    PLAYER_TURN_RATE,
    RED,
    TURBO_ACCEL,
    WINDOW_CAPTION,
    WINDOW_HEIGHT,
    WINDOW_SIZE,
    WINDOW_WIDTH,
)
from track import Track


class Game:
    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption(WINDOW_CAPTION)
        self.clock = pygame.time.Clock()
        self.running = True

        self.track = Track()
        self.player = Car(300, 1200, RED)
        self.ai_cars = [Car(250, 1200 + i * 60, BLUE, True) for i in range(4)]

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

    def handle_input(self) -> None:
        keys = pygame.key.get_pressed()

        if keys[pygame.K_UP]:
            self.player.speed += PLAYER_ACCEL
        else:
            self.player.speed *= PLAYER_FRICTION

        if keys[pygame.K_LEFT]:
            self.player.angle -= PLAYER_TURN_RATE
        if keys[pygame.K_RIGHT]:
            self.player.angle += PLAYER_TURN_RATE

        if keys[pygame.K_LSHIFT]:
            self.player.speed += TURBO_ACCEL

        if keys[pygame.K_d]:
            for ai in self.ai_cars:
                dist = math.hypot(self.player.x - ai.x, self.player.y - ai.y)
                if dist < DRS_DISTANCE:
                    self.player.speed += DRS_ACCEL
                    break

    def update(self) -> None:
        self.player.speed = min(self.player.speed, PLAYER_MAX_SPEED)
        self.player.move()

        for ai in self.ai_cars:
            ai.ai_drive()
            ai.move()

    def render(self) -> None:
        self.screen.fill(GREEN)

        cam_x = self.player.x - WINDOW_WIDTH // 2
        cam_y = self.player.y - WINDOW_HEIGHT // 2

        self.track.draw(self.screen, cam_x, cam_y)
        self.player.draw(self.screen, cam_x, cam_y)

        for ai in self.ai_cars:
            ai.draw(self.screen, cam_x, cam_y)

        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.handle_input()
            self.update()
            self.render()

        pygame.quit()