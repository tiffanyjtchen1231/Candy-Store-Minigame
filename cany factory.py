import pygame
import random
import math

# ==========================================
# CONFIGURATION & GAME DATA
# ==========================================
SCREEN_W, SCREEN_H = 1280, 800
FPS = 60
DAY_DURATION = 300  # 5 minutes (300 seconds) per day

WORKER_HIRE_COST = 150
WORKER_DAILY_WAGE = 40
MAX_WORKERS = 3
WORKER_UNLOCK_DAY = 3  # Unlocks after completing Day 3 (for Day 4+)

DIFFICULTIES = [
    {"name": "Easy",   "goal": 5000,  "color": (85, 210, 125),  "desc": "Goal: $5,000"},
    {"name": "Medium", "goal": 10000, "color": (250, 155, 70),  "desc": "Goal: $10,000"},
    {"name": "Hard",   "goal": 30000, "color": (240, 90, 105),  "desc": "Goal: $30,000"},
]

# Cartoon Color Palette
OUTLINE = (48, 34, 48)
BG_GRASS = (118, 188, 122)
BG_GRASS_DARK = (98, 168, 104)
SIDEWALK = (225, 215, 205)
FLOOR_CREAM = (255, 246, 234)
FLOOR_PINK = (255, 228, 236)
RUG_COLOR = (255, 205, 218)
RUG_BORDER = (235, 130, 165)
WALL_COLOR = (135, 92, 118)
WALL_TRIM = (255, 195, 210)
DOCK_COLOR = (224, 184, 138)
WHITE = (255, 255, 255)
BLACK = (30, 25, 32)
GOLD = (255, 210, 65)
GREEN = (85, 210, 125)
RED = (240, 90, 105)
BLUE = (85, 175, 245)
ORANGE = (250, 155, 70)
PINK = (255, 110, 160)
PINK_LIGHT = (255, 195, 218)
CREAM = (255, 244, 230)
CHOC_PANEL = (122, 74, 58)
CHOC_DARK = (96, 56, 44)
GRAY = (155, 160, 172)
DARK_GRAY = (62, 66, 82)

CANDY_TYPES = {
    "hard_candy": {
        "name": "Hard Candy",
        "material": "Sugar",
        "mat_cost": 6,
        "machine_cost": 90,
        "process_time": 3.5,
        "batch_size": 3,
        "sell_price": 12,
        "rep_gain": 1,
        "color": (255, 85, 145),
        "accent": (255, 185, 210),
        "mat_color": (245, 248, 255),
    },
    "chocolate": {
        "name": "Chocolate",
        "material": "Cocoa",
        "mat_cost": 12,
        "machine_cost": 140,
        "process_time": 4.5,
        "batch_size": 3,
        "sell_price": 22,
        "rep_gain": 2,
        "color": (128, 72, 46),
        "accent": (175, 112, 78),
        "mat_color": (170, 110, 75),
    },
    "gummies": {
        "name": "Gummies",
        "material": "Gelatin",
        "mat_cost": 18,
        "machine_cost": 240,
        "process_time": 5.0,
        "batch_size": 4,
        "sell_price": 24,
        "rep_gain": 2,
        "color": (75, 220, 130),
        "accent": (175, 250, 200),
        "mat_color": (185, 248, 205),
    },
    "taffy": {
        "name": "Taffy",
        "material": "Corn Syrup",
        "mat_cost": 24,
        "machine_cost": 360,
        "process_time": 5.5,
        "batch_size": 4,
        "sell_price": 32,
        "rep_gain": 3,
        "color": (255, 185, 60),
        "accent": (255, 230, 145),
        "mat_color": (255, 228, 150),
    },
    "lollipops": {
        "name": "Lollipops",
        "material": "Fruit Mix",
        "mat_cost": 32,
        "machine_cost": 500,
        "process_time": 6.0,
        "batch_size": 4,
        "sell_price": 45,
        "rep_gain": 4,
        "color": (175, 95, 255),
        "accent": (225, 180, 255),
        "mat_color": (225, 180, 255),
    },
}

# 5 Expandable Space Levels!
SPACE_LEVELS = {
    1: {"rect": pygame.Rect(60, 135, 620, 420),  "max_machines": 2,  "max_shelves": 3,  "cost": 200},
    2: {"rect": pygame.Rect(60, 130, 760, 515),  "max_machines": 4,  "max_shelves": 6,  "cost": 400},
    3: {"rect": pygame.Rect(60, 125, 895, 535),  "max_machines": 6,  "max_shelves": 9,  "cost": 700},
    4: {"rect": pygame.Rect(55, 122, 1035, 560), "max_machines": 8,  "max_shelves": 12, "cost": 1100},
    5: {"rect": pygame.Rect(50, 120, 1180, 605), "max_machines": 10, "max_shelves": 14, "cost": 0},
}

# Advertisements increase POPULARITY (which controls how many customers arrive!)
ADS = [
    {"name": "Local Flyers",  "cost": 50,  "pop": 5},
    {"name": "Radio Spot",    "cost": 140, "pop": 15},
    {"name": "TV Commercial", "cost": 300, "pop": 35},
]

# 10 Machine slots unlocked progressively across Space Levels 1..5
MACHINE_SLOTS = [
    # Level 1 (2)
    (300, 155), (435, 155),
    # Level 2 (4)
    (570, 155), (705, 155),
    # Level 3 (6)
    (840, 155), (300, 280),
    # Level 4 (8)
    (975, 155), (435, 280),
    # Level 5 (10)
    (1110, 155), (570, 280),
]

# 14 Shelf slots unlocked progressively across Space Levels 1..5
SHELF_SLOTS = [
    # Level 1 (3)
    (300, 405), (435, 405), (570, 405),
    # Level 2 (6)
    (705, 405), (300, 530), (435, 530),
    # Level 3 (9)
    (840, 405), (570, 530), (705, 530),
    # Level 4 (12)
    (975, 405), (840, 530), (975, 530),
    # Level 5 (14)
    (1110, 405), (1110, 530),
]


# ==========================================
# CARTOON DRAWING HELPERS
# ==========================================
def draw_cartoon_rect(surf, color, rect, radius=10, outline_w=3, shadow=False, glossy=False):
    if shadow:
        sh = pygame.Rect(rect.x + 4, rect.y + 6, rect.w, rect.h)
        pygame.draw.rect(surf, (45, 35, 45), sh, border_radius=radius)
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if glossy and rect.h > 14:
        shine_col = tuple(min(255, c + 45) for c in color)
        pygame.draw.rect(surf, shine_col, (rect.x + 5, rect.y + 3, rect.w - 10, 6), border_radius=4)
    pygame.draw.rect(surf, OUTLINE, rect, outline_w, border_radius=radius)


def draw_candy_icon(surf, candy_key, x, y, r=10):
    data = CANDY_TYPES[candy_key]
    col = data["color"]
    acc = data["accent"]

    if candy_key == "hard_candy":
        pygame.draw.polygon(surf, acc, [(x - r - 4, y - 5), (x - r + 2, y), (x - r - 4, y + 5)])
        pygame.draw.polygon(surf, acc, [(x + r + 4, y - 5), (x + r - 2, y), (x + r + 4, y + 5)])
        pygame.draw.circle(surf, col, (x, y), r)
        pygame.draw.circle(surf, OUTLINE, (x, y), r, 2)
        pygame.draw.circle(surf, WHITE, (x - r // 3, y - r // 3), max(2, r // 4))

    elif candy_key == "chocolate":
        rect = pygame.Rect(x - r, y - int(r * 0.75), r * 2, int(r * 1.5))
        pygame.draw.rect(surf, col, rect, border_radius=4)
        pygame.draw.rect(surf, OUTLINE, rect, 2, border_radius=4)
        pygame.draw.line(surf, acc, (rect.x + 3, rect.y + 3), (rect.right - 4, rect.y + 3), 2)
        pygame.draw.line(surf, OUTLINE, (x, rect.y + 2), (x, rect.bottom - 2), 1)

    elif candy_key == "gummies":
        pygame.draw.circle(surf, col, (x - r + 2, y - r + 2), max(3, r // 2))
        pygame.draw.circle(surf, OUTLINE, (x - r + 2, y - r + 2), max(3, r // 2), 2)
        pygame.draw.circle(surf, col, (x + r - 2, y - r + 2), max(3, r // 2))
        pygame.draw.circle(surf, OUTLINE, (x + r - 2, y - r + 2), max(3, r // 2), 2)
        pygame.draw.circle(surf, col, (x, y), r)
        pygame.draw.circle(surf, OUTLINE, (x, y), r, 2)
        pygame.draw.circle(surf, acc, (x - 3, y - 3), max(2, r // 4))

    elif candy_key == "taffy":
        rect = pygame.Rect(x - r - 1, y - r // 2, r * 2 + 2, r)
        pygame.draw.rect(surf, col, rect, border_radius=5)
        pygame.draw.rect(surf, OUTLINE, rect, 2, border_radius=5)
        pygame.draw.line(surf, acc, (x - 4, y - r // 2 + 2), (x + 2, y + r // 2 - 2), 2)

    elif candy_key == "lollipops":
        pygame.draw.line(surf, WHITE, (x, y), (x, y + r + 5), 3)
        pygame.draw.circle(surf, col, (x, y - 2), r)
        pygame.draw.circle(surf, OUTLINE, (x, y - 2), r, 2)
        pygame.draw.circle(surf, acc, (x, y - 2), max(3, r // 2), 2)
        pygame.draw.circle(surf, WHITE, (x - 3, y - 5), 2)


def draw_lollipop_tree(surf, x, y, color, stripe):
    pygame.draw.ellipse(surf, BG_GRASS_DARK, (x - 20, y + 18, 40, 12))
    pygame.draw.rect(surf, WHITE, (x - 4, y, 8, 26), border_radius=3)
    pygame.draw.rect(surf, OUTLINE, (x - 4, y, 8, 26), 2, border_radius=3)
    pygame.draw.circle(surf, color, (x, y - 10), 20)
    pygame.draw.circle(surf, stripe, (x, y - 10), 12, 3)
    pygame.draw.circle(surf, OUTLINE, (x, y - 10), 20, 3)
    pygame.draw.circle(surf, WHITE, (x - 7, y - 17), 4)


def draw_frosted_panel(surf, rect, icing_color):
    draw_cartoon_rect(surf, CHOC_PANEL, rect, radius=16, outline_w=3, shadow=True)
    inner = rect.inflate(-10, -10)
    pygame.draw.rect(surf, CHOC_DARK, inner, border_radius=12)

    icing_top = pygame.Rect(rect.x + 3, rect.y + 3, rect.w - 6, 34)
    pygame.draw.rect(surf, icing_color, icing_top, border_radius=12)
    for sx in range(rect.x + 18, rect.right - 14, 28):
        pygame.draw.circle(surf, icing_color, (sx, rect.y + 35), 11)
    pygame.draw.line(surf, OUTLINE, (rect.x + 4, rect.y + 38), (rect.right - 4, rect.y + 38), 2)

    sprinkle_cols = [GOLD, GREEN, BLUE, WHITE, ORANGE]
    for idx, sx in enumerate(range(rect.x + 22, rect.right - 22, 36)):
        scol = sprinkle_cols[idx % len(sprinkle_cols)]
        sy = rect.y + 11 + (idx % 2) * 14
        pygame.draw.line(surf, scol, (sx, sy), (sx + 6, sy + (3 if idx % 2 == 0 else -3)), 3)

    pygame.draw.rect(surf, OUTLINE, rect, 3, border_radius=16)


def draw_candy_wallpaper(surf):
    surf.fill((255, 224, 236))
    stripe_w = 50
    for x in range(0, SCREEN_W, stripe_w * 2):
        pygame.draw.rect(surf, (255, 238, 245), (x, 0, stripe_w, SCREEN_H))
    for i, sx in enumerate(range(0, SCREEN_W, 40)):
        acol = (255, 90, 135) if i % 2 == 0 else WHITE
        pygame.draw.rect(surf, acol, (sx, 0, 40, 22))
        pygame.draw.circle(surf, acol, (sx + 20, 22), 20)
        pygame.draw.arc(surf, OUTLINE, (sx, 2, 40, 40), math.pi, 2 * math.pi, 2)


# ==========================================
# GAME OBJECT CLASSES
# ==========================================
class FloatingText:
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.timer = 1.4

    def update(self, dt):
        self.y -= 30 * dt
        self.timer -= dt
        return self.timer > 0

    def draw(self, surf, font):
        alpha = max(0, min(255, int(255 * (self.timer / 1.4))))
        shadow = font.render(self.text, True, OUTLINE)
        txt = font.render(self.text, True, self.color)
        shadow.set_alpha(alpha)
        txt.set_alpha(alpha)
        surf.blit(shadow, (self.x - txt.get_width() // 2 + 2, self.y + 2))
        surf.blit(txt, (self.x - txt.get_width() // 2, self.y))


class Machine:
    def __init__(self, slot_idx, candy_key):
        self.slot_idx = slot_idx
        x, y = MACHINE_SLOTS[slot_idx]
        self.rect = pygame.Rect(x, y, 88, 88)
        self.candy_key = candy_key
        self.data = CANDY_TYPES[candy_key]
        self.level = 1
        self.total_spent = self.data["machine_cost"]
        self.state = "idle"
        self.progress = 0.0

    def get_process_time(self):
        mult = {1: 1.0, 2: 0.75, 3: 0.55}[self.level]
        return self.data["process_time"] * mult

    def get_batch_size(self):
        return self.data["batch_size"] + (self.level - 1)

    def get_upgrade_cost(self):
        if self.level == 1:
            return int(self.data["machine_cost"] * 0.85)
        elif self.level == 2:
            return int(self.data["machine_cost"] * 1.4)
        return 0

    def get_sell_value(self):
        return int(self.total_spent * 0.65)

    def start(self):
        self.state = "working"
        self.progress = 0.0

    def update(self, dt):
        if self.state == "working":
            self.progress += dt
            if self.progress >= self.get_process_time():
                self.state = "done"
                self.progress = self.get_process_time()

    def draw(self, surf, font_sm):
        t = pygame.time.get_ticks()

        if self.state == "working":
            for i in range(3):
                phase = ((t * 0.002) + i * 0.33) % 1.0
                sx = self.rect.centerx + int(math.sin(phase * 6 + i) * 6)
                sy = self.rect.y - 16 - int(phase * 26)
                sr = max(2, int(8 * (1.0 - phase * 0.6)))
                pygame.draw.circle(surf, WHITE, (sx, sy), sr)
                pygame.draw.circle(surf, (210, 215, 225), (sx, sy), sr, 1)

        funnel = pygame.Rect(self.rect.centerx - 15, self.rect.y - 13, 30, 17)
        draw_cartoon_rect(surf, GRAY, funnel, radius=5, outline_w=2)
        pygame.draw.rect(surf, DARK_GRAY, (funnel.x - 3, funnel.y, funnel.w + 6, 5), border_radius=3)

        chute = pygame.Rect(self.rect.centerx - 22, self.rect.bottom - 5, 44, 10)
        draw_cartoon_rect(surf, GRAY, chute, radius=4, outline_w=2)

        border_col = GOLD if self.level >= 2 else DARK_GRAY
        draw_cartoon_rect(surf, border_col, self.rect, radius=14, outline_w=3, shadow=True)
        inner = self.rect.inflate(-10, -10)
        pygame.draw.rect(surf, self.data["color"], inner, border_radius=10)
        pygame.draw.rect(surf, OUTLINE, inner, 2, border_radius=10)

        pygame.draw.rect(surf, self.data["accent"], (inner.x + 6, inner.y + 4, inner.w - 12, 7), border_radius=4)
        for rx, ry in ((inner.x + 5, inner.y + 5), (inner.right - 5, inner.y + 5)):
            pygame.draw.circle(surf, WHITE, (rx, ry), 2)

        led_col = GREEN if self.state == "done" else (GOLD if self.state == "working" else RED)
        pygame.draw.circle(surf, led_col, (inner.right - 8, inner.y + 15), 4)
        pygame.draw.circle(surf, OUTLINE, (inner.right - 8, inner.y + 15), 4, 1)

        gx, gy = inner.x + 11, inner.y + 16
        pygame.draw.circle(surf, WHITE, (gx, gy), 6)
        pygame.draw.circle(surf, OUTLINE, (gx, gy), 6, 1)
        g_angle = (t * 0.01) if self.state == "working" else (-0.8 if self.state == "idle" else 0.8)
        pygame.draw.line(surf, RED, (gx, gy), (gx + int(math.cos(g_angle) * 4), gy + int(math.sin(g_angle) * 4)), 2)

        center = self.rect.center
        pygame.draw.circle(surf, (42, 38, 52), (center[0], center[1] - 1), 20)
        pygame.draw.circle(surf, OUTLINE, (center[0], center[1] - 1), 20, 2)

        if self.state == "working":
            px = center[0] + int(math.cos(t * 0.01) * 9)
            py = (center[1] - 1) + int(math.sin(t * 0.01) * 9)
            pygame.draw.circle(surf, GOLD, (px, py), 6)

            bar_bg = pygame.Rect(self.rect.x + 10, self.rect.bottom - 19, self.rect.w - 20, 10)
            pygame.draw.rect(surf, BLACK, bar_bg, border_radius=5)
            ratio = min(1.0, self.progress / self.get_process_time())
            bar_fg = pygame.Rect(bar_bg.x + 1, bar_bg.y + 1, int((bar_bg.w - 2) * ratio), bar_bg.h - 2)
            pygame.draw.rect(surf, GREEN, bar_fg, border_radius=4)

        elif self.state == "done":
            pygame.draw.circle(surf, GOLD, (center[0], center[1] - 1), 17)
            draw_candy_icon(surf, self.candy_key, center[0], center[1] - 1, 9)
            ready_txt = font_sm.render("READY!", True, WHITE)
            surf.blit(ready_txt, (center[0] - ready_txt.get_width() // 2, self.rect.bottom - 21))
        else:
            draw_candy_icon(surf, self.candy_key, center[0], center[1] - 1, 8)
            idle_txt = font_sm.render(self.data["material"], True, WHITE)
            surf.blit(idle_txt, (center[0] - idle_txt.get_width() // 2, self.rect.bottom - 21))

        stars = "★" * self.level
        name_txt = font_sm.render(f"{self.data['name']} {stars}", True, OUTLINE)
        surf.blit(name_txt, (center[0] - name_txt.get_width() // 2, self.rect.y - 30))


class Shelf:
    def __init__(self, slot_idx):
        self.slot_idx = slot_idx
        x, y = SHELF_SLOTS[slot_idx]
        self.rect = pygame.Rect(x, y, 90, 66)
        self.capacity = 8
        self.items = []

    def add_batch(self, candy_key, count):
        space = self.capacity - len(self.items)
        added = min(space, count)
        for _ in range(added):
            self.items.append(candy_key)
        return added

    def take_candy(self):
        if self.items:
            return self.items.pop(0)
        return None

    def draw(self, surf, font_sm):
        draw_cartoon_rect(surf, (150, 96, 56), self.rect, radius=10, outline_w=3, shadow=True)
        inner = self.rect.inflate(-10, -10)
        pygame.draw.rect(surf, (224, 174, 118), inner, border_radius=7)
        pygame.draw.line(surf, (185, 130, 82), (inner.x + 2, inner.centery + 2), (inner.right - 2, inner.centery + 2), 2)

        for i in range(6):
            scol = (255, 105, 150) if i % 2 == 0 else WHITE
            pygame.draw.rect(surf, scol, (self.rect.x + 5 + i * 13, self.rect.y + 3, 13, 8))
        pygame.draw.rect(surf, OUTLINE, (self.rect.x + 4, self.rect.y + 3, self.rect.w - 8, 8), 1, border_radius=3)

        for i, ckey in enumerate(self.items):
            row = i // 4
            col = i % 4
            cx = self.rect.x + 19 + col * 17
            cy = self.rect.y + 24 + row * 22
            draw_candy_icon(surf, ckey, cx, cy, 6)

        pygame.draw.line(surf, WHITE, (inner.x + 6, inner.y + 12), (inner.x + 18, inner.y + 4), 2)

        lbl = font_sm.render(f"Shelf ({len(self.items)}/{self.capacity})", True, OUTLINE)
        surf.blit(lbl, (self.rect.centerx - lbl.get_width() // 2, self.rect.bottom + 3))


class Customer:
    def __init__(self, door_pos, shelves, spawn_offset=(0, 0)):
        self.x = float(door_pos[0] + spawn_offset[0])
        self.y = float(door_pos[1] + spawn_offset[1])
        self.door_pos = door_pos
        self.speed = random.uniform(95, 145)
        self.shirt_color = random.choice([
            (100, 175, 245), (255, 130, 175), (145, 215, 110),
            (255, 185, 85), (185, 140, 250)
        ])
        self.hair_color = random.choice([
            (85, 50, 35), (45, 40, 50), (235, 195, 95), (195, 85, 55)
        ])
        self.hat_color = random.choice([(255, 90, 110), (90, 200, 180), (255, 210, 80), None, None])
        self.skin = random.choice([(255, 216, 180), (235, 185, 145), (185, 130, 95)])
        self.walk_phase = random.uniform(0, 6.28)
        self.facing = (0, -1)

        self.state = "entering"
        self.browse_timer = random.uniform(0.9, 1.4)
        self.happy = None
        self.bought_candy = None

        stocked = [s for s in shelves if len(s.items) > 0]
        self.target_shelf = random.choice(stocked) if stocked else random.choice(shelves)
        self.target_pos = (
            self.target_shelf.rect.centerx + random.randint(-26, 26),
            self.target_shelf.rect.bottom + random.randint(18, 34),
        )

    def move_toward(self, tx, ty, dt):
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)
        if dist < 6:
            return True
        nx, ny = dx / dist, dy / dist
        self.facing = (nx, ny)
        self.x += nx * self.speed * dt
        self.y += ny * self.speed * dt
        self.walk_phase += dt * 12
        return False

    def update(self, dt, shelves):
        if not shelves:
            self.state = "leaving"
        if self.state == "entering":
            if len(self.target_shelf.items) == 0:
                stocked = [s for s in shelves if len(s.items) > 0]
                if stocked:
                    self.target_shelf = random.choice(stocked)
                    self.target_pos = (
                        self.target_shelf.rect.centerx + random.randint(-26, 26),
                        self.target_shelf.rect.bottom + random.randint(18, 34),
                    )

            if self.move_toward(self.target_pos[0], self.target_pos[1], dt):
                self.state = "browsing"

        elif self.state == "browsing":
            if len(self.target_shelf.items) == 0:
                stocked = [s for s in shelves if len(s.items) > 0]
                if stocked:
                    self.target_shelf = random.choice(stocked)
                    self.target_pos = (
                        self.target_shelf.rect.centerx + random.randint(-26, 26),
                        self.target_shelf.rect.bottom + random.randint(18, 34),
                    )
                    self.state = "entering"
                    return None, None

            self.browse_timer -= dt
            if self.browse_timer <= 0:
                candy = self.target_shelf.take_candy()
                if candy:
                    self.happy = True
                    self.bought_candy = candy
                else:
                    self.happy = False
                self.state = "leaving"
                return self.happy, self.bought_candy

        elif self.state == "leaving":
            if self.move_toward(self.door_pos[0], self.door_pos[1] + 25, dt):
                return "despawn", None

        return None, None

    def draw(self, surf):
        ix, iy = int(self.x), int(self.y)
        bob = int(math.sin(self.walk_phase) * 2) if self.state != "browsing" else 0
        foot = int(math.sin(self.walk_phase) * 4) if self.state != "browsing" else 0

        pygame.draw.ellipse(surf, (185, 170, 165), (ix - 13, iy + 13, 26, 9))
        pygame.draw.circle(surf, (60, 45, 50), (ix - 6, iy + 14 + foot), 4)
        pygame.draw.circle(surf, (60, 45, 50), (ix + 6, iy + 14 - foot), 4)

        shirt = pygame.Rect(ix - 11, iy - 1 + bob, 22, 16)
        pygame.draw.rect(surf, self.shirt_color, shirt, border_radius=7)
        pygame.draw.rect(surf, OUTLINE, shirt, 2, border_radius=7)

        pygame.draw.circle(surf, self.skin, (ix, iy - 11 + bob), 12)
        pygame.draw.circle(surf, OUTLINE, (ix, iy - 11 + bob), 12, 2)
        pygame.draw.arc(surf, self.hair_color, (ix - 11, iy - 23 + bob, 22, 12), 0, math.pi, 5)

        if self.hat_color:
            pygame.draw.rect(surf, self.hat_color, (ix - 10, iy - 24 + bob, 20, 7), border_radius=4)
            pygame.draw.rect(surf, OUTLINE, (ix - 10, iy - 24 + bob, 20, 7), 2, border_radius=4)

        # Second-image pixel eyes
        ex = int(self.facing[0] * 1.5)
        for side in (-1, 1):
            eye_x = ix + side * 5 + ex
            eye_y = iy - 11 + bob
            eye_rect = pygame.Rect(eye_x - 3, eye_y - 3, 6, 7)

            pygame.draw.rect(surf, WHITE, eye_rect)
            pygame.draw.rect(surf, OUTLINE, (eye_rect.x, eye_rect.y, 6, 2))
            if side == -1:
                pygame.draw.rect(surf, OUTLINE, (eye_rect.right - 2, eye_rect.y, 2, 7))
            else:
                pygame.draw.rect(surf, OUTLINE, (eye_rect.x, eye_rect.y, 2, 7))

        if self.happy is False:
            pygame.draw.arc(surf, OUTLINE, (ix - 3 + ex, iy - 5 + bob, 6, 4), 0, math.pi, 2)
        else:
            pygame.draw.arc(surf, OUTLINE, (ix - 3 + ex, iy - 7 + bob, 6, 4), math.pi, 2 * math.pi, 2)

        if self.happy is True:
            bubble = pygame.Rect(ix + 10, iy - 38 + bob, 24, 22)
            draw_cartoon_rect(surf, WHITE, bubble, radius=8, outline_w=2)
            draw_candy_icon(surf, self.bought_candy, bubble.centerx, bubble.centery, 6)
        elif self.happy is False:
            bubble = pygame.Rect(ix + 8, iy - 36 + bob, 18, 18)
            draw_cartoon_rect(surf, RED, bubble, radius=8, outline_w=2)
            pygame.draw.line(surf, WHITE, (bubble.centerx, bubble.y + 3), (bubble.centerx, bubble.y + 10), 2)
            pygame.draw.circle(surf, WHITE, (bubble.centerx, bubble.y + 14), 1)


class Worker:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.speed = 180
        self.held_item = None
        self.bob_phase = random.uniform(0, 6.28)
        self.facing = (0, 1)
        self.moving = False

    def move_toward(self, tx, ty, dt):
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)
        if dist < 10:
            self.moving = False
            return True
        self.moving = True
        nx, ny = dx / dist, dy / dist
        self.facing = (nx, ny)
        self.x += nx * self.speed * dt
        self.y += ny * self.speed * dt
        self.bob_phase += dt * 13
        return False

    def update(self, dt, game):
        if self.held_item and self.held_item[0] == "candy":
            _, ckey, cnt = self.held_item
            open_shelves = [s for s in game.shelves if len(s.items) < s.capacity]
            if open_shelves:
                target = min(open_shelves, key=lambda s: math.hypot(s.rect.centerx - self.x, s.rect.centery - self.y))
                if self.move_toward(target.rect.centerx, target.rect.bottom + 14, dt):
                    added = target.add_batch(ckey, cnt)
                    if added > 0:
                        rem = cnt - added
                        self.held_item = ("candy", ckey, rem) if rem > 0 else None
                        game.add_float(target.rect.centerx, target.rect.top, f"Staff +{added}", BLUE)
            return

        if self.held_item and self.held_item[0] == "material":
            _, mkey = self.held_item
            idle_match = [m for m in game.machines if m.candy_key == mkey and m.state == "idle"]
            if idle_match:
                target = min(idle_match, key=lambda m: math.hypot(m.rect.centerx - self.x, m.rect.centery - self.y))
                if self.move_toward(target.rect.centerx, target.rect.bottom + 14, dt):
                    target.start()
                    self.held_item = None
            return

        open_shelves = [s for s in game.shelves if len(s.items) < s.capacity]
        done_machines = [m for m in game.machines if m.state == "done"]
        if done_machines and open_shelves:
            target = min(done_machines, key=lambda m: math.hypot(m.rect.centerx - self.x, m.rect.centery - self.y))
            if self.move_toward(target.rect.centerx, target.rect.bottom + 14, dt):
                self.held_item = ("candy", target.candy_key, target.get_batch_size())
                target.state = "idle"
                target.progress = 0.0
            return

        needed = [m for m in game.machines if m.state == "idle" and game.dock_inventory[m.candy_key] > 0]
        if needed:
            target_m = needed[0]
            dock_spot = (game.dock_rect.right + 12, game.dock_rect.centery)
            if self.move_toward(dock_spot[0], dock_spot[1], dt):
                if game.dock_inventory[target_m.candy_key] > 0:
                    game.dock_inventory[target_m.candy_key] -= 1
                    self.held_item = ("material", target_m.candy_key)
            return

        self.move_toward(230, 320, dt)

    def draw(self, surf, font_sm):
        ix, iy = int(self.x), int(self.y)
        bob = int(math.sin(self.bob_phase) * 2) if self.moving else 0
        swing = int(math.sin(self.bob_phase) * 4) if self.moving else 0

        pygame.draw.ellipse(surf, (180, 165, 160), (ix - 14, iy + 14, 28, 10))
        pygame.draw.circle(surf, (65, 50, 40), (ix - 6, iy + 15 + swing), 5)
        pygame.draw.circle(surf, (65, 50, 40), (ix + 6, iy + 15 - swing), 5)

        for side, off in ((-1, -swing), (1, swing)):
            hy = (iy - 18 + bob) if self.held_item else (iy + 8 + off + bob)
            pygame.draw.line(surf, WHITE, (ix + side * 11, iy + 1 + bob), (ix + side * 14, hy), 5)
            pygame.draw.circle(surf, (255, 225, 140), (ix + side * 14, hy), 4)
            pygame.draw.circle(surf, OUTLINE, (ix + side * 14, hy), 4, 1)

        body = pygame.Rect(ix - 12, iy - 2 + bob, 24, 17)
        pygame.draw.rect(surf, WHITE, body, border_radius=7)
        overalls = pygame.Rect(ix - 10, iy + 3 + bob, 20, 12)
        pygame.draw.rect(surf, (75, 195, 165), overalls, border_radius=4)
        pygame.draw.rect(surf, OUTLINE, body, 2, border_radius=7)
        pygame.draw.circle(surf, GOLD, (ix - 5, iy + 5 + bob), 2)
        pygame.draw.circle(surf, GOLD, (ix + 5, iy + 5 + bob), 2)

        pygame.draw.circle(surf, (255, 212, 176), (ix, iy - 12 + bob), 11)
        pygame.draw.circle(surf, OUTLINE, (ix, iy - 12 + bob), 11, 2)

        # Second-image pixel eyes (matching customers)
        ex = int(self.facing[0] * 1.5)
        for side in (-1, 1):
            eye_x = ix + side * 5 + ex
            eye_y = iy - 12 + bob
            eye_rect = pygame.Rect(eye_x - 3, eye_y - 3, 6, 7)

            pygame.draw.rect(surf, WHITE, eye_rect)
            pygame.draw.rect(surf, OUTLINE, (eye_rect.x, eye_rect.y, 6, 2))
            if side == -1:
                pygame.draw.rect(surf, OUTLINE, (eye_rect.right - 2, eye_rect.y, 2, 7))
            else:
                pygame.draw.rect(surf, OUTLINE, (eye_rect.x, eye_rect.y, 2, 7))

        cap = pygame.Rect(ix - 11, iy - 25 + bob, 22, 8)
        draw_cartoon_rect(surf, ORANGE, cap, radius=4, outline_w=2)
        pygame.draw.rect(surf, (215, 115, 35), (ix - 8, iy - 19 + bob, 18, 3))

        if self.held_item:
            if self.held_item[0] == "material":
                k = self.held_item[1]
                box = pygame.Rect(ix - 10, iy - 44 + bob, 20, 16)
                draw_cartoon_rect(surf, CANDY_TYPES[k]["mat_color"], box, radius=4, outline_w=2)
            else:
                k = self.held_item[1]
                draw_candy_icon(surf, k, ix, iy - 38 + bob, 9)


class Player:
    """Detailed Candy-Maker Boss Character with 4x4 Chibi Pixel Eyes (First Image) + Blink."""
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 32, 32)
        self.speed = 260
        self.held_item = None
        self.facing = (0, 1)
        self.walk_phase = 0.0
        self.moving = False
        self.blink_timer = random.uniform(2.0, 5.0)
        self.blink_duration = 0.0

    def move(self, keys, dt, bounds, obstacles):
        if self.blink_duration > 0:
            self.blink_duration -= dt
        else:
            self.blink_timer -= dt
            if self.blink_timer <= 0:
                self.blink_duration = 0.14
                self.blink_timer = random.uniform(2.2, 5.5)

        dx = 0
        dy = 0
        if keys[pygame.K_w]:
            dy -= 1
        if keys[pygame.K_s]:
            dy += 1
        if keys[pygame.K_a]:
            dx -= 1
        if keys[pygame.K_d]:
            dx += 1

        self.moving = (dx != 0 or dy != 0)
        if self.moving:
            inv = 1 / math.sqrt(dx * dx + dy * dy)
            fx, fy = dx * inv, dy * inv
            self.facing = (fx, fy)
            self.walk_phase += dt * 15
            dx, dy = fx, fy

        self.rect.x += int(round(dx * self.speed * dt))
        self.rect.clamp_ip(bounds)
        for obs in obstacles:
            if self.rect.colliderect(obs):
                if dx > 0:
                    self.rect.right = obs.left
                elif dx < 0:
                    self.rect.left = obs.right

        self.rect.y += int(round(dy * self.speed * dt))
        self.rect.clamp_ip(bounds)
        for obs in obstacles:
            if self.rect.colliderect(obs):
                if dy > 0:
                    self.rect.bottom = obs.top
                elif dy < 0:
                    self.rect.top = obs.bottom

    def draw(self, surf, font_sm):
        cx, cy = self.rect.center
        bob = int(math.sin(self.walk_phase) * 2.5) if self.moving else 0
        swing = int(math.sin(self.walk_phase) * 5) if self.moving else 0

        pygame.draw.ellipse(surf, (175, 160, 155), (cx - 17, cy + 15, 34, 11))

        for side, off in ((-1, swing), (1, -swing)):
            bx = cx + side * 8
            by = cy + 15 + off
            pygame.draw.circle(surf, (75, 45, 40), (bx, by), 6)
            pygame.draw.circle(surf, OUTLINE, (bx, by), 6, 2)
            pygame.draw.rect(surf, GOLD, (bx - 2, by - 2, 4, 3), border_radius=1)

        if self.held_item:
            for side in (-1, 1):
                sx, sy = cx + side * 13, cy + 2 + bob
                hx, hy = cx + side * 16, cy - 24 + bob
                pygame.draw.line(surf, (40, 110, 225), (sx, sy), (hx, hy), 7)
                pygame.draw.circle(surf, WHITE, (hx, hy), 5)
                pygame.draw.circle(surf, OUTLINE, (hx, hy), 5, 2)
        else:
            for side, off in ((-1, -swing), (1, swing)):
                sx, sy = cx + side * 13, cy + 1 + bob
                hx, hy = cx + side * 16, cy + 10 + off + bob
                pygame.draw.line(surf, (40, 110, 225), (sx, sy), (hx, hy), 7)
                pygame.draw.circle(surf, WHITE, (hx, hy), 5)
                pygame.draw.circle(surf, OUTLINE, (hx, hy), 5, 2)

        torso = pygame.Rect(cx - 14, cy - 4 + bob, 28, 21)
        pygame.draw.rect(surf, (45, 130, 255), torso, border_radius=8)
        pygame.draw.rect(surf, OUTLINE, torso, 2, border_radius=8)

        apron = pygame.Rect(cx - 10, cy + 1 + bob, 20, 16)
        pygame.draw.rect(surf, WHITE, apron, border_radius=5)
        pygame.draw.rect(surf, OUTLINE, apron, 2, border_radius=5)
        pygame.draw.line(surf, WHITE, (cx - 7, cy - 3 + bob), (cx - 7, cy + 2 + bob), 3)
        pygame.draw.line(surf, WHITE, (cx + 7, cy - 3 + bob), (cx + 7, cy + 2 + bob), 3)
        pocket = pygame.Rect(cx - 5, cy + 8 + bob, 10, 6)
        pygame.draw.rect(surf, (230, 235, 245), pocket, border_radius=2)
        pygame.draw.rect(surf, OUTLINE, pocket, 1, border_radius=2)
        pygame.draw.line(surf, (255, 80, 120), (cx + 2, cy + 9 + bob), (cx + 3, cy + 4 + bob), 2)

        pygame.draw.polygon(surf, (255, 85, 145), [(cx - 7, cy - 4 + bob), (cx, cy - 1 + bob), (cx - 7, cy + 2 + bob)])
        pygame.draw.polygon(surf, (255, 85, 145), [(cx + 7, cy - 4 + bob), (cx, cy - 1 + bob), (cx + 7, cy + 2 + bob)])
        pygame.draw.circle(surf, GOLD, (cx, cy - 1 + bob), 3)

        skin = (255, 214, 178)
        pygame.draw.circle(surf, skin, (cx - 13, cy - 13 + bob), 4)
        pygame.draw.circle(surf, OUTLINE, (cx - 13, cy - 13 + bob), 4, 2)
        pygame.draw.circle(surf, skin, (cx + 13, cy - 13 + bob), 4)
        pygame.draw.circle(surf, OUTLINE, (cx + 13, cy - 13 + bob), 4, 2)

        pygame.draw.circle(surf, skin, (cx, cy - 14 + bob), 13)
        pygame.draw.circle(surf, OUTLINE, (cx, cy - 14 + bob), 13, 2)

        pygame.draw.circle(surf, (110, 65, 42), (cx - 11, cy - 21 + bob), 4)
        pygame.draw.circle(surf, (110, 65, 42), (cx + 11, cy - 21 + bob), 4)

        O = OUTLINE
        R = (148, 56, 56)
        L = (154, 160, 198)
        W = WHITE
        P = (224, 118, 112)

        left_grid = [
            [O, O, O, R],
            [O, L, L, O],
            [R, W, W, O],
            [P, W, W, P],
        ]

        ex = int(self.facing[0] * 1.5)
        ey = int(self.facing[1] * 1.5)
        for side in (-1, 1):
            eye_x = cx + side * 6 + ex
            eye_y = cy - 14 + ey + bob
            if self.blink_duration > 0:
                pygame.draw.rect(surf, O, (eye_x - 4, eye_y + 1, 8, 2))
            else:
                grid = left_grid if side == -1 else [row[::-1] for row in left_grid]
                for row_i, row in enumerate(grid):
                    for col_i, col_val in enumerate(row):
                        pygame.draw.rect(surf, col_val, (eye_x - 4 + col_i * 2, eye_y - 4 + row_i * 2, 2, 2))

        pygame.draw.arc(surf, OUTLINE, (cx - 3 + ex, cy - 7 + ey + bob, 6, 4), math.pi, 2 * math.pi, 2)

        for hx, hy, hr in ((cx - 8, cy - 31 + bob, 8), (cx + 8, cy - 31 + bob, 8), (cx, cy - 34 + bob, 10)):
            pygame.draw.circle(surf, WHITE, (hx, hy), hr)
            pygame.draw.circle(surf, OUTLINE, (hx, hy), hr, 2)
        pygame.draw.ellipse(surf, WHITE, (cx - 12, cy - 36 + bob, 24, 13))
        pygame.draw.line(surf, (215, 220, 235), (cx - 4, cy - 37 + bob), (cx - 3, cy - 28 + bob), 2)
        pygame.draw.line(surf, (215, 220, 235), (cx + 4, cy - 37 + bob), (cx + 3, cy - 28 + bob), 2)

        band = pygame.Rect(cx - 13, cy - 26 + bob, 26, 7)
        pygame.draw.rect(surf, WHITE, band, border_radius=3)
        for sx in range(band.x + 2, band.right - 3, 6):
            pygame.draw.rect(surf, (255, 90, 140), (sx, band.y + 1, 3, 5))
        pygame.draw.rect(surf, OUTLINE, band, 2, border_radius=3)
        pygame.draw.circle(surf, GOLD, (cx, cy - 23 + bob), 4)
        pygame.draw.circle(surf, OUTLINE, (cx, cy - 23 + bob), 4, 1)

        if self.held_item:
            kind = self.held_item[0]
            ckey = self.held_item[1]
            if kind == "material":
                box = pygame.Rect(cx - 12, cy - 58 + bob, 24, 18)
                draw_cartoon_rect(surf, CANDY_TYPES[ckey]["mat_color"], box, radius=4, outline_w=2)
                txt_str = CANDY_TYPES[ckey]["material"]
            else:
                cnt = self.held_item[2]
                draw_candy_icon(surf, ckey, cx, cy - 50 + bob, 11)
                txt_str = f"{CANDY_TYPES[ckey]['name']} x{cnt}"
            txt = font_sm.render(txt_str, True, WHITE)
            shadow = font_sm.render(txt_str, True, OUTLINE)
            surf.blit(shadow, (cx - shadow.get_width() // 2 + 1, cy - 77 + bob))
            surf.blit(txt, (cx - txt.get_width() // 2, cy - 78 + bob))


# ==========================================
# MAIN GAME CLASS
# ==========================================
class CandyFactoryGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Candy Factory Tycoon")
        self.clock = pygame.time.Clock()

        self.font_xl = pygame.font.SysFont("arial", 38, bold=True)
        self.font_lg = pygame.font.SysFont("arial", 26, bold=True)
        self.font_md = pygame.font.SysFont("arial", 19, bold=True)
        self.font_sm = pygame.font.SysFont("arial", 14, bold=True)
        self.font_xs = pygame.font.SysFont("arial", 12, bold=True)

        # UI Button Rects
        self.end_day_btn = pygame.Rect(680, 14, 185, 42)
        self.confirm_yes_btn = pygame.Rect(SCREEN_W // 2 - 150, SCREEN_H // 2 + 18, 135, 42)
        self.confirm_no_btn = pygame.Rect(SCREEN_W // 2 + 15, SCREEN_H // 2 + 18, 135, 42)
        self.restart_btn = pygame.Rect(SCREEN_W // 2 - 135, SCREEN_H // 2 + 80, 270, 50)
        self.endless_btn = pygame.Rect(SCREEN_W // 2 - 280, SCREEN_H // 2 + 80, 260, 50)
        self.win_menu_btn = pygame.Rect(SCREEN_W // 2 + 20, SCREEN_H // 2 + 80, 260, 50)

        self.diff_buttons = [
            (d, pygame.Rect(SCREEN_W // 2 - 360 + i * 250, 390, 220, 120))
            for i, d in enumerate(DIFFICULTIES)
        ]

        self.dock_rect = pygame.Rect(75, 150, 180, 135)
        self.trash_rect = pygame.Rect(75, 310, 58, 58)

        self.phase = "menu"
        self.difficulty_name = "Easy"
        self.win_goal = 5000
        self.endless_mode = False
        self.reset_game(start_in_menu=True)

    def reset_game(self, start_in_menu=False):
        self.day = 1
        self.day_timer = DAY_DURATION
        self.cash = 120
        self.reputation = 5
        self.popularity = 5
        self.space_level = 1
        self.endless_mode = False
        self.phase = "menu" if start_in_menu else "playing"
        self.confirm_end_day = False

        self.player = Player(230, 300)
        self.machines = [Machine(0, "hard_candy")]
        self.shelves = [Shelf(0)]
        self.workers = []
        self.customers = []
        self.floating_texts = []

        self.last_wages_paid = 0
        self.workers_quit = 0
        self.shop_msg = ""

        self.dock_inventory = {k: 0 for k in CANDY_TYPES}
        self.dock_inventory["hard_candy"] = 4
        self.order_cart = {k: 0 for k in CANDY_TYPES}

        self.spawn_timer = 10.0

    def get_floor_rect(self):
        return SPACE_LEVELS[self.space_level]["rect"]

    def get_door_pos(self):
        fr = self.get_floor_rect()
        return (fr.x + 125, fr.bottom - 10)

    def get_crate_rects(self):
        crates = []
        idx = 0
        for key, qty in self.dock_inventory.items():
            if qty > 0:
                col = idx % 2
                row = idx // 2
                r = pygame.Rect(self.dock_rect.x + 12 + col * 80, self.dock_rect.y + 34 + row * 32, 74, 26)
                crates.append((key, qty, r))
                idx += 1
        return crates

    def add_float(self, x, y, text, color):
        self.floating_texts.append(FloatingText(x, y, text, color))

    def near_rect(self, rect, dist=70):
        px, py = self.player.rect.center
        cx = max(rect.left, min(px, rect.right))
        cy = max(rect.top, min(py, rect.bottom))
        return math.hypot(px - cx, py - cy) <= dist

    def handle_pickup_e(self):
        if self.player.held_item is not None:
            self.add_float(self.player.rect.centerx, self.player.rect.top, "Hands full!", RED)
            return

        for m in self.machines:
            if m.state == "done" and self.near_rect(m.rect):
                batch = m.get_batch_size()
                self.player.held_item = ("candy", m.candy_key, batch)
                m.state = "idle"
                m.progress = 0.0
                self.add_float(m.rect.centerx, m.rect.top, f"Picked up {m.data['name']}!", GOLD)
                return

        for key, qty, r in self.get_crate_rects():
            if self.near_rect(r, dist=78):
                self.dock_inventory[key] -= 1
                self.player.held_item = ("material", key)
                self.add_float(r.centerx, r.top, f"Picked up {CANDY_TYPES[key]['material']}", WHITE)
                return

    def handle_putdown_f(self):
        if self.player.held_item is None:
            return

        kind = self.player.held_item[0]

        if self.near_rect(self.trash_rect):
            self.player.held_item = None
            self.add_float(self.trash_rect.centerx, self.trash_rect.top, "Discarded", GRAY)
            return

        if kind == "material":
            mat_key = self.player.held_item[1]
            for m in self.machines:
                if self.near_rect(m.rect):
                    if m.candy_key != mat_key:
                        self.add_float(m.rect.centerx, m.rect.top, f"Needs {m.data['material']}!", RED)
                        return
                    if m.state != "idle":
                        self.add_float(m.rect.centerx, m.rect.top, "Machine busy!", RED)
                        return
                    m.start()
                    self.player.held_item = None
                    self.add_float(m.rect.centerx, m.rect.top, "Started!", GREEN)
                    return

        elif kind == "candy":
            ckey = self.player.held_item[1]
            cnt = self.player.held_item[2]
            for s in self.shelves:
                if self.near_rect(s.rect):
                    added = s.add_batch(ckey, cnt)
                    if added == 0:
                        self.add_float(s.rect.centerx, s.rect.top, "Shelf full!", RED)
                        return
                    remaining = cnt - added
                    if remaining > 0:
                        self.player.held_item = ("candy", ckey, remaining)
                    else:
                        self.player.held_item = None
                    self.add_float(s.rect.centerx, s.rect.top, f"+{added} Stocked!", GREEN)
                    return

    def get_interaction_prompt(self):
        if self.player.held_item is None:
            for m in self.machines:
                if m.state == "done" and self.near_rect(m.rect):
                    return f"[E] Pick up {m.data['name']} x{m.get_batch_size()}"
            for key, qty, r in self.get_crate_rects():
                if self.near_rect(r, dist=78):
                    return f"[E] Pick up {CANDY_TYPES[key]['material']} ({qty} left)"
        else:
            kind = self.player.held_item[0]
            if self.near_rect(self.trash_rect):
                return "[F] Discard held item"
            if kind == "material":
                mat_key = self.player.held_item[1]
                for m in self.machines:
                    if self.near_rect(m.rect):
                        if m.candy_key == mat_key and m.state == "idle":
                            return f"[F] Load {m.data['material']} into {m.data['name']} Machine"
                        elif m.candy_key != mat_key:
                            return f"Wrong machine! Needs {m.data['material']}"
                        else:
                            return "Machine is busy/ready"
            elif kind == "candy":
                for s in self.shelves:
                    if self.near_rect(s.rect):
                        return "[F] Place Candy on Shelf"
        return ""

    def get_order_total(self):
        return sum(self.order_cart[k] * CANDY_TYPES[k]["mat_cost"] for k in CANDY_TYPES)

    def end_day(self):
        self.confirm_end_day = False
        self.shop_msg = ""
        self.phase = "shop"
        self.customers.clear()
        self.order_cart = {k: 0 for k in CANDY_TYPES}

        self.last_wages_paid = 0
        self.workers_quit = 0
        if self.workers:
            paid_workers = []
            for w in self.workers:
                if self.cash >= WORKER_DAILY_WAGE:
                    self.cash -= WORKER_DAILY_WAGE
                    self.last_wages_paid += WORKER_DAILY_WAGE
                    paid_workers.append(w)
                else:
                    self.workers_quit += 1
            self.workers = paid_workers

    def start_next_day(self):
        total_order = self.get_order_total()
        if total_order > self.cash:
            self.shop_msg = "Not enough money for this material order!"
            return

        self.cash -= total_order
        for k, amt in self.order_cart.items():
            self.dock_inventory[k] += amt

        total_materials = sum(self.dock_inventory.values())
        total_stocked = sum(len(s.items) for s in self.shelves)
        if self.cash < 6 and total_materials == 0 and total_stocked == 0 and self.player.held_item is None:
            self.cash += 25
            self.add_float(self.player.rect.centerx, self.player.rect.top, "+$25 Relief Grant!", GOLD)

        self.day += 1
        self.day_timer = DAY_DURATION
        self.spawn_timer = 10.0
        self.phase = "playing"

    def check_win(self):
        if not self.endless_mode and self.cash >= self.win_goal:
            self.phase = "win"
            return True
        return False

    def update_playing(self, dt):
        self.day_timer -= dt
        if self.day_timer <= 0:
            self.end_day()
            return

        keys = pygame.key.get_pressed()
        obstacles = [m.rect for m in self.machines] + [s.rect for s in self.shelves] + [self.trash_rect]
        self.player.move(keys, dt, self.get_floor_rect(), obstacles)

        for m in self.machines:
            m.update(dt)

        for w in self.workers:
            w.update(dt, self)

        # No customers within the first 10 seconds; Popularity controls how many people come!
        if DAY_DURATION - self.day_timer >= 10.0:
            self.spawn_timer -= dt
            max_customers = max(1, min(28, 3 + self.popularity // 4))
            if self.spawn_timer <= 0 and len(self.customers) < max_customers:
                min_group = max(1, min(4, 1 + self.popularity // 25))
                max_group = max(1, min(6, 1 + self.popularity // 10))
                group_size = min(random.randint(min_group, max_group), max_customers - len(self.customers))

                for i in range(group_size):
                    offset = (random.randint(-30, 30), i * 10 + random.randint(0, 8))
                    self.customers.append(Customer(self.get_door_pos(), self.shelves, spawn_offset=offset))

                base_interval = max(1.8, 12.0 - (self.popularity * 0.12))
                self.spawn_timer = random.uniform(base_interval * 0.75, base_interval * 1.15)

        remaining_customers = []
        for c in self.customers:
            res, candy_key = c.update(dt, self.shelves)
            if res == "despawn":
                continue
            elif res is True:
                price = CANDY_TYPES[candy_key]["sell_price"]
                rep = CANDY_TYPES[candy_key]["rep_gain"]
                self.cash += price
                self.reputation += rep
                self.popularity += 1  # Word-of-mouth Popularity growth
                self.add_float(c.x, c.y - 32, f"+${price}  +{rep} Rep  +1 Pop!", GREEN)
                if self.check_win():
                    return
            elif res is False:
                self.reputation -= 2
                self.add_float(c.x, c.y - 32, "Sold out! -2 Rep", RED)
                if self.reputation < -10:
                    self.phase = "gameover"
                    return
            remaining_customers.append(c)
        self.customers = remaining_customers

        self.floating_texts = [ft for ft in self.floating_texts if ft.update(dt)]

    # ==========================================
    # RENDERING: DIFFICULTY MENU
    # ==========================================
    def draw_menu(self):
        draw_candy_wallpaper(self.screen)

        card = pygame.Rect(SCREEN_W // 2 - 430, 110, 860, 560)
        draw_frosted_panel(self.screen, card, PINK_LIGHT)

        title = self.font_xl.render("CANDY STORE MINIGAME", True, WHITE)
        sub = self.font_md.render("Pick a Cash Goal!", True, GOLD)
        self.screen.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 175))
        self.screen.blit(sub, (SCREEN_W // 2 - sub.get_width() // 2, 230))

        # Cute decorative candies
        for i, key in enumerate(CANDY_TYPES):
            draw_candy_icon(self.screen, key, SCREEN_W // 2 - 140 + i * 70, 305, 16)

        mouse_pos = pygame.mouse.get_pos()
        for d, rect in self.diff_buttons:
            hover = rect.collidepoint(mouse_pos)
            col = tuple(min(255, c + 25) for c in d["color"]) if hover else d["color"]
            draw_cartoon_rect(self.screen, col, rect, radius=16, outline_w=3, shadow=True, glossy=True)

            t1 = self.font_lg.render(d["name"].upper(), True, OUTLINE)
            t2 = self.font_md.render(d["desc"], True, WHITE if d["name"] != "Easy" else OUTLINE)
            self.screen.blit(t1, (rect.centerx - t1.get_width() // 2, rect.y + 26))
            self.screen.blit(t2, (rect.centerx - t2.get_width() // 2, rect.y + 68))

        tip1 = self.font_md.render("[WASD] Move   |   [E] Pick Up   |   [F] Put Down   |   [N] End Day Early", True, CREAM)
        tip2 = self.font_sm.render("Warning: Keep Reputation above -10 or your store will be blacklisted!", True, PINK_LIGHT)
        self.screen.blit(tip1, (SCREEN_W // 2 - tip1.get_width() // 2, 560))
        self.screen.blit(tip2, (SCREEN_W // 2 - tip2.get_width() // 2, 600))

    # ==========================================
    # RENDERING: PLAYING PHASE
    # ==========================================
    def draw_playing(self):
        self.screen.fill(BG_GRASS)
        for gx in range(30, SCREEN_W, 110):
            for gy in range(120, SCREEN_H - 50, 110):
                pygame.draw.circle(self.screen, BG_GRASS_DARK, (gx, gy), 6)

        fr = self.get_floor_rect()
        door_x, door_y = self.get_door_pos()

        path = pygame.Rect(door_x - 42, fr.bottom, 84, SCREEN_H - fr.bottom - 46)
        pygame.draw.rect(self.screen, SIDEWALK, path)
        pygame.draw.rect(self.screen, OUTLINE, path, 2)

        if self.space_level < 5:
            draw_lollipop_tree(self.screen, 26, 200, (255, 100, 155), WHITE)
            draw_lollipop_tree(self.screen, 26, 460, (100, 215, 190), WHITE)
        if self.space_level < 4:
            draw_lollipop_tree(self.screen, SCREEN_W - 50, 320, (185, 115, 255), WHITE)
            draw_lollipop_tree(self.screen, SCREEN_W - 50, 520, (255, 185, 80), WHITE)

        draw_cartoon_rect(self.screen, WALL_COLOR, fr.inflate(20, 20), radius=16, outline_w=4, shadow=True)
        pygame.draw.rect(self.screen, FLOOR_CREAM, fr, border_radius=8)

        tile = 42
        for tx in range(fr.left, fr.right, tile):
            for ty in range(fr.top, fr.bottom, tile):
                if ((tx // tile) + (ty // tile)) % 2 == 0:
                    w = min(tile, fr.right - tx)
                    h = min(tile, fr.bottom - ty)
                    pygame.draw.rect(self.screen, FLOOR_PINK, (tx, ty, w, h))

        rug = pygame.Rect(285, 390, min(fr.right - 305, 925), min(fr.bottom - 410, 295))
        if rug.w > 40 and rug.h > 40:
            pygame.draw.rect(self.screen, RUG_COLOR, rug, border_radius=14)
            pygame.draw.rect(self.screen, RUG_BORDER, rug, 3, border_radius=14)

        pygame.draw.rect(self.screen, OUTLINE, fr, 3, border_radius=8)

        sign_rect = pygame.Rect(fr.centerx - 125, fr.top - 26, 250, 28)
        draw_cartoon_rect(self.screen, (255, 105, 150), sign_rect, radius=10, outline_w=3)
        sign_txt = self.font_md.render(f"CANDY FACTORY (Lv.{self.space_level})", True, WHITE)
        self.screen.blit(sign_txt, (sign_rect.centerx - sign_txt.get_width() // 2, sign_rect.y + 3))

        for i in range(6):
            scol = (255, 95, 135) if i % 2 == 0 else WHITE
            pygame.draw.rect(self.screen, scol, (door_x - 42 + i * 14, door_y + 2, 14, 16))
        pygame.draw.rect(self.screen, OUTLINE, (door_x - 42, door_y + 2, 84, 16), 2, border_radius=3)
        door_lbl = self.font_xs.render("ENTRANCE", True, OUTLINE)
        self.screen.blit(door_lbl, (door_x - door_lbl.get_width() // 2, door_y + 20))

        draw_cartoon_rect(self.screen, DOCK_COLOR, self.dock_rect, radius=12, outline_w=3, shadow=True)
        for py in range(self.dock_rect.y + 38, self.dock_rect.bottom - 10, 26):
            pygame.draw.line(self.screen, (185, 145, 100), (self.dock_rect.x + 8, py), (self.dock_rect.right - 8, py), 3)
        dock_lbl = self.font_sm.render("SHIPPING DOCK", True, OUTLINE)
        self.screen.blit(dock_lbl, (self.dock_rect.centerx - dock_lbl.get_width() // 2, self.dock_rect.y + 8))

        for key, qty, r in self.get_crate_rects():
            draw_cartoon_rect(self.screen, CANDY_TYPES[key]["mat_color"], r, radius=6, outline_w=2)
            ctext = self.font_sm.render(f"{CANDY_TYPES[key]['material'][:6]} x{qty}", True, OUTLINE)
            self.screen.blit(ctext, (r.centerx - ctext.get_width() // 2, r.y + 4))

        draw_cartoon_rect(self.screen, DARK_GRAY, self.trash_rect, radius=10, outline_w=3, shadow=True)
        pygame.draw.rect(self.screen, GRAY, self.trash_rect.inflate(-10, -10), border_radius=6)
        for tx in (self.trash_rect.centerx - 8, self.trash_rect.centerx, self.trash_rect.centerx + 8):
            pygame.draw.line(self.screen, DARK_GRAY, (tx, self.trash_rect.y + 14), (tx, self.trash_rect.bottom - 12), 2)
        t_lbl = self.font_sm.render("TRASH", True, WHITE)
        self.screen.blit(t_lbl, (self.trash_rect.centerx - t_lbl.get_width() // 2, self.trash_rect.bottom + 2))

        for m in self.machines:
            m.draw(self.screen, self.font_sm)
        for s in self.shelves:
            s.draw(self.screen, self.font_sm)
        for w in self.workers:
            w.draw(self.screen, self.font_sm)
        for c in self.customers:
            c.draw(self.screen)
        self.player.draw(self.screen, self.font_sm)

        for ft in self.floating_texts:
            ft.draw(self.screen, self.font_md)

        # ---- TOP-RIGHT HUD (Day, Time, Cash/Goal, Rep, Pop, Staff) ----
        hud = pygame.Rect(SCREEN_W - 395, 10, 380, 102)
        draw_cartoon_rect(self.screen, (42, 36, 56), hud, radius=12, outline_w=3, shadow=True)

        mins = int(self.day_timer) // 60
        secs = int(self.day_timer) % 60
        goal_txt = "ENDLESS" if self.endless_mode else f"Goal: ${self.win_goal:,} ({self.difficulty_name})"

        self.screen.blit(self.font_md.render(f"Day: {self.day}", True, WHITE), (hud.x + 14, hud.y + 8))
        self.screen.blit(self.font_md.render(f"Time: {mins:02d}:{secs:02d}", True, BLUE), (hud.x + 100, hud.y + 8))
        self.screen.blit(self.font_sm.render(goal_txt, True, WALL_TRIM), (hud.x + 220, hud.y + 11))

        self.screen.blit(self.font_lg.render(f"Cash: ${self.cash:,}", True, GREEN), (hud.x + 14, hud.y + 36))

        rep_color = RED if self.reputation <= -6 else WHITE
        self.screen.blit(self.font_sm.render(f"Rep: {self.reputation}", True, rep_color), (hud.x + 14, hud.y + 72))
        self.screen.blit(self.font_sm.render(f"Pop: {self.popularity}", True, GOLD), (hud.x + 110, hud.y + 72))
        self.screen.blit(self.font_sm.render(f"Staff: {len(self.workers)}/{MAX_WORKERS}", True, BLUE), (hud.x + 215, hud.y + 72))

        # 10-second Prep Time Banner
        prep_left = math.ceil(10.0 - (DAY_DURATION - self.day_timer))
        if prep_left > 0:
            prep_box = pygame.Rect(20, 14, 330, 40)
            draw_cartoon_rect(self.screen, (42, 36, 56), prep_box, radius=10, outline_w=3)
            prep_txt = self.font_md.render(f"Prep Time: Customers in {prep_left}s", True, GOLD)
            self.screen.blit(prep_txt, (prep_box.centerx - prep_txt.get_width() // 2,
                                        prep_box.centery - prep_txt.get_height() // 2))

        # Critical Reputation Warning Banner
        if self.reputation <= -6:
            flash = (pygame.time.get_ticks() // 350) % 2 == 0
            warn_col = RED if flash else (195, 45, 65)
            warn_box = pygame.Rect(20, 60, 640, 36)
            draw_cartoon_rect(self.screen, warn_col, warn_box, radius=10, outline_w=3)
            if self.reputation <= -10:
                w_msg = f"WARNING: Reputation at {self.reputation}! Below -10 = BLACKLISTED!"
            else:
                w_msg = f"LOW REPUTATION WARNING ({self.reputation})! Don't drop below -10!"
            w_txt = self.font_md.render(w_msg, True, WHITE)
            self.screen.blit(w_txt, (warn_box.centerx - w_txt.get_width() // 2,
                                     warn_box.centery - w_txt.get_height() // 2))

        # Clickable "End Day Early" Button
        mouse_pos = pygame.mouse.get_pos()
        btn_hover = self.end_day_btn.collidepoint(mouse_pos) and not self.confirm_end_day
        btn_color = (255, 180, 95) if btn_hover else ORANGE
        draw_cartoon_rect(self.screen, btn_color, self.end_day_btn, radius=10, outline_w=3, glossy=True)
        ed_txt = self.font_md.render("End Day Early [N]", True, OUTLINE)
        self.screen.blit(ed_txt, (self.end_day_btn.centerx - ed_txt.get_width() // 2,
                                  self.end_day_btn.centery - ed_txt.get_height() // 2))

        prompt = self.get_interaction_prompt()
        if prompt and not self.confirm_end_day:
            p_surf = self.font_md.render(prompt, True, GOLD)
            p_bg = pygame.Rect(SCREEN_W // 2 - p_surf.get_width() // 2 - 14, SCREEN_H - 94, p_surf.get_width() + 28, 36)
            draw_cartoon_rect(self.screen, (35, 30, 48), p_bg, radius=10, outline_w=3)
            self.screen.blit(p_surf, (p_bg.x + 14, p_bg.y + 6))

        bar = pygame.Rect(0, SCREEN_H - 46, SCREEN_W, 46)
        pygame.draw.rect(self.screen, (32, 28, 42), bar)
        pygame.draw.line(self.screen, OUTLINE, (0, SCREEN_H - 46), (SCREEN_W, SCREEN_H - 46), 3)
        ctrl = "[WASD] Move   [E] Pick Up   [F] Put Down   [N] End Day Early"
        self.screen.blit(self.font_md.render(ctrl, True, WHITE), (20, SCREEN_H - 34))

        held_str = "Hands: Empty"
        if self.player.held_item:
            if self.player.held_item[0] == "material":
                held_str = f"Holding: {CANDY_TYPES[self.player.held_item[1]]['material']}"
            else:
                k = self.player.held_item[1]
                held_str = f"Holding: {CANDY_TYPES[k]['name']} x{self.player.held_item[2]}"
        h_surf = self.font_md.render(held_str, True, GOLD)
        self.screen.blit(h_surf, (SCREEN_W - h_surf.get_width() - 20, SCREEN_H - 34))

        if self.confirm_end_day:
            overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            self.screen.blit(overlay, (0, 0))

            modal = pygame.Rect(SCREEN_W // 2 - 220, SCREEN_H // 2 - 95, 440, 180)
            draw_cartoon_rect(self.screen, (48, 42, 64), modal, radius=16, outline_w=4)

            q1 = self.font_lg.render(f"End Day {self.day} Early?", True, WHITE)
            q2 = self.font_sm.render("Customers will leave, staff get paid, and the Shop opens.", True, WALL_TRIM)
            self.screen.blit(q1, (modal.centerx - q1.get_width() // 2, modal.y + 22))
            self.screen.blit(q2, (modal.centerx - q2.get_width() // 2, modal.y + 62))

            yes_color = (105, 225, 145) if self.confirm_yes_btn.collidepoint(mouse_pos) else GREEN
            no_color = (250, 110, 125) if self.confirm_no_btn.collidepoint(mouse_pos) else RED

            draw_cartoon_rect(self.screen, yes_color, self.confirm_yes_btn, radius=10, outline_w=3, glossy=True)
            ytxt = self.font_md.render("Yes [Y]", True, OUTLINE)
            self.screen.blit(ytxt, (self.confirm_yes_btn.centerx - ytxt.get_width() // 2,
                                    self.confirm_yes_btn.centery - ytxt.get_height() // 2))

            draw_cartoon_rect(self.screen, no_color, self.confirm_no_btn, radius=10, outline_w=3, glossy=True)
            ntxt = self.font_md.render("Cancel [Esc]", True, WHITE)
            self.screen.blit(ntxt, (self.confirm_no_btn.centerx - ntxt.get_width() // 2,
                                    self.confirm_no_btn.centery - ntxt.get_height() // 2))

    # ==========================================
    # END-OF-DAY CANDY-THEMED SHOP UI
    # ==========================================
    def build_shop_buttons(self):
        buttons = []

        # Column 1: Order Materials
        y = 178
        for key in CANDY_TYPES:
            buttons.append(("order_sub", key, pygame.Rect(270, y + 4, 34, 30)))
            buttons.append(("order_add", key, pygame.Rect(338, y + 4, 34, 30)))
            buttons.append(("order_add5", key, pygame.Rect(376, y + 4, 40, 30)))
            y += 74

        # Column 2: Space, Shelves (Buy & Sell), Ads, Staff
        buttons.append(("buy_space", None, pygame.Rect(685, 174, 140, 34)))
        buttons.append(("buy_shelf", None, pygame.Rect(625, 220, 100, 34)))
        buttons.append(("sell_shelf", None, pygame.Rect(730, 220, 95, 34)))

        ay = 296
        for i in range(len(ADS)):
            buttons.append(("buy_ad", i, pygame.Rect(690, ay, 135, 32)))
            ay += 42

        buttons.append(("hire_worker", None, pygame.Rect(455, 525, 175, 40)))
        buttons.append(("fire_worker", None, pygame.Rect(645, 525, 175, 40)))

        # Column 3: Buy New Machines + Upgrade/Sell Owned Machines
        my = 190
        for key in CANDY_TYPES:
            buttons.append(("buy_machine", key, pygame.Rect(1115, my, 125, 30)))
            my += 32

        uy = 382
        for idx in range(len(self.machines)):
            buttons.append(("upgrade_machine", idx, pygame.Rect(1070, uy, 88, 28)))
            buttons.append(("sell_machine", idx, pygame.Rect(1164, uy, 76, 28)))
            uy += 32

        buttons.append(("next_day", None, pygame.Rect(SCREEN_W // 2 - 175, SCREEN_H - 68, 350, 50)))
        return buttons

    def handle_shop_click(self, pos):
        available_cash = self.cash - self.get_order_total()

        for action, payload, rect in self.build_shop_buttons():
            if not rect.collidepoint(pos):
                continue

            if action == "order_sub":
                if self.order_cart[payload] > 0:
                    self.order_cart[payload] -= 1
                    self.shop_msg = ""

            elif action == "order_add":
                cost = CANDY_TYPES[payload]["mat_cost"]
                if available_cash >= cost:
                    self.order_cart[payload] += 1
                    self.shop_msg = ""
                else:
                    self.shop_msg = f"Not enough money for {CANDY_TYPES[payload]['material']} (${cost})!"

            elif action == "order_add5":
                cost = CANDY_TYPES[payload]["mat_cost"] * 5
                if available_cash >= cost:
                    self.order_cart[payload] += 5
                    self.shop_msg = ""
                else:
                    self.shop_msg = f"Not enough money for 5x {CANDY_TYPES[payload]['material']} (${cost})!"

            elif action == "buy_space":
                if self.space_level < 5:
                    cost = SPACE_LEVELS[self.space_level]["cost"]
                    if available_cash >= cost:
                        self.cash -= cost
                        self.space_level += 1
                        self.shop_msg = ""
                    else:
                        self.shop_msg = f"Not enough money to expand (${cost})!"

            elif action == "buy_shelf":
                max_s = SPACE_LEVELS[self.space_level]["max_shelves"]
                if len(self.shelves) < max_s:
                    if available_cash >= 80:
                        self.cash -= 80
                        used = {s.slot_idx for s in self.shelves}
                        free_slot = next(i for i in range(max_s) if i not in used)
                        self.shelves.append(Shelf(free_slot))
                        self.shop_msg = ""
                    else:
                        self.shop_msg = "Not enough money for a Shelf ($80)!"

            elif action == "sell_shelf":
                if len(self.shelves) > 1:
                    # Prefer selling an empty/least-stocked shelf
                    target = min(self.shelves, key=lambda s: len(s.items))
                    self.shelves.remove(target)
                    self.cash += 50
                    self.shop_msg = "Sold a Shelf for +$50!"
                    self.check_win()
                else:
                    self.shop_msg = "You must keep at least 1 Shelf!"

            elif action == "buy_ad":
                ad = ADS[payload]
                if available_cash >= ad["cost"]:
                    self.cash -= ad["cost"]
                    self.popularity += ad["pop"]
                    self.shop_msg = ""
                else:
                    self.shop_msg = f"Not enough money for {ad['name']} (${ad['cost']})!"

            elif action == "hire_worker":
                if self.day >= WORKER_UNLOCK_DAY and len(self.workers) < MAX_WORKERS:
                    if available_cash >= WORKER_HIRE_COST:
                        self.cash -= WORKER_HIRE_COST
                        self.workers.append(Worker(230 + len(self.workers) * 28, 330))
                        self.shop_msg = ""
                    else:
                        self.shop_msg = f"Not enough money to hire staff (${WORKER_HIRE_COST})!"

            elif action == "fire_worker":
                if len(self.workers) > 0:
                    self.workers.pop()
                    self.shop_msg = ""

            elif action == "buy_machine":
                max_m = SPACE_LEVELS[self.space_level]["max_machines"]
                cost = CANDY_TYPES[payload]["machine_cost"]
                if len(self.machines) < max_m:
                    if available_cash >= cost:
                        self.cash -= cost
                        used = {m.slot_idx for m in self.machines}
                        free_slot = next(i for i in range(max_m) if i not in used)
                        self.machines.append(Machine(free_slot, payload))
                        self.shop_msg = ""
                    else:
                        self.shop_msg = f"Not enough money for {CANDY_TYPES[payload]['name']} Machine (${cost})!"

            elif action == "upgrade_machine":
                m = self.machines[payload]
                if m.level < 3:
                    cost = m.get_upgrade_cost()
                    if available_cash >= cost:
                        self.cash -= cost
                        m.total_spent += cost
                        m.level += 1
                        self.shop_msg = ""
                    else:
                        self.shop_msg = f"Not enough money to upgrade (${cost})!"

            elif action == "sell_machine":
                m = self.machines[payload]
                refund = m.get_sell_value()
                self.machines.pop(payload)
                self.cash += refund
                self.shop_msg = f"Sold {m.data['name']} Machine for +${refund}!"
                self.check_win()

            elif action == "next_day":
                self.start_next_day()

            return  # Stop after handling the clicked button

    def draw_shop(self):
        draw_candy_wallpaper(self.screen)

        # Wrapped-Candy Banner Header
        banner = pygame.Rect(24, 42, 620, 46)
        pygame.draw.polygon(self.screen, PINK, [(10, 46), (28, 65), (10, 84)])
        pygame.draw.polygon(self.screen, OUTLINE, [(10, 46), (28, 65), (10, 84)], 2)
        pygame.draw.polygon(self.screen, PINK, [(658, 46), (640, 65), (658, 84)])
        pygame.draw.polygon(self.screen, OUTLINE, [(658, 46), (640, 65), (658, 84)], 2)
        draw_cartoon_rect(self.screen, (255, 95, 145), banner, radius=14, outline_w=3, glossy=True)
        title = self.font_lg.render(f"END OF DAY {self.day} - SWEET SUPPLY SHOP", True, WHITE)
        self.screen.blit(title, (banner.centerx - title.get_width() // 2, banner.y + 8))

        # Candy Stats Pill
        stats_box = pygame.Rect(675, 42, 580, 46)
        draw_cartoon_rect(self.screen, (72, 46, 62), stats_box, radius=14, outline_w=3)
        rep_col = RED if self.reputation <= -6 else WHITE
        self.screen.blit(self.font_md.render(f"Cash: ${self.cash:,}", True, GREEN), (stats_box.x + 18, stats_box.y + 12))
        self.screen.blit(self.font_md.render(f"Rep: {self.reputation}", True, rep_col), (stats_box.x + 195, stats_box.y + 12))
        self.screen.blit(self.font_md.render(f"Pop: {self.popularity}", True, GOLD), (stats_box.x + 305, stats_box.y + 12))
        self.screen.blit(self.font_md.render(f"Staff: {len(self.workers)}/{MAX_WORKERS}", True, BLUE), (stats_box.x + 425, stats_box.y + 12))

        if self.last_wages_paid > 0 or self.workers_quit > 0:
            pay_msg = f"Staff Wages Paid Today: -${self.last_wages_paid}"
            if self.workers_quit > 0:
                pay_msg += f"  ({self.workers_quit} worker(s) quit - couldn't afford ${WORKER_DAILY_WAGE}/day!)"
            pcol = RED if self.workers_quit > 0 else OUTLINE
            self.screen.blit(self.font_sm.render(pay_msg, True, pcol), (32, 95))
        elif self.reputation <= -6:
            warn_shop = f"Warning: Reputation is at {self.reputation}! Below -10 your store will be blacklisted!"
            self.screen.blit(self.font_sm.render(warn_shop, True, RED), (32, 95))

        # 3 Frosted Wafer-Cookie Candy Panels
        p1 = pygame.Rect(25, 115, 400, 595)
        p2 = pygame.Rect(440, 115, 400, 595)
        p3 = pygame.Rect(855, 115, 400, 595)
        draw_frosted_panel(self.screen, p1, PINK_LIGHT)
        draw_frosted_panel(self.screen, p2, (195, 240, 225))
        draw_frosted_panel(self.screen, p3, (255, 232, 180))

        self.screen.blit(self.font_md.render("1. SUGAR & INGREDIENTS", True, OUTLINE), (42, 125))
        self.screen.blit(self.font_md.render("2. SHOP, ADS & STAFF", True, OUTLINE), (457, 125))
        self.screen.blit(self.font_md.render("3. CANDY MACHINES", True, OUTLINE), (872, 125))

        # Column 1: Ingredients
        y = 178
        total_order = 0
        for key, data in CANDY_TYPES.items():
            cost = data["mat_cost"]
            in_dock = self.dock_inventory[key]
            ordered = self.order_cart[key]
            total_order += ordered * cost

            draw_candy_icon(self.screen, key, 52, y + 18, 11)
            self.screen.blit(self.font_md.render(f"{data['material']} (${cost})", True, WHITE), (74, y))
            self.screen.blit(self.font_sm.render(f"In Dock: {in_dock}", True, CREAM), (74, y + 24))
            qty_txt = self.font_md.render(str(ordered), True, GOLD)
            self.screen.blit(qty_txt, (321 - qty_txt.get_width() // 2, y + 6))
            y += 74

        available_cash = self.cash - total_order
        order_color = GREEN if total_order <= self.cash else RED
        self.screen.blit(self.font_md.render(f"Order Total: ${total_order}", True, order_color), (42, 590))
        self.screen.blit(self.font_sm.render(f"Spendable Cash Left: ${available_cash:,}", True, CREAM), (42, 622))

        # Column 2: Space, Shelves, Ads, Staff
        max_m = SPACE_LEVELS[self.space_level]["max_machines"]
        max_s = SPACE_LEVELS[self.space_level]["max_shelves"]

        self.screen.blit(self.font_md.render(f"Space (Lv.{self.space_level}/5)", True, WHITE), (455, 179))
        self.screen.blit(self.font_md.render(f"Shelves ({len(self.shelves)}/{max_s})", True, WHITE), (455, 225))

        self.screen.blit(self.font_sm.render("SWEET ADS (+Popularity -> More Customers):", True, GOLD), (455, 270))
        ay = 296
        for ad in ADS:
            self.screen.blit(self.font_md.render(f"{ad['name']} (+{ad['pop']} Pop)", True, WHITE), (455, ay + 4))
            ay += 42

        pygame.draw.line(self.screen, OUTLINE, (450, 434), (830, 434), 2)
        self.screen.blit(self.font_md.render("CANDY HELPERS (Staff)", True, GOLD), (455, 444))
        if self.day < WORKER_UNLOCK_DAY:
            lock_msg = f"Unlocks after Day {WORKER_UNLOCK_DAY}! (Day {self.day}/{WORKER_UNLOCK_DAY})"
            self.screen.blit(self.font_sm.render(lock_msg, True, PINK_LIGHT), (455, 474))
            self.screen.blit(self.font_sm.render("Workers auto-load machines & shelves.", True, CREAM), (455, 494))
        else:
            self.screen.blit(self.font_sm.render(f"Hired: {len(self.workers)}/{MAX_WORKERS}  |  Wage: ${WORKER_DAILY_WAGE}/day", True, WHITE), (455, 472))
            self.screen.blit(self.font_sm.render(f"Tomorrow's Payroll: ${len(self.workers) * WORKER_DAILY_WAGE}/day", True, ORANGE), (455, 494))

        # Column 3: Buy & Upgrade / Sell Machines
        self.screen.blit(self.font_sm.render(f"BUY NEW ({len(self.machines)}/{max_m} Slots):", True, GOLD), (870, 166))
        my = 190
        for key, data in CANDY_TYPES.items():
            draw_candy_icon(self.screen, key, 882, my + 14, 9)
            self.screen.blit(self.font_md.render(data["name"], True, data["accent"]), (902, my + 3))
            my += 32

        pygame.draw.line(self.screen, OUTLINE, (865, 354), (1245, 354), 2)
        self.screen.blit(self.font_sm.render("OWNED MACHINES (Upgrade / Sell):", True, GOLD), (870, 360))
        uy = 382
        for idx, m in enumerate(self.machines):
            stars = "★" * m.level
            self.screen.blit(self.font_sm.render(f"#{idx + 1} {m.data['name']} {stars}", True, WHITE), (870, uy + 5))
            uy += 32

        for action, payload, rect in self.build_shop_buttons():
            btn_color = BLUE
            label = ""

            if action == "order_sub":
                btn_color = PINK if self.order_cart[payload] > 0 else DARK_GRAY
                label = "-"
            elif action == "order_add":
                c = CANDY_TYPES[payload]["mat_cost"]
                btn_color = BLUE if available_cash >= c else DARK_GRAY
                label = "+1"
            elif action == "order_add5":
                c = CANDY_TYPES[payload]["mat_cost"] * 5
                btn_color = BLUE if available_cash >= c else DARK_GRAY
                label = "+5"
            elif action == "buy_space":
                if self.space_level >= 5:
                    btn_color, label = GRAY, "MAX LV.5"
                else:
                    c = SPACE_LEVELS[self.space_level]["cost"]
                    btn_color = GREEN if available_cash >= c else DARK_GRAY
                    label = f"Expand (${c})"
            elif action == "buy_shelf":
                if len(self.shelves) >= max_s:
                    btn_color, label = GRAY, "NEED SPACE"
                else:
                    btn_color = GREEN if available_cash >= 80 else DARK_GRAY
                    label = "Buy ($80)"
            elif action == "sell_shelf":
                if len(self.shelves) <= 1:
                    btn_color, label = DARK_GRAY, "Min 1"
                else:
                    btn_color, label = ORANGE, "Sell (+$50)"
            elif action == "buy_ad":
                c = ADS[payload]["cost"]
                btn_color = GREEN if available_cash >= c else DARK_GRAY
                label = f"Buy (${c})"
            elif action == "hire_worker":
                if self.day < WORKER_UNLOCK_DAY:
                    btn_color, label = DARK_GRAY, "LOCKED"
                elif len(self.workers) >= MAX_WORKERS:
                    btn_color, label = GRAY, "MAX STAFF"
                else:
                    btn_color = GREEN if available_cash >= WORKER_HIRE_COST else DARK_GRAY
                    label = f"Hire (${WORKER_HIRE_COST})"
            elif action == "fire_worker":
                btn_color = RED if len(self.workers) > 0 else DARK_GRAY
                label = "Fire Worker"
            elif action == "buy_machine":
                c = CANDY_TYPES[payload]["machine_cost"]
                if len(self.machines) >= max_m:
                    btn_color, label = GRAY, "NEED SPACE"
                else:
                    btn_color = GREEN if available_cash >= c else DARK_GRAY
                    label = f"Buy (${c})"
            elif action == "upgrade_machine":
                m = self.machines[payload]
                if m.level >= 3:
                    btn_color, label = GOLD, "MAX LV.3"
                else:
                    c = m.get_upgrade_cost()
                    btn_color = ORANGE if available_cash >= c else DARK_GRAY
                    label = f"Lv.{m.level + 1} (${c})"
            elif action == "sell_machine":
                m = self.machines[payload]
                btn_color = RED
                label = f"Sell +${m.get_sell_value()}"
            elif action == "next_day":
                can_start = total_order <= self.cash
                btn_color = (255, 95, 145) if can_start else RED
                label = f"SHIP ORDER & START DAY {self.day + 1}" if can_start else "REDUCE ORDER COST"

            draw_cartoon_rect(self.screen, btn_color, rect, radius=9, outline_w=2, glossy=True)
            tcol = OUTLINE if btn_color in (GOLD, ORANGE) else WHITE
            font_use = self.font_xs if action in ("upgrade_machine", "sell_machine", "buy_shelf", "sell_shelf") else self.font_sm
            txt = font_use.render(label, True, tcol)
            self.screen.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))

        if self.shop_msg:
            msg_col = GREEN if self.shop_msg.startswith("Sold") else RED
            msg_surf = self.font_md.render(self.shop_msg, True, msg_col)
            msg_bg = pygame.Rect(SCREEN_W // 2 - msg_surf.get_width() // 2 - 16, SCREEN_H - 102, msg_surf.get_width() + 32, 30)
            draw_cartoon_rect(self.screen, WHITE, msg_bg, radius=10, outline_w=2)
            self.screen.blit(msg_surf, (msg_bg.x + 16, msg_bg.y + 4))

    # ==========================================
    # WIN & GAME OVER SCREENS
    # ==========================================
    def draw_win(self):
        draw_candy_wallpaper(self.screen)
        card = pygame.Rect(SCREEN_W // 2 - 330, SCREEN_H // 2 - 185, 660, 360)
        draw_frosted_panel(self.screen, card, GOLD)

        t1 = self.font_xl.render("YOU WIN!", True, GOLD)
        t2 = self.font_lg.render(f"Goal Reached on {self.difficulty_name} Mode!", True, WHITE)
        t3 = self.font_md.render(f"Cash: ${self.cash:,} / ${self.win_goal:,}   |   Day {self.day}", True, GREEN)
        t4 = self.font_md.render(f"Reputation: {self.reputation}   |   Popularity: {self.popularity}", True, PINK_LIGHT)

        self.screen.blit(t1, (card.centerx - t1.get_width() // 2, card.y + 62))
        self.screen.blit(t2, (card.centerx - t2.get_width() // 2, card.y + 120))
        self.screen.blit(t3, (card.centerx - t3.get_width() // 2, card.y + 165))
        self.screen.blit(t4, (card.centerx - t4.get_width() // 2, card.y + 202))

        mouse_pos = pygame.mouse.get_pos()
        c1 = (105, 225, 145) if self.endless_btn.collidepoint(mouse_pos) else GREEN
        c2 = (255, 180, 95) if self.win_menu_btn.collidepoint(mouse_pos) else ORANGE

        draw_cartoon_rect(self.screen, c1, self.endless_btn, radius=12, outline_w=3, glossy=True)
        e_txt = self.font_md.render("Keep Playing (Endless)", True, OUTLINE)
        self.screen.blit(e_txt, (self.endless_btn.centerx - e_txt.get_width() // 2,
                                 self.endless_btn.centery - e_txt.get_height() // 2))

        draw_cartoon_rect(self.screen, c2, self.win_menu_btn, radius=12, outline_w=3, glossy=True)
        m_txt = self.font_md.render("New Game / Menu", True, OUTLINE)
        self.screen.blit(m_txt, (self.win_menu_btn.centerx - m_txt.get_width() // 2,
                                 self.win_menu_btn.centery - m_txt.get_height() // 2))

    def draw_gameover(self):
        self.screen.fill((58, 28, 38))
        card = pygame.Rect(SCREEN_W // 2 - 300, SCREEN_H // 2 - 170, 600, 340)
        draw_cartoon_rect(self.screen, (85, 42, 56), card, radius=20, outline_w=4, shadow=True)

        t1 = self.font_xl.render("GAME OVER", True, RED)
        t2 = self.font_lg.render("Your store has been blacklisted!", True, WHITE)
        t3 = self.font_md.render(f"Reputation dropped below -10 ({self.reputation}).", True, PINK_LIGHT)
        t4 = self.font_md.render(f"Survived {self.day} Day(s)   |   Final Cash: ${self.cash:,}", True, GOLD)

        self.screen.blit(t1, (card.centerx - t1.get_width() // 2, card.y + 34))
        self.screen.blit(t2, (card.centerx - t2.get_width() // 2, card.y + 92))
        self.screen.blit(t3, (card.centerx - t3.get_width() // 2, card.y + 138))
        self.screen.blit(t4, (card.centerx - t4.get_width() // 2, card.y + 185))

        hover = self.restart_btn.collidepoint(pygame.mouse.get_pos())
        btn_col = (105, 225, 145) if hover else GREEN
        draw_cartoon_rect(self.screen, btn_col, self.restart_btn, radius=12, outline_w=3, glossy=True)
        rtxt = self.font_md.render("Play Again [R]", True, OUTLINE)
        self.screen.blit(rtxt, (self.restart_btn.centerx - rtxt.get_width() // 2,
                                self.restart_btn.centery - rtxt.get_height() // 2))

    # ==========================================
    # MAIN LOOP
    # ==========================================
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if self.phase == "menu":
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        for d, rect in self.diff_buttons:
                            if rect.collidepoint(event.pos):
                                self.difficulty_name = d["name"]
                                self.win_goal = d["goal"]
                                self.reset_game(start_in_menu=False)
                                break

                elif self.phase == "playing":
                    if self.confirm_end_day:
                        if event.type == pygame.KEYDOWN:
                            if event.key in (pygame.K_y, pygame.K_RETURN):
                                self.end_day()
                            elif event.key in (pygame.K_ESCAPE, pygame.K_n):
                                self.confirm_end_day = False
                        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                            if self.confirm_yes_btn.collidepoint(event.pos):
                                self.end_day()
                            elif self.confirm_no_btn.collidepoint(event.pos):
                                self.confirm_end_day = False
                    else:
                        if event.type == pygame.KEYDOWN:
                            if event.key == pygame.K_e:
                                self.handle_pickup_e()
                            elif event.key == pygame.K_f:
                                self.handle_putdown_f()
                            elif event.key == pygame.K_n:
                                self.confirm_end_day = True
                        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                            if self.end_day_btn.collidepoint(event.pos):
                                self.confirm_end_day = True

                elif self.phase == "shop":
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self.handle_shop_click(event.pos)

                elif self.phase == "win":
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if self.endless_btn.collidepoint(event.pos):
                            self.endless_mode = True
                            self.phase = "playing"
                        elif self.win_menu_btn.collidepoint(event.pos):
                            self.reset_game(start_in_menu=True)

                elif self.phase == "gameover":
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                        self.reset_game(start_in_menu=True)
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if self.restart_btn.collidepoint(event.pos):
                            self.reset_game(start_in_menu=True)

            if self.phase == "menu":
                self.draw_menu()
            elif self.phase == "playing":
                if not self.confirm_end_day:
                    self.update_playing(dt)
                self.draw_playing()
            elif self.phase == "shop":
                self.draw_shop()
            elif self.phase == "win":
                self.draw_win()
            else:
                self.draw_gameover()

            pygame.display.flip()

        pygame.quit()


if __name__ == "__main__":
    CandyFactoryGame().run()