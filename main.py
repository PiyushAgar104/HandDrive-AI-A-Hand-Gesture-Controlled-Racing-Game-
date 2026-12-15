"""HandDrive AI - Hand Gesture Controlled Racing Game

Run: python main.py
Dependencies: pygame, opencv-python, mediapipe, numpy
Controls: Move your palm left/right to steer; A/D or arrow keys also work.
         SPACE = start/restart, P = pause, ESC = quit.
"""
import math
import random
import sys

import cv2
import mediapipe as mp
import pygame

# ---------------------------- Configuration ----------------------------
WIDTH, HEIGHT = 1100, 700
FPS = 60
ROAD_TOP = 155
ROAD_BOTTOM = HEIGHT
ROAD_TOP_HALF = 115
ROAD_BOTTOM_HALF = 440
LANE_COUNT = 3

pygame.init()
pygame.font.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("HandDrive AI | Gesture Racing")
clock = pygame.time.Clock()
FONT = pygame.font.SysFont("arial", 22, bold=True)
SMALL = pygame.font.SysFont("arial", 16)
BIG = pygame.font.SysFont("arial", 54, bold=True)

# ---------------------------- Colors -----------------------------------
WHITE = (245, 247, 250)
BLACK = (12, 16, 24)
CYAN = (40, 220, 235)
YELLOW = (255, 210, 55)
RED = (245, 65, 75)
ROAD = (43, 47, 57)

# ---------------------------- Webcam / hand tracking -------------------
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    model_complexity=0,
    min_detection_confidence=0.55,
    min_tracking_confidence=0.55,
)
hand_x = None
smoothed_hand_x = 0.5
frame_counter = 0
last_camera_surface = None


def read_hand():
    """Return normalized palm x (0..1), mirrored for intuitive steering."""
    global frame_counter, hand_x, smoothed_hand_x, last_camera_surface
    ok, frame = cap.read()
    if not ok:
        hand_x = None
        return None
    frame = cv2.flip(frame, 1)
    frame_counter += 1
    if frame_counter % 2 == 0:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)
        if result.multi_hand_landmarks:
            lm = result.multi_hand_landmarks[0].landmark
            # Average palm-base and knuckle landmarks for a stable center.
            raw_x = sum(lm[i].x for i in (0, 5, 9, 13, 17)) / 5.0
            smoothed_hand_x = 0.68 * smoothed_hand_x + 0.32 * raw_x
            hand_x = smoothed_hand_x
        else:
            hand_x = None
    # Small webcam preview for feedback.
    preview = cv2.resize(frame, (240, 180))
    preview = cv2.cvtColor(preview, cv2.COLOR_BGR2RGB)
    last_camera_surface = pygame.surfarray.make_surface(preview.swapaxes(0, 1))
    return hand_x


# ---------------------------- Drawing helpers -------------------------
def lerp(a, b, t):
    return a + (b - a) * t


def road_edges(y):
    t = max(0.0, min(1.0, (y - ROAD_TOP) / (HEIGHT - ROAD_TOP)))
    half = lerp(ROAD_TOP_HALF, ROAD_BOTTOM_HALF, t)
    center = WIDTH / 2 + math.sin(pygame.time.get_ticks() * 0.00025) * 18 * t
    return center - half, center + half


def road_x_at(y, lane_position):
    left, right = road_edges(y)
    return left + (right - left) * lane_position


def draw_road(offset):
    screen.fill((28, 105, 70))
    # roadside bands
    pygame.draw.polygon(screen, (35, 115, 74), [(0, ROAD_TOP), (WIDTH, ROAD_TOP), (WIDTH, HEIGHT), (0, HEIGHT)])
    left_top, right_top = road_edges(ROAD_TOP)
    left_bottom, right_bottom = road_edges(HEIGHT)
    pygame.draw.polygon(screen, ROAD, [(left_top, ROAD_TOP), (right_top, ROAD_TOP), (right_bottom, HEIGHT), (left_bottom, HEIGHT)])
    # road edge lines
    pygame.draw.line(screen, (235, 235, 225), (left_top, ROAD_TOP), (left_bottom, HEIGHT), 7)
    pygame.draw.line(screen, (235, 235, 225), (right_top, ROAD_TOP), (right_bottom, HEIGHT), 7)
    # dashed lane markers with perspective
    for lane in (1, 2):
        for i in range(13):
            phase = (i / 13 + (offset % 1.0) / 13) % 1.0
            y1 = ROAD_TOP + phase * (HEIGHT - ROAD_TOP)
            y2 = min(HEIGHT, y1 + 18 + phase * 25)
            x1 = road_x_at(y1, lane / 3)
            x2 = road_x_at(y2, lane / 3)
            pygame.draw.line(screen, (190, 194, 200), (x1, y1), (x2, y2), max(2, int(2 + phase * 3)))
    # horizon glow
    pygame.draw.line(screen, (90, 180, 145), (0, ROAD_TOP), (WIDTH, ROAD_TOP), 2)


def draw_car(x, y, scale=1.0, color=(40, 155, 245), player=False):
    w = int(58 * scale)
    h = int(105 * scale)
    if w < 5 or h < 8:
        return
    rect = pygame.Rect(int(x - w / 2), int(y - h / 2), w, h)
    # shadow and tires
    pygame.draw.ellipse(screen, (15, 18, 20), (rect.x - 5, rect.bottom - 13, w + 10, max(8, int(22 * scale))))
    tire_w = max(4, int(10 * scale))
    tire_h = max(8, int(27 * scale))
    for tx in (rect.x - tire_w // 2, rect.right - tire_w // 2):
        pygame.draw.rect(screen, (13, 14, 17), (tx, rect.y + int(20 * scale), tire_w, tire_h), border_radius=max(2, int(3 * scale)))
        pygame.draw.rect(screen, (13, 14, 17), (tx, rect.bottom - int(45 * scale), tire_w, tire_h), border_radius=max(2, int(3 * scale)))
    # body
    pygame.draw.rect(screen, color, rect, border_radius=max(5, int(13 * scale)))
    pygame.draw.rect(screen, tuple(min(255, c + 35) for c in color), (rect.x + int(6 * scale), rect.y + int(8 * scale), w - int(12 * scale), h - int(16 * scale)), width=max(1, int(2 * scale)), border_radius=max(4, int(10 * scale)))
    # windshield and rear glass
    glass = (25, 42, 58)
    pygame.draw.polygon(screen, glass, [(rect.x + w*.20, rect.y + h*.22), (rect.x + w*.80, rect.y + h*.22), (rect.x + w*.70, rect.y + h*.43), (rect.x + w*.30, rect.y + h*.43)])
    pygame.draw.polygon(screen, (30, 48, 64), [(rect.x + w*.29, rect.y + h*.58), (rect.x + w*.71, rect.y + h*.58), (rect.x + w*.78, rect.y + h*.77), (rect.x + w*.22, rect.y + h*.77)])
    # lights and center stripe
    pygame.draw.rect(screen, (255, 240, 175), (rect.x + int(6*scale), rect.y + int(5*scale), max(5, int(12*scale)), max(3, int(5*scale))), border_radius=3)
    pygame.draw.rect(screen, (255, 240, 175), (rect.right - int(18*scale), rect.y + int(5*scale), max(5, int(12*scale)), max(3, int(5*scale))), border_radius=3)
    pygame.draw.rect(screen, (230, 35, 45), (rect.x + int(6*scale), rect.bottom - int(10*scale), max(5, int(12*scale)), max(3, int(5*scale))), border_radius=2)
    pygame.draw.rect(screen, (230, 35, 45), (rect.right - int(18*scale), rect.bottom - int(10*scale), max(5, int(12*scale)), max(3, int(5*scale))), border_radius=2)
    if player:
        pygame.draw.line(screen, CYAN, (x, rect.y + int(4*scale)), (x, rect.bottom - int(4*scale)), max(2, int(3*scale)))


def draw_text(text, font, color, x, y, center=False):
    surf = font.render(str(text), True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(surf, rect)


# ---------------------------- Game objects -----------------------------
class TrafficCar:
    def __init__(self, speed):
        self.lane = random.choice((0.17, 0.50, 0.83))
        self.progress = random.uniform(0.0, 0.08)
        self.speed = random.uniform(0.20, 0.34) + speed * 0.0006
        self.color = random.choice(((235, 75, 80), (245, 155, 45), (145, 105, 225), (60, 190, 135), (225, 225, 235)))

    def update(self, dt):
        self.progress += self.speed * dt

    def draw(self):
        y = ROAD_TOP + self.progress * (HEIGHT - ROAD_TOP)
        scale = 0.25 + self.progress * 0.90
        draw_car(road_x_at(y, self.lane), y, scale, self.color)


class Coin:
    def __init__(self):
        self.lane = random.choice((0.17, 0.50, 0.83))
        self.progress = 0.0

    def update(self, dt, speed):
        self.progress += (0.22 + speed * 0.00045) * dt

    def draw(self):
        y = ROAD_TOP + self.progress * (HEIGHT - ROAD_TOP)
        r = max(4, int(12 * (0.3 + self.progress)))
        x = road_x_at(y, self.lane)
        pygame.draw.circle(screen, (145, 95, 15), (int(x), int(y)), r + 2)
        pygame.draw.circle(screen, YELLOW, (int(x), int(y)), r)
        pygame.draw.circle(screen, (255, 245, 170), (int(x - r*.25), int(y - r*.25)), max(2, r//3))


# ---------------------------- Main game state --------------------------
state = "menu"
player_x = WIDTH / 2
player_y = HEIGHT - 115
player_target_x = player_x
traffic = []
coins = []
road_offset = 0.0
speed = 360.0
score = 0.0
coin_count = 0
spawn_timer = 0.0
coin_timer = 0.0
steer_keyboard = 0


def reset_game():
    global state, player_x, player_target_x, traffic, coins, road_offset, speed, score, coin_count, spawn_timer, coin_timer
    state = "playing"
    player_x = WIDTH / 2
    player_target_x = player_x
    traffic = []
    coins = []
    road_offset = 0.0
    speed = 360.0
    score = 0.0
    coin_count = 0
    spawn_timer = 0.0
    coin_timer = 1.5


def draw_hud(hand_detected):
    pygame.draw.rect(screen, (10, 17, 28), (18, 18, 265, 104), border_radius=14)
    draw_text(f"SCORE  {int(score):06d}", FONT, WHITE, 34, 31)
    draw_text(f"SPEED  {int(speed / 4)} km/h", SMALL, CYAN, 34, 66)
    draw_text(f"COINS  {coin_count}", SMALL, YELLOW, 34, 89)
    status = "HAND TRACKING" if hand_detected else "KEYBOARD / NO HAND"
    draw_text(status, SMALL, CYAN if hand_detected else (255, 190, 90), WIDTH - 260, 24)
    draw_text("A/D or   |  P: Pause  |  ESC: Quit", SMALL, WHITE, WIDTH - 340, 48)
    if last_camera_surface is not None:
        preview = pygame.transform.smoothscale(last_camera_surface, (160, 120))
        screen.blit(preview, (WIDTH - 180, HEIGHT - 140))
        pygame.draw.rect(screen, WHITE, (WIDTH - 180, HEIGHT - 140, 160, 120), 2)


running = True
while running:
    dt = min(clock.tick(FPS) / 1000.0, 0.04)
    hand_position = read_hand()
    hand_detected = hand_position is not None

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key in (pygame.K_SPACE, pygame.K_RETURN) and state in ("menu", "gameover"):
                reset_game()
            elif event.key == pygame.K_p and state == "playing":
                state = "paused"
            elif event.key == pygame.K_p and state == "paused":
                state = "playing"

    keys = pygame.key.get_pressed()
    if state == "playing":
        if hand_detected:
            # Map the mirrored palm coordinate to the road's usable width.
            left, right = road_edges(HEIGHT - 115)
            player_target_x = left + 48 + hand_position * (right - left - 96)
        else:
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                player_target_x -= 520 * dt
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                player_target_x += 520 * dt
        left, right = road_edges(HEIGHT - 115)
        player_target_x = max(left + 38, min(right - 38, player_target_x))
        player_x += (player_target_x - player_x) * min(1.0, 10 * dt)

        speed = min(850.0, speed + 8.0 * dt)
        score += speed * dt * 0.045
        road_offset += speed * dt / 260.0
        spawn_timer -= dt
        coin_timer -= dt
        if spawn_timer <= 0:
            traffic.append(TrafficCar(speed))
            spawn_timer = max(0.48, 1.15 - speed / 1500) * random.uniform(0.75, 1.15)
        if coin_timer <= 0:
            coins.append(Coin())
            coin_timer = random.uniform(1.4, 2.3)

        for car in traffic:
            car.update(dt)
        for coin in coins:
            coin.update(dt, speed)
        traffic = [car for car in traffic if car.progress < 1.15]
        coins = [coin for coin in coins if coin.progress < 1.10]

        # Collision and coin collection use screen-space distance near the player.
        for car in traffic:
            y = ROAD_TOP + car.progress * (HEIGHT - ROAD_TOP)
            x = road_x_at(y, car.lane)
            if abs(y - player_y) < 62 and abs(x - player_x) < 43:
                state = "gameover"
                break
        for coin in coins[:]:
            y = ROAD_TOP + coin.progress * (HEIGHT - ROAD_TOP)
            x = road_x_at(y, coin.lane)
            if abs(y - player_y) < 42 and abs(x - player_x) < 42:
                coins.remove(coin)
                coin_count += 1
                score += 100

    # Draw scene
    draw_road(road_offset)
    for coin in coins:
        coin.draw()
    for car in sorted(traffic, key=lambda item: item.progress):
        car.draw()
    if state != "gameover":
        draw_car(player_x, player_y, 1.0, (35, 145, 245), player=True)
    draw_hud(hand_detected)

    if state == "menu":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 10, 20, 170))
        screen.blit(overlay, (0, 0))
        draw_text("HANDDRIVE AI", BIG, CYAN, WIDTH//2, 235, True)
        draw_text("HAND GESTURE CONTROLLED RACING", FONT, WHITE, WIDTH//2, 292, True)
        draw_text("Move your palm left / right to steer", FONT, WHITE, WIDTH//2, 365, True)
        draw_text("Press SPACE to start  |  A/D or arrow keys as backup", SMALL, YELLOW, WIDTH//2, 415, True)
    elif state == "paused":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 10, 20, 155))
        screen.blit(overlay, (0, 0))
        draw_text("PAUSED", BIG, YELLOW, WIDTH//2, HEIGHT//2 - 25, True)
        draw_text("Press P to continue", FONT, WHITE, WIDTH//2, HEIGHT//2 + 35, True)
    elif state == "gameover":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((5, 10, 20, 175))
        screen.blit(overlay, (0, 0))
        draw_text("CRASHED!", BIG, RED, WIDTH//2, 245, True)
        draw_text(f"Final score: {int(score)}     Coins: {coin_count}", FONT, WHITE, WIDTH//2, 325, True)
        draw_text("Press SPACE to race again", FONT, YELLOW, WIDTH//2, 385, True)

    pygame.display.flip()

# Clean shutdown
hands.close()
cap.release()
pygame.quit()
sys.exit()
