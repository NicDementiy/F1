import json
import math
from pathlib import Path

import pygame

from config import TRACK, TRACK_DATA_FILE, TRACK_WIDTH, WAYPOINTS


class Track:
    def __init__(self) -> None:
        loaded = self._load_render_surface()
        if loaded is not None:
            self.surface, self.world_x, self.world_y = loaded
            return

        points, width = self._load_centerline_data()
        self.points = points
        self.track_width = width

        padding = self.track_width * 2
        xs = [point[0] for point in self.points]
        ys = [point[1] for point in self.points]

        self.world_x = min(xs) - padding
        self.world_y = min(ys) - padding

        surface_width = math.ceil(max(xs) - self.world_x + padding)
        surface_height = math.ceil(max(ys) - self.world_y + padding)

        self.surface = pygame.Surface((surface_width, surface_height), pygame.SRCALPHA)
        self._build_surface()

    def _build_surface(self) -> None:
        local_points = [
            (int(x - self.world_x), int(y - self.world_y)) for x, y in self.points
        ]

        for i in range(len(local_points)):
            start = local_points[i]
            end = local_points[(i + 1) % len(local_points)]
            pygame.draw.line(self.surface, TRACK, start, end, self.track_width)

        # Filled joints prevent visible gaps on sharp corners.
        joint_radius = self.track_width // 2
        for point in local_points:
            pygame.draw.circle(self.surface, TRACK, point, joint_radius)

    def draw(
        self, target_surface: pygame.Surface, cam_x: float, cam_y: float, zoom: float = 1.0
    ) -> None:
        if zoom <= 1.0:
            target_surface.blit(self.surface, (self.world_x - cam_x, self.world_y - cam_y))
            return

        view_w = target_surface.get_width() / zoom
        view_h = target_surface.get_height() / zoom

        sample_w = max(1, int(math.ceil(view_w)))
        sample_h = max(1, int(math.ceil(view_h)))
        sample = pygame.Surface((sample_w, sample_h), pygame.SRCALPHA)

        offset_x = int(round(self.world_x - cam_x))
        offset_y = int(round(self.world_y - cam_y))
        sample.blit(self.surface, (offset_x, offset_y))

        scaled = pygame.transform.smoothscale(sample, target_surface.get_size())
        target_surface.blit(scaled, (0, 0))

    def is_on_track(self, world_x: float, world_y: float, alpha_threshold: int = 10) -> bool:
        local_x = int(round(world_x - self.world_x))
        local_y = int(round(world_y - self.world_y))

        if local_x < 0 or local_y < 0:
            return False
        if local_x >= self.surface.get_width() or local_y >= self.surface.get_height():
            return False

        return self.surface.get_at((local_x, local_y)).a >= alpha_threshold

    def find_spawn_point(self, preferred_x: float, preferred_y: float) -> tuple[float, float]:
        if self.is_on_track(preferred_x, preferred_y):
            return preferred_x, preferred_y

        max_radius = max(self.surface.get_width(), self.surface.get_height())
        for radius in range(20, max_radius, 20):
            for angle in range(0, 360, 12):
                candidate_x = preferred_x + math.cos(math.radians(angle)) * radius
                candidate_y = preferred_y + math.sin(math.radians(angle)) * radius
                if self.is_on_track(candidate_x, candidate_y):
                    return candidate_x, candidate_y

        # Last-resort fallback for malformed track data.
        return preferred_x, preferred_y

    @staticmethod
    def _load_centerline_data() -> tuple[list[tuple[float, float]], int]:
        track_file = Path(TRACK_DATA_FILE)
        if not track_file.exists():
            return WAYPOINTS, TRACK_WIDTH

        try:
            data = json.loads(track_file.read_text(encoding="utf-8"))
            if data.get("format") not in (None, "centerline_v1"):
                return WAYPOINTS, TRACK_WIDTH
            raw_points = data.get("centerline", [])
            points = [(float(x), float(y)) for x, y in raw_points]
            width = int(data.get("track_width_px", TRACK_WIDTH))
            if len(points) >= 3 and width > 0:
                return points, width
        except (OSError, ValueError, TypeError):
            pass

        return WAYPOINTS, TRACK_WIDTH

    @staticmethod
    def _load_render_surface() -> tuple[pygame.Surface, float, float] | None:
        track_file = Path(TRACK_DATA_FILE)
        if not track_file.exists():
            return None

        try:
            data = json.loads(track_file.read_text(encoding="utf-8"))
            if data.get("format") != "mask_v1":
                return None

            image_path = Path(data["render_image"])
            if not image_path.is_absolute():
                image_path = track_file.parent / image_path
            if not image_path.exists():
                return None

            world_origin = data.get("world_origin", [0, 0])
            world_x = float(world_origin[0])
            world_y = float(world_origin[1])
            surface = pygame.image.load(str(image_path)).convert_alpha()
            return surface, world_x, world_y
        except (OSError, ValueError, KeyError, TypeError):
            return None
