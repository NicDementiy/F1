import math

import pygame

from config import TRACK, TRACK_WIDTH, WAYPOINTS


class Track:
    def __init__(self) -> None:
        padding = TRACK_WIDTH * 2
        xs = [point[0] for point in WAYPOINTS]
        ys = [point[1] for point in WAYPOINTS]

        self.world_x = min(xs) - padding
        self.world_y = min(ys) - padding

        surface_width = math.ceil(max(xs) - self.world_x + padding)
        surface_height = math.ceil(max(ys) - self.world_y + padding)

        self.surface = pygame.Surface((surface_width, surface_height), pygame.SRCALPHA)
        self._build_surface()

    def _build_surface(self) -> None:
        local_points = [
            (int(x - self.world_x), int(y - self.world_y))
            for x, y in WAYPOINTS
        ]

        for i in range(len(local_points)):
            start = local_points[i]
            end = local_points[(i + 1) % len(local_points)]
            pygame.draw.line(self.surface, TRACK, start, end, TRACK_WIDTH)

        # Filled joints prevent visible gaps on sharp corners.
        joint_radius = TRACK_WIDTH // 2
        for point in local_points:
            pygame.draw.circle(self.surface, TRACK, point, joint_radius)

    def draw(self, target_surface: pygame.Surface, cam_x: float, cam_y: float) -> None:
        target_surface.blit(self.surface, (self.world_x - cam_x, self.world_y - cam_y))