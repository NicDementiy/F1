import pygame

from car import Car
from config import (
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
    ZOOM,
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
        spawn_x, spawn_y = self.track.find_spawn_point(300, 1200)
        self.player = Car(spawn_x, spawn_y, RED)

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

    def update(self) -> None:
        self.player.speed = min(self.player.speed, PLAYER_MAX_SPEED)
        prev_x = self.player.x
        prev_y = self.player.y
        self.player.move()

        if not self.track.is_on_track(self.player.x, self.player.y):
            self.player.x = prev_x
            self.player.y = prev_y
            self.player.speed *= 0.5

    def render(self) -> None:
        self.screen.fill(GREEN)

        cam_x = self.player.x - (WINDOW_WIDTH / (2 * ZOOM))
        cam_y = self.player.y - (WINDOW_HEIGHT / (2 * ZOOM))

        self.track.draw(self.screen, cam_x, cam_y, zoom=ZOOM)
        self.player.draw(self.screen, cam_x, cam_y, zoom=ZOOM)

        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.handle_input()
            self.update()
            self.render()

        pygame.quit()
