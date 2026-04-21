import math
import random
import socket
import threading
import time
import webbrowser

import pygame

pygame.init()

HOME_URL = "http://localhost:5173"
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5001
FPS = 60

BACKGROUND_TOP = (4, 10, 20)
BACKGROUND_BOTTOM = (0, 0, 0)
FACE_COLOR = (0, 214, 255)
FACE_GLOW = (18, 96, 140, 90)
HEART_COLOR = (255, 80, 135)
SHADOW_COLOR = (0, 0, 0)


class RobotFace:
    def __init__(self, screen, homepage_url=HOME_URL):
        self.screen = screen
        self.width, self.height = self.screen.get_size()
        self.homepage_url = homepage_url

        self.expressions = ["happy", "sad", "angry", "sleepy", "love", "surprised"]
        self.expression = "happy"
        self.expression_lock = threading.Lock()
        self.last_change = time.time()
        self.external_hold_until = 0.0
        self.next_expression_change = self.last_change + random.uniform(4.5, 7.5)

        self.blink_duration = 0.22
        self.is_blinking = False
        self.blink_start = 0.0
        self.next_blink_time = time.time() + random.uniform(2.0, 4.0)
        self.last_touch_time = 0.0

        self.background = self._build_background()

        threading.Thread(target=self.start_server, daemon=True).start()

    def _build_background(self):
        surface = pygame.Surface((self.width, self.height))

        for y in range(self.height):
            blend = y / max(self.height - 1, 1)
            color = (
                int(BACKGROUND_TOP[0] + (BACKGROUND_BOTTOM[0] - BACKGROUND_TOP[0]) * blend),
                int(BACKGROUND_TOP[1] + (BACKGROUND_BOTTOM[1] - BACKGROUND_TOP[1]) * blend),
                int(BACKGROUND_TOP[2] + (BACKGROUND_BOTTOM[2] - BACKGROUND_TOP[2]) * blend),
            )
            pygame.draw.line(surface, color, (0, y), (self.width, y))

        glow = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        center = (self.width // 2, self.height // 2)

        for ratio, alpha in ((0.52, 80), (0.38, 55), (0.24, 35)):
            radius = int(min(self.width, self.height) * ratio)
            pygame.draw.circle(glow, (FACE_GLOW[0], FACE_GLOW[1], FACE_GLOW[2], alpha), center, radius)

        surface.blit(glow, (0, 0))
        return surface

    def start_server(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((SERVER_HOST, SERVER_PORT))
        server.listen(5)

        while True:
            conn, _ = server.accept()
            with conn:
                data = conn.recv(1024).decode("utf-8", errors="ignore").strip().lower()

            if data in self.expressions:
                self._set_expression(data, hold_seconds=8.0)

    def _set_expression(self, expression, hold_seconds=0.0):
        now = time.time()

        with self.expression_lock:
            self.expression = expression
            self.last_change = now
            self.external_hold_until = now + hold_seconds if hold_seconds else 0.0
            self.next_expression_change = self.external_hold_until + random.uniform(4.0, 7.0)

    def _get_expression(self):
        with self.expression_lock:
            return self.expression

    def auto_emotion(self):
        now = time.time()

        with self.expression_lock:
            if now < self.external_hold_until or now < self.next_expression_change:
                return

            choices = [name for name in self.expressions if name != self.expression]
            self.expression = random.choice(choices)
            self.last_change = now
            self.next_expression_change = now + random.uniform(4.5, 7.5)

    def _update_blink(self):
        now = time.time()

        if not self.is_blinking and now >= self.next_blink_time:
            self.is_blinking = True
            self.blink_start = now

        if self.is_blinking and now - self.blink_start >= self.blink_duration:
            self.is_blinking = False
            self.next_blink_time = now + random.uniform(2.0, 5.0)

    def _blink_amount(self):
        if not self.is_blinking:
            return 0.0

        progress = min((time.time() - self.blink_start) / self.blink_duration, 1.0)
        return math.sin(progress * math.pi)

    def update(self):
        self.auto_emotion()
        self._update_blink()

    def handle_touch(self):
        now = time.time()
        if now - self.last_touch_time < 1.0:
            return

        self.last_touch_time = now
        threading.Thread(
            target=webbrowser.open,
            args=(self.homepage_url,),
            kwargs={"new": 0, "autoraise": True},
            daemon=True,
        ).start()

    def _draw_glow(self, center, width, height, alpha=55):
        glow_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        rect = pygame.Rect(0, 0, width, height)
        rect.center = center
        pygame.draw.ellipse(glow_surface, (FACE_GLOW[0], FACE_GLOW[1], FACE_GLOW[2], alpha), rect)
        self.screen.blit(glow_surface, (0, 0))

    def _draw_eye(self, center, expression, blink_amount, now, eye_width, eye_height):
        openness = {
            "happy": 1.0,
            "sad": 0.82,
            "angry": 0.72,
            "sleepy": 0.18,
            "surprised": 1.18,
            "love": 1.0,
        }.get(expression, 1.0)

        current_height = max(8, int(eye_height * openness * (1.0 - blink_amount * 0.92)))
        eye_rect = pygame.Rect(0, 0, eye_width, current_height)
        eye_rect.center = center

        self._draw_glow(center, int(eye_width * 1.6), int(max(current_height, 12) * 2.1))

        if current_height <= 14:
            pygame.draw.line(
                self.screen,
                FACE_COLOR,
                (center[0] - eye_width // 2, center[1]),
                (center[0] + eye_width // 2, center[1]),
                6,
            )
            return

        pygame.draw.ellipse(self.screen, FACE_COLOR, eye_rect)

        pupil_radius = max(6, int(min(eye_width, current_height) * 0.18))
        drift_x = math.sin(now * 0.85 + center[0] * 0.01) * eye_width * 0.07
        drift_y = math.cos(now * 1.1 + center[1] * 0.01) * current_height * 0.09
        pupil_center = (int(center[0] + drift_x), int(center[1] + drift_y))
        pygame.draw.circle(self.screen, SHADOW_COLOR, pupil_center, pupil_radius)

        highlight_radius = max(2, pupil_radius // 3)
        pygame.draw.circle(
            self.screen,
            (180, 245, 255),
            (pupil_center[0] - highlight_radius, pupil_center[1] - highlight_radius),
            highlight_radius,
        )

    def _draw_eyebrow(self, start, end, thickness=6):
        pygame.draw.line(self.screen, FACE_COLOR, start, end, thickness)

    def _draw_heart_eye(self, center, size):
        left_circle = (center[0] - size // 3, center[1] - size // 4)
        right_circle = (center[0] + size // 3, center[1] - size // 4)
        bottom = (center[0], center[1] + size)

        self._draw_glow(center, size * 3, size * 3, alpha=65)
        pygame.draw.circle(self.screen, HEART_COLOR, left_circle, size // 2)
        pygame.draw.circle(self.screen, HEART_COLOR, right_circle, size // 2)
        pygame.draw.polygon(
            self.screen,
            HEART_COLOR,
            [
                (center[0] - size, center[1] - size // 8),
                (center[0] + size, center[1] - size // 8),
                bottom,
            ],
        )

    def _draw_mouth_curve(self, center_x, center_y, width, depth, invert=False, color=FACE_COLOR):
        points = []
        steps = 28

        for index in range(steps):
            ratio = index / (steps - 1)
            x = center_x - width / 2 + width * ratio
            wave = math.sin(math.pi * ratio) * depth
            y = center_y - wave if invert else center_y + wave
            points.append((int(x), int(y)))

        pygame.draw.lines(self.screen, color, False, points, 8)

    def _draw_face(self):
        self.screen.blit(self.background, (0, 0))

        now = time.time()
        expression = self._get_expression()
        blink_amount = self._blink_amount()
        bob = math.sin(now * 1.6) * self.height * 0.008
        sway = math.sin(now * 0.9) * self.width * 0.012

        left_eye_center = (int(self.width * 0.34 - sway), int(self.height * 0.37 + bob))
        right_eye_center = (int(self.width * 0.66 + sway), int(self.height * 0.37 - bob * 0.3))
        eye_width = int(self.width * 0.13)
        eye_height = int(self.height * 0.18)
        mouth_center_x = self.width // 2
        mouth_center_y = int(self.height * 0.67 + bob * 0.4)

        if expression == "love":
            heart_size = max(24, int(min(self.width, self.height) * 0.05))
            self._draw_heart_eye(left_eye_center, heart_size)
            self._draw_heart_eye(right_eye_center, heart_size)
        else:
            self._draw_eye(left_eye_center, expression, blink_amount, now, eye_width, eye_height)
            self._draw_eye(right_eye_center, expression, blink_amount, now, eye_width, eye_height)

        if expression == "angry":
            brow_offset_y = int(self.height * 0.065)
            self._draw_eyebrow(
                (left_eye_center[0] - eye_width // 2, left_eye_center[1] - brow_offset_y),
                (left_eye_center[0] + eye_width // 3, left_eye_center[1] - brow_offset_y // 2),
            )
            self._draw_eyebrow(
                (right_eye_center[0] - eye_width // 3, right_eye_center[1] - brow_offset_y // 2),
                (right_eye_center[0] + eye_width // 2, right_eye_center[1] - brow_offset_y),
            )
        elif expression == "sad":
            brow_offset_y = int(self.height * 0.06)
            self._draw_eyebrow(
                (left_eye_center[0] - eye_width // 2, left_eye_center[1] - brow_offset_y // 2),
                (left_eye_center[0] + eye_width // 3, left_eye_center[1] - brow_offset_y),
                thickness=5,
            )
            self._draw_eyebrow(
                (right_eye_center[0] - eye_width // 3, right_eye_center[1] - brow_offset_y),
                (right_eye_center[0] + eye_width // 2, right_eye_center[1] - brow_offset_y // 2),
                thickness=5,
            )

        if expression in {"happy", "love"}:
            cheek_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            cheek_radius = int(min(self.width, self.height) * 0.04)
            pygame.draw.circle(
                cheek_surface,
                (0, 185, 230, 40),
                (int(self.width * 0.25), int(self.height * 0.57)),
                cheek_radius,
            )
            pygame.draw.circle(
                cheek_surface,
                (0, 185, 230, 40),
                (int(self.width * 0.75), int(self.height * 0.57)),
                cheek_radius,
            )
            self.screen.blit(cheek_surface, (0, 0))

        mouth_width = int(self.width * 0.22)
        mouth_depth = int(self.height * 0.08)

        if expression == "happy":
            self._draw_mouth_curve(mouth_center_x, mouth_center_y, mouth_width, mouth_depth)
        elif expression == "sad":
            self._draw_mouth_curve(
                mouth_center_x,
                mouth_center_y + int(self.height * 0.045),
                mouth_width,
                mouth_depth,
                invert=True,
            )
        elif expression == "angry":
            points = [
                (mouth_center_x - mouth_width // 2, mouth_center_y + 10),
                (mouth_center_x - mouth_width // 6, mouth_center_y),
                (mouth_center_x + mouth_width // 6, mouth_center_y),
                (mouth_center_x + mouth_width // 2, mouth_center_y + 10),
            ]
            pygame.draw.lines(self.screen, FACE_COLOR, False, points, 8)
        elif expression == "sleepy":
            pygame.draw.line(
                self.screen,
                FACE_COLOR,
                (mouth_center_x - mouth_width // 3, mouth_center_y),
                (mouth_center_x + mouth_width // 3, mouth_center_y),
                7,
            )
        elif expression == "surprised":
            self._draw_glow((mouth_center_x, mouth_center_y), mouth_width // 2, mouth_width // 2, alpha=45)
            pygame.draw.circle(self.screen, FACE_COLOR, (mouth_center_x, mouth_center_y), mouth_width // 5, 8)
        elif expression == "love":
            self._draw_mouth_curve(mouth_center_x, mouth_center_y, mouth_width, mouth_depth, color=HEART_COLOR)

    def draw_face(self):
        self._draw_face()


def create_screen():
    display_info = pygame.display.Info()
    width = display_info.current_w or 800
    height = display_info.current_h or 480
    flags = pygame.FULLSCREEN | pygame.NOFRAME
    return pygame.display.set_mode((width, height), flags)


def main():
    screen = create_screen()
    pygame.display.set_caption("Robot Face")
    pygame.mouse.set_visible(False)
    clock = pygame.time.Clock()
    robot = RobotFace(screen)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            elif event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
                robot.handle_touch()

        robot.update()
        robot.draw_face()
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
