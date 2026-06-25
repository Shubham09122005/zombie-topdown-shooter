import pygame
import sys
import random
import math

# ─── SETTINGS ───────────────────────────────────────
SCREEN_WIDTH  = 1500
SCREEN_HEIGHT = 1000
FPS           = 60
PLAYER_SPEED  = 4
BULLET_SPEED  = 10
MAX_HEALTH    = 100
MAX_LIVES     = 3          # max extra lives player can hold
LIFE_MILESTONES = [10, 25, 45, 70, 100, 140, 190, 250]  # kills to earn a life


# ─── WEAPONS ─────────────────────────────────

WEAPONS = {

    "PISTOL": {
        "damage": 1,
        "fire_delay": 14,
        "bullet_speed": 11,
        "spread": 2,
        "color": (255, 220, 120),
        "pellets": 1,
    },

    "SHOTGUN": {
        "damage": 1,
        "fire_delay": 40,
        "bullet_speed": 10,
        "spread": 18,
        "color": (255, 170, 70),
        "pellets": 6,
    },

    "SMG": {
        "damage": 1,
        "fire_delay": 5,
        "bullet_speed": 12,
        "spread": 7,
        "color": (255, 240, 140),
        "pellets": 1,
    },

    "SNIPER": {
        "damage": 3,
        "fire_delay": 65,
        "bullet_speed": 18,
        "spread": 0,
        "color": (255, 80, 80),
        "pellets": 1,
    },

    "FLAMETHROWER": {
        "damage": 1,
        "fire_delay": 2,
        "bullet_speed": 7,
        "spread": 25,
        "color": (255, 120, 40),
        "pellets": 2,
    },
}

# ─── POWER-UP DEFINITIONS ────────────────────────────
POWERUP_DEFS = {
    "GRENADE": {
        "label": "GRENADE",
        "color": (80, 160, 60),
        "radius": 140,       # explosion radius
        "damage": 5,
        "desc": "Blast radius explosion",
    },
    "NUKE": {
        "label": "NUKE",
        "color": (255, 200, 0),
        "radius": 9999,      # whole screen
        "damage": 99,
        "desc": "Wipes all zombies",
    },
    "ROCKET": {
        "label": "ROCKET",
        "color": (220, 80, 30),
        "radius": 100,
        "damage": 8,
        "desc": "Guided missile to cursor",
    },
    "LASER": {
        "label": "LASER",
        "color": (60, 200, 255),
        "radius": 0,
        "damage": 6,
        "desc": "Piercing laser beam",
    },
    "AIRSTRIKE": {
        "label": "AIRSTRIKE",
        "color": (200, 180, 80),
        "radius": 80,
        "damage": 10,
        "desc": "3 bombs on zombie cluster",
    },
}

BOSS_WAVE_SIZE = 8   # zombies per wave before boss spawns
# ─── MODERN COLOR PALETTE ─────────────────────

BLACK       = (10, 10, 12)

DARK_BG     = (18, 18, 22)

CARD_BG     = (28, 28, 34)

RED         = (220, 40, 40)

DARK_RED    = (120, 10, 10)

YELLOW      = (255, 200, 40)

GOLD        = (255, 170, 0)

WHITE       = (240, 240, 240)

GRAY        = (140, 140, 140)

LIGHT_GRAY  = (200, 200, 200)

BORDER      = (60, 60, 70)

SHADOW      = (0, 0, 0)

BLOOD_RED   = (120, 0, 0)

# ─── LOAD & SCALE IMAGE ─────────────────────────────
def load(path, w, h):
    img = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(img, (w, h))

# ─── BACKGROUND GENERATORS ──────────────────────────

def _add_vignette(bg, color=(0,0,0), strength=120, layers=80):
    vignette = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    for i in range(layers):
        alpha = int(strength * (1 - i / layers))
        thickness = layers - i
        pygame.draw.rect(vignette, (*color, alpha),
                         (i, i, SCREEN_WIDTH - 2*i, SCREEN_HEIGHT - 2*i), thickness)
    bg.blit(vignette, (0, 0))

def make_background_warehouse(seed=7):
    """Original dark warehouse/factory floor."""
    rng = random.Random(seed)
    bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    bg.fill((10, 10, 14))
    for _ in range(6000):
        x = rng.randint(0, SCREEN_WIDTH - 1)
        y = rng.randint(0, SCREEN_HEIGHT - 1)
        shade = rng.randint(14, 26)
        bg.set_at((x, y), (shade, shade, shade + 4))
    for x in range(0, SCREEN_WIDTH + 1, 120):
        pygame.draw.line(bg, (22, 22, 30), (x, 0), (x, SCREEN_HEIGHT), 2)
    for y in range(0, SCREEN_HEIGHT + 1, 120):
        pygame.draw.line(bg, (22, 22, 30), (0, y), (SCREEN_WIDTH, y), 2)
    for x in range(0, SCREEN_WIDTH + 1, 60):
        pygame.draw.line(bg, (18, 20, 28), (x, 0), (x, SCREEN_HEIGHT), 1)
    for y in range(0, SCREEN_HEIGHT + 1, 60):
        pygame.draw.line(bg, (18, 20, 28), (0, y), (SCREEN_WIDTH, y), 1)
    accent = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    for x in range(0, SCREEN_WIDTH + 1, 120):
        pygame.draw.line(accent, (0, 200, 180, 18), (x, 0), (x, SCREEN_HEIGHT), 1)
    for y in range(0, SCREEN_HEIGHT + 1, 120):
        pygame.draw.line(accent, (0, 200, 180, 18), (0, y), (SCREEN_WIDTH, y), 1)
    bg.blit(accent, (0, 0))
    for _ in range(12):
        x1 = rng.randint(60, SCREEN_WIDTH - 60); y1 = rng.randint(60, SCREEN_HEIGHT - 60)
        x2 = x1 + rng.randint(-70, 70); y2 = y1 + rng.randint(-70, 70)
        pygame.draw.line(bg, (28, 28, 36), (x1, y1), (x2, y2), 1)
    for x in range(0, SCREEN_WIDTH + 1, 120):
        for y in range(0, SCREEN_HEIGHT + 1, 120):
            pygame.draw.circle(bg, (30, 32, 42), (x, y), 3)
    center_glow = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    pygame.draw.ellipse(center_glow, (60, 0, 0, 22),
                        (SCREEN_WIDTH//2 - 280, SCREEN_HEIGHT//2 - 200, 560, 400))
    bg.blit(center_glow, (0, 0))
    _add_vignette(bg)
    return bg

def make_background_mars(seed=42):
    """Red dusty Mars surface with craters."""
    rng = random.Random(seed)
    bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    bg.fill((90, 38, 18))
    # dusty noise
    for _ in range(9000):
        x = rng.randint(0, SCREEN_WIDTH - 1)
        y = rng.randint(0, SCREEN_HEIGHT - 1)
        r = rng.randint(70, 110); g = rng.randint(28, 50); b = rng.randint(10, 28)
        bg.set_at((x, y), (r, g, b))
    # rock streaks
    for _ in range(18):
        x1 = rng.randint(0, SCREEN_WIDTH); y1 = rng.randint(0, SCREEN_HEIGHT)
        x2 = x1 + rng.randint(-180, 180); y2 = y1 + rng.randint(-40, 40)
        pygame.draw.line(bg, (60, 25, 12), (x1, y1), (x2, y2), rng.randint(1, 3))
    # craters
    for _ in range(10):
        cx2 = rng.randint(60, SCREEN_WIDTH - 60); cy2 = rng.randint(60, SCREEN_HEIGHT - 60)
        cr = rng.randint(20, 55)
        pygame.draw.circle(bg, (55, 22, 10), (cx2, cy2), cr)
        pygame.draw.circle(bg, (110, 48, 22), (cx2, cy2), cr, 3)
        pygame.draw.circle(bg, (130, 58, 28), (cx2 - cr//5, cy2 - cr//5), cr//4)
    # dust haze overlay
    haze = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    pygame.draw.ellipse(haze, (160, 60, 20, 35),
                        (50, 100, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 200))
    bg.blit(haze, (0, 0))
    # red sky strip at top
    for y in range(80):
        alpha = int(100 * (1 - y / 80))
        sky = pygame.Surface((SCREEN_WIDTH, 1), pygame.SRCALPHA)
        sky.fill((200, 100, 40, alpha))
        bg.blit(sky, (0, y))
    _add_vignette(bg, color=(80, 20, 5), strength=100)
    return bg

def make_background_military(seed=13):
    """Military base — concrete pads, sandbag trenches, camo tones."""
    rng = random.Random(seed)
    bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    bg.fill((52, 58, 40))
    # concrete patches
    for _ in range(7000):
        x = rng.randint(0, SCREEN_WIDTH - 1); y = rng.randint(0, SCREEN_HEIGHT - 1)
        shade = rng.randint(45, 75)
        g_off = rng.randint(-5, 5)
        bg.set_at((x, y), (shade, shade + g_off, shade - 8))
    # runway / road lines
    for i in range(0, SCREEN_WIDTH, 90):
        pygame.draw.line(bg, (38, 44, 30), (i, 0), (i, SCREEN_HEIGHT), 2)
    for j in range(0, SCREEN_HEIGHT, 90):
        pygame.draw.line(bg, (38, 44, 30), (0, j), (SCREEN_WIDTH, j), 2)
    # yellow hazard markings
    for i in range(3):
        sx = 120 + i * 260; sy = SCREEN_HEIGHT // 2 - 20
        pygame.draw.rect(bg, (160, 140, 20), (sx, sy, 60, 8))
        pygame.draw.rect(bg, (160, 140, 20), (sx, sy + 24, 60, 8))
    # sandbag piles (drawn as rough ellipses)
    for _ in range(8):
        bx2 = rng.randint(40, SCREEN_WIDTH - 80); by2 = rng.randint(40, SCREEN_HEIGHT - 80)
        for k in range(4):
            pygame.draw.ellipse(bg, (120, 100, 55),
                                (bx2 + k*18, by2 + rng.randint(-4,4), 22, 14))
            pygame.draw.ellipse(bg, (140, 118, 68),
                                (bx2 + k*18 + 2, by2 + rng.randint(-3,3), 18, 10))
    # tyre tracks
    for _ in range(4):
        tx = rng.randint(60, SCREEN_WIDTH - 60); ty = rng.randint(60, SCREEN_HEIGHT - 60)
        for tt in range(0, 200, 16):
            pygame.draw.rect(bg, (28, 30, 20), (tx + tt, ty, 8, 14))
            pygame.draw.rect(bg, (28, 30, 20), (tx + tt, ty + 18, 8, 14))
    center_glow = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    pygame.draw.ellipse(center_glow, (0, 40, 0, 20),
                        (SCREEN_WIDTH//2 - 300, SCREEN_HEIGHT//2 - 200, 600, 400))
    bg.blit(center_glow, (0, 0))
    _add_vignette(bg, color=(10, 15, 5), strength=110)
    return bg

def make_background_beach(seed=77):
    """Tropical beach — sandy ground, water edge, palm shadows."""
    rng = random.Random(seed)
    bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    # sky gradient
    for y in range(SCREEN_HEIGHT):
        t = y / SCREEN_HEIGHT
        r = int(80 + t * 170); g = int(160 + t * 60); b = int(220 - t * 120)
        pygame.draw.line(bg, (r, g, b), (0, y), (SCREEN_WIDTH, y))
    # water at top section
    for y in range(0, 140):
        t = y / 140
        r = int(20 + t * 30); g = int(100 + t * 80); b = int(180 + t * 40)
        pygame.draw.line(bg, (r, g, b), (0, y), (SCREEN_WIDTH, y))
    # foam edge
    pygame.draw.rect(bg, (210, 240, 255), (0, 135, SCREEN_WIDTH, 12))
    pygame.draw.rect(bg, (240, 250, 255), (0, 138, SCREEN_WIDTH, 6))
    # wave ripples
    for i in range(5):
        wy = 120 + i * 4
        for wx in range(0, SCREEN_WIDTH, 60):
            pygame.draw.arc(bg, (180, 230, 255),
                            pygame.Rect(wx, wy, 50, 10), 0, math.pi, 2)
    # sandy floor
    for _ in range(12000):
        x = rng.randint(0, SCREEN_WIDTH - 1); y = rng.randint(148, SCREEN_HEIGHT - 1)
        r = rng.randint(200, 230); g = rng.randint(180, 210); b = rng.randint(100, 140)
        bg.set_at((x, y), (r, g, b))
    # sand dunes (soft bumps)
    for _ in range(6):
        dx = rng.randint(60, SCREEN_WIDTH - 60); dy = rng.randint(300, SCREEN_HEIGHT - 80)
        dw = rng.randint(120, 220); dh = rng.randint(18, 36)
        pygame.draw.ellipse(bg, (215, 195, 118), (dx - dw//2, dy, dw, dh))
    # palm tree shadows
    for _ in range(5):
        px2 = rng.randint(60, SCREEN_WIDTH - 60); py2 = rng.randint(200, 500)
        shadow = pygame.Surface((80, 30), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (150, 130, 60, 80), (0, 0, 80, 30))
        bg.blit(shadow, (px2 - 40, py2))
    # footprints
    for _ in range(20):
        fpx = rng.randint(50, SCREEN_WIDTH - 50); fpy = rng.randint(200, SCREEN_HEIGHT - 60)
        pygame.draw.ellipse(bg, (175, 158, 90), (fpx, fpy, 10, 16))
        pygame.draw.ellipse(bg, (175, 158, 90), (fpx + 18, fpy + 22, 10, 16))
    _add_vignette(bg, color=(20, 10, 0), strength=70)
    return bg

def make_background_arctic(seed=33):
    """Frozen arctic — icy ground, snow patches, frostbite atmosphere."""
    rng = random.Random(seed)
    bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    bg.fill((180, 200, 220))
    # icy texture
    for _ in range(10000):
        x = rng.randint(0, SCREEN_WIDTH - 1); y = rng.randint(0, SCREEN_HEIGHT - 1)
        shade = rng.randint(170, 215)
        bg.set_at((x, y), (shade, shade + 8, shade + 18))
    # ice cracks
    for _ in range(20):
        x1 = rng.randint(20, SCREEN_WIDTH - 20); y1 = rng.randint(20, SCREEN_HEIGHT - 20)
        x2 = x1 + rng.randint(-120, 120); y2 = y1 + rng.randint(-120, 120)
        pygame.draw.line(bg, (140, 170, 200), (x1, y1), (x2, y2), 2)
        pygame.draw.line(bg, (200, 220, 240), (x1 + 1, y1 + 1), (x2 + 1, y2 + 1), 1)
    # snow drifts
    for _ in range(12):
        sx = rng.randint(40, SCREEN_WIDTH - 40); sy = rng.randint(40, SCREEN_HEIGHT - 40)
        sw = rng.randint(80, 180); sh = rng.randint(20, 50)
        snow_surf = pygame.Surface((sw, sh), pygame.SRCALPHA)
        pygame.draw.ellipse(snow_surf, (240, 248, 255, 200), (0, 0, sw, sh))
        bg.blit(snow_surf, (sx - sw//2, sy - sh//2))
    # blizzard haze
    bliz = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    for _ in range(300):
        bx2 = rng.randint(0, SCREEN_WIDTH); by2 = rng.randint(0, SCREEN_HEIGHT)
        pygame.draw.line(bliz, (255, 255, 255, 60),
                         (bx2, by2), (bx2 + rng.randint(-12, 12), by2 + rng.randint(5, 20)), 1)
    bg.blit(bliz, (0, 0))
    # frozen puddles
    for _ in range(6):
        ix = rng.randint(80, SCREEN_WIDTH - 80); iy = rng.randint(80, SCREEN_HEIGHT - 80)
        iw = rng.randint(60, 120); ih = rng.randint(30, 60)
        ice_surf = pygame.Surface((iw, ih), pygame.SRCALPHA)
        pygame.draw.ellipse(ice_surf, (160, 200, 230, 160), (0, 0, iw, ih))
        pygame.draw.ellipse(ice_surf, (200, 230, 255, 80), (4, 4, iw - 8, ih - 8))
        bg.blit(ice_surf, (ix - iw//2, iy - ih//2))
    # sky tint at top
    for y in range(100):
        t = 1 - y / 100
        sky = pygame.Surface((SCREEN_WIDTH, 1), pygame.SRCALPHA)
        sky.fill((100, 140, 180, int(80 * t)))
        bg.blit(sky, (0, y))
    _add_vignette(bg, color=(20, 40, 70), strength=90)
    return bg

def make_background_forest(seed=55):
    """Dense forest — dark green canopy shadows, mossy ground."""
    rng = random.Random(seed)
    bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    bg.fill((22, 38, 18))
    # mossy ground texture
    for _ in range(9000):
        x = rng.randint(0, SCREEN_WIDTH - 1); y = rng.randint(0, SCREEN_HEIGHT - 1)
        r = rng.randint(15, 35); g = rng.randint(35, 65); b = rng.randint(10, 28)
        bg.set_at((x, y), (r, g, b))
    # tree root lines
    for _ in range(16):
        x1 = rng.randint(0, SCREEN_WIDTH); y1 = rng.randint(0, SCREEN_HEIGHT)
        x2 = x1 + rng.randint(-100, 100); y2 = y1 + rng.randint(-100, 100)
        pygame.draw.line(bg, (40, 28, 12), (x1, y1), (x2, y2), rng.randint(2, 5))
    # dappled light patches
    for _ in range(14):
        lx = rng.randint(40, SCREEN_WIDTH - 40); ly = rng.randint(40, SCREEN_HEIGHT - 40)
        lw = rng.randint(60, 130); lh = rng.randint(40, 80)
        light = pygame.Surface((lw, lh), pygame.SRCALPHA)
        pygame.draw.ellipse(light, (80, 110, 30, 45), (0, 0, lw, lh))
        bg.blit(light, (lx - lw//2, ly - lh//2))
    # leaf litter
    for _ in range(30):
        ex = rng.randint(20, SCREEN_WIDTH - 20); ey = rng.randint(20, SCREEN_HEIGHT - 20)
        pygame.draw.ellipse(bg, (30, 50, 15), (ex, ey, 14, 8))
    # canopy shadow overlay
    for _ in range(8):
        cx2 = rng.randint(0, SCREEN_WIDTH); cy2 = rng.randint(0, SCREEN_HEIGHT)
        cr2 = rng.randint(80, 160)
        shadow = pygame.Surface((cr2*2, cr2*2), pygame.SRCALPHA)
        pygame.draw.circle(shadow, (0, 20, 0, 55), (cr2, cr2), cr2)
        bg.blit(shadow, (cx2 - cr2, cy2 - cr2))
    center_glow = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    pygame.draw.ellipse(center_glow, (0, 60, 0, 18),
                        (SCREEN_WIDTH//2 - 280, SCREEN_HEIGHT//2 - 200, 560, 400))
    bg.blit(center_glow, (0, 0))
    _add_vignette(bg, color=(0, 10, 0), strength=130)
    return bg

# Map id → generator function
MAP_BACKGROUNDS = {
    "warehouse": make_background_warehouse,
    "mars":      make_background_mars,
    "military":  make_background_military,
    "beach":     make_background_beach,
    "arctic":    make_background_arctic,
    "forest":    make_background_forest,
}

def make_background(map_id="warehouse", seed=7):
    fn = MAP_BACKGROUNDS.get(map_id, make_background_warehouse)
    return fn(seed)



# ─── OBSTACLE DEFINITIONS ────────────────────────────
OBSTACLE_DEFS = [
    (130, 130, 48, 48, 'crate'),
    (680, 130, 48, 48, 'crate'),
    (130, 470, 48, 48, 'crate'),
    (680, 470, 48, 48, 'crate'),
    (390, 270, 48, 48, 'crate'),
    (220, 300, 36, 36, 'barrel'),
    (630, 300, 36, 36, 'barrel'),
    (450, 450, 36, 36, 'barrel'),
    (310, 130, 120, 20, 'wall'),
    (460, 130, 120, 20, 'wall'),
    (310, 490, 120, 20, 'wall'),
    (460, 490, 120, 20, 'wall'),
    (60,  270, 20, 110, 'wall'),
    (820, 270, 20, 110, 'wall'),
]

def obstacle_rects():
    return [pygame.Rect(x, y, w, h) for x,y,w,h,_ in OBSTACLE_DEFS]

def draw_obstacles(screen):

    for (x, y, w, h, kind) in OBSTACLE_DEFS:

        # ==========================================
        # SHADOW UNDER OBJECT
        # ==========================================

        shadow = pygame.Surface((w + 12, h + 12), pygame.SRCALPHA)

        pygame.draw.ellipse(
            shadow,
            (0, 0, 0, 70),
            (4, 6, w, h)
        )

        screen.blit(shadow, (x - 4, y - 2))

        # ==========================================
        # CRATES
        # ==========================================

        if kind == 'crate':

            # outer dark body
            pygame.draw.rect(
                screen,
                (48, 35, 20),
                (x, y, w, h),
                border_radius=6
            )

            # inner panel
            pygame.draw.rect(
                screen,
                (72, 52, 30),
                (x + 4, y + 4, w - 8, h - 8),
                border_radius=4
            )

            # cross wood pattern
            pygame.draw.line(
                screen,
                (32, 22, 12),
                (x + 6, y + 6),
                (x + w - 6, y + h - 6),
                2
            )

            pygame.draw.line(
                screen,
                (32, 22, 12),
                (x + w - 6, y + 6),
                (x + 6, y + h - 6),
                2
            )

            # border
            pygame.draw.rect(
                screen,
                (22, 18, 12),
                (x, y, w, h),
                2,
                border_radius=6
            )

        # ==========================================
        # BARRELS
        # ==========================================

        elif kind == 'barrel':

            pygame.draw.ellipse(
                screen,
                (120, 45, 12),
                (x, y, w, h)
            )

            pygame.draw.ellipse(
                screen,
                (180, 70, 20),
                (x + 4, y + 4, w - 8, h - 8)
            )

            pygame.draw.line(
                screen,
                (70, 20, 8),
                (x + 3, y + h//3),
                (x + w - 3, y + h//3),
                2
            )

            pygame.draw.line(
                screen,
                (70, 20, 8),
                (x + 3, y + 2*h//3),
                (x + w - 3, y + 2*h//3),
                2
            )

            pygame.draw.ellipse(
                screen,
                (40, 10, 5),
                (x, y, w, h),
                2
            )

        # ==========================================
        # WALLS
        # ==========================================

        elif kind == 'wall':

            pygame.draw.rect(
                screen,
                (42, 42, 50),
                (x, y, w, h),
                border_radius=4
            )

            bw = 26 if w > h else w
            bh = 14 if w > h else 26

            for bx in range(x, x + w, bw):

                for by in range(y, y + h, bh):

                    rw = min(bw - 2, x + w - bx - 1)
                    rh = min(bh - 2, y + h - by - 1)

                    if rw > 0 and rh > 0:

                        pygame.draw.rect(
                            screen,
                            (58, 58, 68),
                            (bx + 1, by + 1, rw, rh)
                        )

            pygame.draw.rect(
                screen,
                (18, 18, 22),
                (x, y, w, h),
                2,
                border_radius=4
            )
# ─── POWER-UP PICKUP SPRITE ──────────────────────────
class PowerUp(pygame.sprite.Sprite):
    """A collectable power-up that spawns on the map."""
    def __init__(self, kind):
        super().__init__()
        self.kind = kind
        cfg = POWERUP_DEFS[kind]
        self.color = cfg["color"]

        # Pulse animation
        self.tick  = random.randint(0, 60)
        self.base_image = self._draw_item(kind)
        self.image = self.base_image.copy()

        # Random spawn — avoid very edge
        x = random.randint(80, SCREEN_WIDTH  - 80)
        y = random.randint(100, SCREEN_HEIGHT - 80)
        self.rect = self.image.get_rect(center=(x, y))

    def _draw_item(self, kind):
        s = pygame.Surface((52, 52), pygame.SRCALPHA)

        # ── glowing aura ──
        for r in range(26, 18, -2):
            alpha = max(0, 60 - (26 - r) * 12)
            col   = (*POWERUP_DEFS[kind]["color"], alpha)
            pygame.draw.circle(s, col, (26, 26), r)

        if kind == "GRENADE":
            # Body — dark olive egg
            pygame.draw.ellipse(s, (55, 100, 45), (14, 16, 22, 26))
            pygame.draw.ellipse(s, (75, 130, 60), (16, 18, 18, 22))
            # Grooves
            for gy in [22, 27, 32]:
                pygame.draw.line(s, (40, 75, 35), (14, gy), (36, gy), 1)
            # Neck / collar
            pygame.draw.rect(s, (90, 90, 90), (22, 13, 8, 5), border_radius=2)
            # Lever (spoon)
            pygame.draw.rect(s, (180, 160, 60), (24, 8, 4, 7))
            pygame.draw.rect(s, (200, 180, 80), (20, 8, 10, 3), border_radius=1)
            # Pin ring
            pygame.draw.circle(s, (210, 200, 80), (22, 7), 4, 2)
            pygame.draw.circle(s, (210, 200, 80), (22, 7), 2, 1)
            # Highlight
            pygame.draw.ellipse(s, (120, 200, 100, 120), (17, 19, 7, 5))

        elif kind == "NUKE":
            # Warhead body
            pygame.draw.polygon(s, (80, 80, 90), [(26,6),(38,20),(36,40),(16,40),(14,20)])
            pygame.draw.polygon(s, (110, 110, 125), [(26,8),(36,21),(34,38),(18,38),(16,21)])
            # Nose cone
            pygame.draw.polygon(s, (220, 200, 60), [(26,4),(33,14),(19,14)])
            # Warning stripe
            for i in range(3):
                y0 = 22 + i * 6
                pygame.draw.rect(s, (255, 200, 0) if i%2==0 else (30,30,35),
                                 (16, y0, 20, 5))
            # Fins
            pygame.draw.polygon(s, (70, 70, 80), [(14,40),(8,46),(16,40)])
            pygame.draw.polygon(s, (70, 70, 80), [(38,40),(44,46),(36,40)])
            # Radiation symbol — 3 arcs
            cx2, cy2 = 26, 26
            pygame.draw.circle(s, (255,200,0), (cx2,cy2), 5)
            for a in range(0, 360, 120):
                rad = math.radians(a)
                ex  = int(cx2 + math.cos(rad)*10)
                ey  = int(cy2 + math.sin(rad)*10)
                pygame.draw.line(s, (255,200,0), (cx2,cy2), (ex,ey), 3)

        elif kind == "ROCKET":
            # Fuselage
            pygame.draw.rect(s, (180, 60, 25), (20, 14, 12, 28), border_radius=3)
            pygame.draw.rect(s, (220, 90, 40), (22, 16, 8, 24), border_radius=2)
            # Nose cone
            pygame.draw.polygon(s, (200, 200, 210), [(26,5),(32,16),(20,16)])
            pygame.draw.polygon(s, (230, 230, 240), [(26,7),(30,15),(22,15)])
            # Fins
            pygame.draw.polygon(s, (140, 40, 15), [(20,38),(14,46),(20,42)])
            pygame.draw.polygon(s, (140, 40, 15), [(32,38),(38,46),(32,42)])
            pygame.draw.polygon(s, (140, 40, 15), [(20,30),(14,36),(20,34)])
            pygame.draw.polygon(s, (140, 40, 15), [(32,30),(38,36),(32,34)])
            # Exhaust nozzle
            pygame.draw.ellipse(s, (60, 60, 70), (22, 40, 8, 5))
            # Flame flicker
            pygame.draw.polygon(s, (255,160,30), [(23,44),(29,44),(26,50)])
            pygame.draw.polygon(s, (255,220,80), [(24,44),(28,44),(26,48)])
            # Window
            pygame.draw.circle(s, (100, 200, 255), (26, 22), 4)
            pygame.draw.circle(s, (180, 230, 255), (25, 21), 2)

        elif kind == "LASER":
            # Sci-fi laser cannon body
            pygame.draw.rect(s, (30, 50, 90), (10, 22, 32, 10), border_radius=4)
            pygame.draw.rect(s, (50, 80, 140), (12, 24, 28, 6), border_radius=3)
            # Barrel
            pygame.draw.rect(s, (20, 40, 80), (36, 24, 10, 8), border_radius=2)
            # Energy cell
            pygame.draw.rect(s, (0, 200, 255), (14, 26, 6, 4), border_radius=2)
            pygame.draw.rect(s, (100, 240, 255), (15, 27, 4, 2))
            # Scope
            pygame.draw.rect(s, (40, 60, 110), (18, 18, 14, 5), border_radius=2)
            pygame.draw.circle(s, (60, 200, 255), (25, 20), 3)
            # Laser tip glow
            pygame.draw.circle(s, (0, 220, 255), (46, 28), 5)
            pygame.draw.circle(s, (180, 245, 255), (46, 28), 3)
            pygame.draw.circle(s, (255, 255, 255), (46, 28), 1)
            # Grip
            pygame.draw.rect(s, (25, 40, 75), (18, 32, 8, 10), border_radius=2)

        elif kind == "AIRSTRIKE":
            # Radio / beacon box
            pygame.draw.rect(s, (60, 55, 40), (12, 22, 28, 20), border_radius=3)
            pygame.draw.rect(s, (85, 80, 55), (14, 24, 24, 16), border_radius=2)
            # Screen
            pygame.draw.rect(s, (20, 180, 80), (16, 26, 12, 9), border_radius=1)
            pygame.draw.rect(s, (40, 220, 100), (17, 27, 10, 7), border_radius=1)
            # Blip on screen
            pygame.draw.circle(s, (255, 80, 80), (22, 31), 2)
            # Antenna
            pygame.draw.line(s, (130, 120, 90), (32, 22), (40, 8), 2)
            pygame.draw.circle(s, (255, 60, 60), (40, 7), 3)
            # Signal rings
            for r2 in [6, 10, 14]:
                pygame.draw.circle(s, (255, 60, 60, 80), (40, 7), r2, 1)
            # Buttons
            for bx2 in [28, 32]:
                pygame.draw.circle(s, (200, 50, 50), (bx2, 32), 2)
            # Bomb icons on side
            pygame.draw.ellipse(s, (50, 50, 55), (14, 34, 6, 5))
            pygame.draw.ellipse(s, (50, 50, 55), (22, 34, 6, 5))

        return s

    def update(self):
        self.tick += 1
        # Pulse scale 0.9 → 1.0 → 0.9
        scale = 0.88 + 0.12 * abs(math.sin(self.tick * 0.06))
        w = max(1, int(52 * scale))
        h = max(1, int(52 * scale))
        center = self.rect.center
        self.image = pygame.transform.scale(self.base_image, (w, h))
        self.rect  = self.image.get_rect(center=center)


# ─── EXPLOSION EFFECT ────────────────────────────────
class ExplosionEffect:
    """Draws an expanding ring + particles for grenade/nuke/rocket."""
    def __init__(self, x, y, radius, color=(255, 160, 30), duration=40):
        self.x       = x
        self.y       = y
        self.max_r   = radius
        self.color   = color
        self.life    = duration
        self.total   = duration
        self.done    = False

    def update(self):
        self.life -= 1
        if self.life <= 0:
            self.done = True

    def draw(self, screen):
        t      = 1 - self.life / self.total
        r      = int(self.max_r * t)
        alpha  = int(255 * (1 - t))
        if r < 1: return

        surf = pygame.Surface((r*2+4, r*2+4), pygame.SRCALPHA)
        # outer shockwave ring
        pygame.draw.circle(surf, (*self.color, alpha),    (r+2, r+2), r, 4)
        # inner fire fill fading
        fill_r = max(1, int(r * 0.6))
        pygame.draw.circle(surf, (*self.color, alpha//3), (r+2, r+2), fill_r)
        # bright core early on
        if t < 0.3:
            core_r = max(1, int(r * 0.25))
            pygame.draw.circle(surf, (255, 255, 220, int(220*(1-t/0.3))),
                               (r+2, r+2), core_r)
        screen.blit(surf, (self.x - r - 2, self.y - r - 2))


# ─── LASER BEAM EFFECT ───────────────────────────────
class LaserBeam:
    """A brief full-screen-width laser sweep."""
    def __init__(self, x, y, tx, ty):
        self.ox   = x; self.oy = y
        self.tx   = tx; self.ty = ty
        self.life = 18
        self.total= 18
        self.done = False

    def update(self):
        self.life -= 1
        if self.life <= 0: self.done = True

    def draw(self, screen):
        t     = self.life / self.total
        alpha = int(255 * t)
        # direction
        dx = self.tx - self.ox
        dy = self.ty - self.oy
        d  = math.hypot(dx, dy) or 1
        # extend to far edge
        far = 1400
        ex  = int(self.ox + dx/d * far)
        ey  = int(self.oy + dy/d * far)
        # glow layers
        for width, col_alpha in [(14, 60), (8, 120), (4, 200), (2, 255)]:
            surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            pygame.draw.line(surf, (60, 210, 255, int(col_alpha * t)),
                             (self.ox, self.oy), (ex, ey), width)
            screen.blit(surf, (0, 0))

# ─── PARTICLE ───────────────────────────────────────
class Particle(pygame.sprite.Sprite):
    def __init__(self, x, y, color=BLOOD_RED):
        super().__init__()
        s = random.randint(3, 7)
        self.image = pygame.Surface((s, s), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (s//2, s//2), s//2)
        self.rect = self.image.get_rect(center=(x, y))
        self.vx   = random.uniform(-4, 4)
        self.vy   = random.uniform(-4, 4)
        self.fx   = float(x); self.fy = float(y)
        self.life = random.randint(15, 30)

    def update(self):
        self.fx += self.vx; self.fy += self.vy; self.vy += 0.15
        self.rect.center = (int(self.fx), int(self.fy))
        self.life -= 1
        if self.life <= 0: self.kill()

# ─── MUZZLE FLASH ───────────────────────────────────
class Flash(pygame.sprite.Sprite):
    def __init__(self, x, y, weapon_name="PISTOL"):
        super().__init__()
        wn = weapon_name

        if wn == "PISTOL":
            # Classic round yellow flash
            self.image = pygame.Surface((24, 24), pygame.SRCALPHA)
            pygame.draw.circle(self.image, (255, 230, 80, 200), (12, 12), 12)
            pygame.draw.circle(self.image, (255, 255, 220), (12, 12), 5)
            self.life = 4

        elif wn == "SHOTGUN":
            # Wide orange burst
            self.image = pygame.Surface((52, 34), pygame.SRCALPHA)
            pygame.draw.ellipse(self.image, (255, 130, 30, 210), (0, 5, 52, 24))
            pygame.draw.ellipse(self.image, (255, 220, 100, 180), (6, 9, 30, 16))
            pygame.draw.circle(self.image, (255, 255, 200), (10, 17), 6)
            self.life = 6

        elif wn == "SMG":
            # Small rapid blue-white flash
            self.image = pygame.Surface((16, 16), pygame.SRCALPHA)
            pygame.draw.circle(self.image, (180, 240, 255, 200), (8, 8), 8)
            pygame.draw.circle(self.image, (240, 255, 255), (8, 8), 3)
            self.life = 3

        elif wn == "SNIPER":
            # Long white beam flash
            self.image = pygame.Surface((60, 10), pygame.SRCALPHA)
            pygame.draw.ellipse(self.image, (255, 100, 100, 220), (0, 2, 60, 6))
            pygame.draw.ellipse(self.image, (255, 255, 255, 240), (0, 3, 30, 4))
            self.life = 5

        elif wn == "FLAMETHROWER":
            # Fire cone — big orange blob
            self.image = pygame.Surface((48, 48), pygame.SRCALPHA)
            for _ in range(6):
                rx = random.randint(4, 44)
                ry = random.randint(4, 44)
                rc = random.randint(10, 22)
                col = (random.randint(220, 255), random.randint(80, 180), 10, 160)
                pygame.draw.circle(self.image, col, (rx, ry), rc)
            pygame.draw.circle(self.image, (255, 240, 80, 180), (24, 24), 10)
            self.life = 5

        else:
            self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
            pygame.draw.circle(self.image, (255,240,100,200), (10,10), 10)
            pygame.draw.circle(self.image, WHITE, (10,10), 5)
            self.life = 4

        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        self.life -= 1
        if self.life <= 0: self.kill()

# ─── BULLET ─────────────────────────────────────────
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, tx, ty,
                damage=1,
             speed=10,
             color=YELLOW,
             spread=0,
             weapon_name="PISTOL"):
        super().__init__()

        # ── weapon-specific bullet shapes ──
        wn = weapon_name
        if wn == "PISTOL":
            surf = pygame.Surface((14, 5), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, (255, 230, 80), (0, 0, 14, 5))
            pygame.draw.ellipse(surf, (255, 255, 180), (1, 1, 7, 3))
        elif wn == "SHOTGUN":
            surf = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 160, 60), (4, 4), 4)
            pygame.draw.circle(surf, (255, 220, 140), (4, 4), 2)
        elif wn == "SMG":
            surf = pygame.Surface((10, 4), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, (180, 240, 255), (0, 0, 10, 4))
            pygame.draw.ellipse(surf, (230, 255, 255), (1, 1, 5, 2))
        elif wn == "SNIPER":
            surf = pygame.Surface((22, 4), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, (255, 80, 80), (0, 0, 22, 4))
            pygame.draw.ellipse(surf, (255, 200, 200), (2, 1, 12, 2))
        elif wn == "FLAMETHROWER":
            sz = random.randint(10, 18)
            surf = pygame.Surface((sz, sz), pygame.SRCALPHA)
            r_col = (random.randint(220, 255), random.randint(60, 140), 20)
            pygame.draw.circle(surf, r_col, (sz//2, sz//2), sz//2)
            pygame.draw.circle(surf, (255, 220, 80), (sz//2, sz//2), sz//4)
        else:
            surf = pygame.Surface((14, 5), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, color, (0, 0, 14, 5))

        angle = math.degrees(math.atan2(-(ty-y), tx-x))
        self.image = pygame.transform.rotate(surf, angle)
        self.rect  = self.image.get_rect(center=(x,y))
        angle_offset = random.uniform(-spread, spread)

        base_angle = math.atan2(ty-y, tx-x)
        final_angle = base_angle + math.radians(angle_offset)

        self.vx = math.cos(final_angle) * speed
        self.vy = math.sin(final_angle) * speed
        self.damage = damage
        self.fx = float(x); self.fy = float(y)

    def update(self):
        self.fx += self.vx; self.fy += self.vy
        self.rect.center = (int(self.fx), int(self.fy))
        if not pygame.Rect(-40,-40,SCREEN_WIDTH+80,SCREEN_HEIGHT+80).colliderect(self.rect):
            self.kill()

# ─── GUN SPRITES (drawn in player hand) ─────────────
def draw_gun_on_player(base_img, weapon_name):
    """
    Composite a weapon shape onto a copy of base_img (58x58).
    Gun points RIGHT (0°). Player center is (29,29).
    Gun barrel tip is at roughly x=50, y=29 (right side).
    """
    size = base_img.get_size()
    cx, cy = size[0] // 2, size[1] // 2   # e.g. (29, 29)

    surf = base_img.copy()

    # Barrel start offset from center (pointing right)
    bx = cx + 10   # start gun body a bit right of center
    by = cy + 2    # slightly below center (hand position)

    wn = weapon_name

    if wn == "PISTOL":
        # Compact dark grey pistol
        # body
        pygame.draw.rect(surf, (55, 55, 60), (bx - 2, by - 3, 16, 7), border_radius=2)
        # barrel
        pygame.draw.rect(surf, (40, 40, 45), (bx + 10, by - 2, 9, 4), border_radius=1)
        # grip
        pygame.draw.rect(surf, (70, 50, 30), (bx, by + 4, 7, 7), border_radius=2)
        # slide detail
        pygame.draw.line(surf, (80, 80, 85), (bx, by - 2), (bx + 12, by - 2), 1)
        # muzzle tip
        pygame.draw.rect(surf, (30, 30, 35), (bx + 18, by - 1, 3, 3))

    elif wn == "SHOTGUN":
        # Long double-barrel pump shotgun
        # stock
        pygame.draw.rect(surf, (100, 65, 30), (bx - 6, by - 2, 10, 8), border_radius=2)
        # body
        pygame.draw.rect(surf, (60, 60, 65), (bx + 2, by - 3, 14, 8), border_radius=2)
        # pump grip
        pygame.draw.rect(surf, (80, 55, 25), (bx + 8, by + 2, 8, 5), border_radius=1)
        # top barrel
        pygame.draw.rect(surf, (40, 40, 45), (bx + 14, by - 4, 14, 3), border_radius=1)
        # bottom barrel
        pygame.draw.rect(surf, (45, 45, 50), (bx + 14, by - 1, 14, 3), border_radius=1)
        # muzzle ends
        pygame.draw.rect(surf, (25, 25, 28), (bx + 27, by - 5, 3, 3))
        pygame.draw.rect(surf, (25, 25, 28), (bx + 27, by - 2, 3, 3))

    elif wn == "SMG":
        # Compact boxy SMG with mag
        # stock stub
        pygame.draw.rect(surf, (50, 50, 55), (bx - 4, by - 2, 8, 6), border_radius=2)
        # body
        pygame.draw.rect(surf, (65, 65, 70), (bx + 2, by - 4, 14, 9), border_radius=3)
        # mag
        pygame.draw.rect(surf, (45, 45, 50), (bx + 5, by + 5, 5, 9), border_radius=2)
        # barrel
        pygame.draw.rect(surf, (35, 35, 40), (bx + 14, by - 2, 10, 4), border_radius=1)
        # charging handle
        pygame.draw.rect(surf, (80, 80, 85), (bx + 9, by - 5, 4, 2))
        # muzzle
        pygame.draw.rect(surf, (20, 20, 25), (bx + 23, by - 1, 3, 3))

    elif wn == "SNIPER":
        # Long sniper rifle with scope
        # stock
        pygame.draw.rect(surf, (80, 55, 28), (bx - 8, by - 1, 12, 5), border_radius=2)
        # body
        pygame.draw.rect(surf, (45, 45, 50), (bx + 2, by - 2, 16, 6), border_radius=2)
        # long barrel
        pygame.draw.rect(surf, (30, 30, 35), (bx + 16, by - 1, 18, 4), border_radius=1)
        # scope body
        pygame.draw.rect(surf, (25, 25, 30), (bx + 5, by - 8, 14, 5), border_radius=3)
        # scope lens (front)
        pygame.draw.circle(surf, (60, 180, 220), (bx + 19, by - 6), 2)
        # scope lens (rear)
        pygame.draw.circle(surf, (60, 180, 220), (bx + 5, by - 6), 2)
        # bipod hint
        pygame.draw.line(surf, (55, 55, 60), (bx + 20, by + 4), (bx + 18, by + 9), 2)
        pygame.draw.line(surf, (55, 55, 60), (bx + 24, by + 4), (bx + 26, by + 9), 2)
        # muzzle brake
        pygame.draw.rect(surf, (20, 20, 25), (bx + 33, by - 2, 4, 6))

    elif wn == "FLAMETHROWER":
        # Tank on back + hose + nozzle
        # tank (behind player, left side)
        pygame.draw.rect(surf, (180, 80, 20), (bx - 10, by - 6, 10, 14), border_radius=4)
        pygame.draw.rect(surf, (220, 110, 30), (bx - 9, by - 5, 8, 12), border_radius=3)
        # hose
        pygame.draw.line(surf, (60, 40, 20), (bx, by + 2), (bx + 8, by + 1), 3)
        # grip / handle
        pygame.draw.rect(surf, (50, 35, 15), (bx + 6, by - 2, 8, 8), border_radius=2)
        # nozzle cone
        points = [
            (bx + 13, by - 1),
            (bx + 13, by + 5),
            (bx + 26, by + 7),
            (bx + 26, by - 3),
        ]
        pygame.draw.polygon(surf, (70, 50, 20), points)
        # nozzle tip
        pygame.draw.rect(surf, (40, 28, 12), (bx + 25, by - 4, 5, 10), border_radius=2)
        # heat glow on tip
        pygame.draw.circle(surf, (255, 140, 20, 180), (bx + 30, by + 2), 3)

    return surf


# ─── PLAYER ─────────────────────────────────────────
class Player(pygame.sprite.Sprite):
    def __init__(self, img):
        super().__init__()
        self.base  = img
        self.image = img
        self.rect  = self.image.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
        self.health      = MAX_HEALTH
        self.score       = 0
        self.lives       = 1          # start with 1 extra life
        self._next_life_idx = 0       # index into LIFE_MILESTONES
        self.weapon = "PISTOL"
        self._last_weapon = None
        self._gun_base = img   # base+gun composite, rebuilt on weapon change
        self.hurt_timer  = 0
        self.shoot_timer = 0
        self.fx = float(self.rect.x)
        self.fy = float(self.rect.y)
        self._rebuild_gun_base()

    def _rebuild_gun_base(self):
        self._gun_base = draw_gun_on_player(self.base, self.weapon)
        self._last_weapon = self.weapon

    def update(self):
        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_LEFT]  or keys[pygame.K_a]: dx -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx += 1
        if keys[pygame.K_UP]    or keys[pygame.K_w]: dy -= 1
        if keys[pygame.K_DOWN]  or keys[pygame.K_s]: dy += 1
        if dx and dy:
            dx *= 0.707; dy *= 0.707

        self.fx += dx * PLAYER_SPEED
        self.fy += dy * PLAYER_SPEED
        self.fx  = max(0, min(self.fx, SCREEN_WIDTH  - self.rect.width))
        self.fy  = max(0, min(self.fy, SCREEN_HEIGHT - self.rect.height))
        self.rect.x = int(self.fx)
        self.rect.y = int(self.fy)

        # Rebuild gun composite only when weapon changes
        if self.weapon != self._last_weapon:
            self._rebuild_gun_base()

        mx, my = pygame.mouse.get_pos()
        angle  = math.degrees(math.atan2(-(my - self.rect.centery), mx - self.rect.centerx))
        self.image = pygame.transform.rotate(self._gun_base, angle)
        self.rect  = self.image.get_rect(center=self.rect.center)

        if self.hurt_timer  > 0: self.hurt_timer  -= 1
        if self.shoot_timer > 0: self.shoot_timer -= 1

# ─── ZOMBIE ─────────────────────────────────────────
class Zombie(pygame.sprite.Sprite):
    def __init__(self, img, speed_boost=0):
        super().__init__()
        self.base   = img
        self.image  = img
        self.health = 3
        self.rect   = self.image.get_rect()
        side = random.choice(['top','bottom','left','right'])
        if   side == 'top':    self.rect.x = random.randint(0,SCREEN_WIDTH);  self.rect.y = -60
        elif side == 'bottom': self.rect.x = random.randint(0,SCREEN_WIDTH);  self.rect.y = SCREEN_HEIGHT+60
        elif side == 'left':   self.rect.x = -60;             self.rect.y = random.randint(0,SCREEN_HEIGHT)
        else:                  self.rect.x = SCREEN_WIDTH+60; self.rect.y = random.randint(0,SCREEN_HEIGHT)
        self.speed = 1.4 + random.uniform(0, 0.5) + speed_boost
        self.fx = float(self.rect.x); self.fy = float(self.rect.y)

    def update(self, player):
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        d  = math.hypot(dx, dy) or 1
        self.fx += (dx/d) * self.speed
        self.fy += (dy/d) * self.speed
        self.rect.x = int(self.fx); self.rect.y = int(self.fy)
        angle = math.degrees(math.atan2(-dy, dx))
        self.image = pygame.transform.rotate(self.base, angle)
        self.rect  = self.image.get_rect(center=self.rect.center)

# ─── BOSS ZOMBIE ─────────────────────────────────────
class BossZombie(pygame.sprite.Sprite):
    """Massive boss that spawns at end of each wave. Has phases."""
    BASE_HP = 30   # wave 1 boss hp — scales with wave

    def __init__(self, wave=1, speed_bonus=0):
        super().__init__()
        self.max_hp  = self.BASE_HP + wave * 15
        self.health  = self.max_hp
        self.speed   = 0.8 + speed_bonus * 0.5
        self.wave    = wave
        self.fx      = float(SCREEN_WIDTH // 2)
        self.fy      = float(-100)
        self.hurt_flash = 0
        self.tick    = 0
        # build image
        self._surf   = self._build_image()
        self.image   = self._surf.copy()
        self.rect    = self.image.get_rect(center=(int(self.fx), int(self.fy)))

    def _build_image(self):
        """Draw a big menacing boss zombie procedurally."""
        s = pygame.Surface((90, 90), pygame.SRCALPHA)
        # Phase colour: green → orange → red based on wave
        phase = min(self.wave - 1, 2)
        body_colors = [
            ((30, 120, 30), (60, 180, 40)),   # wave 1 — toxic green
            ((160, 80, 10), (220, 120, 20)),  # wave 2 — rusted orange
            ((140, 10, 10), (200, 30, 30)),   # wave 3+ — blood red
        ]
        dark_c, bright_c = body_colors[phase]

        # Shadow
        pygame.draw.ellipse(s, (0, 0, 0, 60), (10, 60, 70, 28))

        # Body — large hunched torso
        pygame.draw.ellipse(s, dark_c,   (18, 20, 54, 58))
        pygame.draw.ellipse(s, bright_c, (22, 24, 46, 50))

        # Head — oversized
        pygame.draw.circle(s, dark_c,   (45, 20), 20)
        pygame.draw.circle(s, bright_c, (45, 20), 16)

        # Glowing eyes (evil red)
        for ex, ey in [(38, 16), (52, 16)]:
            pygame.draw.circle(s, (255, 40, 0), (ex, ey), 5)
            pygame.draw.circle(s, (255, 180, 0), (ex, ey), 3)
            pygame.draw.circle(s, (255, 255, 150), (ex, ey), 1)

        # Arms — long reaching claws
        # left arm
        pygame.draw.line(s, dark_c, (22, 40), (4, 62), 8)
        pygame.draw.line(s, bright_c, (22, 40), (4, 62), 4)
        # claws left
        for cx2, cy2, cx3, cy3 in [(4,62,0,56),(4,62,0,68),(4,62,8,70)]:
            pygame.draw.line(s, (200, 200, 200), (cx2, cy2), (cx3, cy3), 2)
        # right arm
        pygame.draw.line(s, dark_c, (68, 40), (86, 62), 8)
        pygame.draw.line(s, bright_c, (68, 40), (86, 62), 4)
        # claws right
        for cx2, cy2, cx3, cy3 in [(86,62,90,56),(86,62,90,68),(86,62,82,70)]:
            pygame.draw.line(s, (200, 200, 200), (cx2, cy2), (cx3, cy3), 2)

        # Legs
        pygame.draw.line(s, dark_c,   (36, 68), (28, 86), 10)
        pygame.draw.line(s, bright_c, (36, 68), (28, 86),  5)
        pygame.draw.line(s, dark_c,   (54, 68), (62, 86), 10)
        pygame.draw.line(s, bright_c, (54, 68), (62, 86),  5)

        # Wounds / scars
        for i in range(3):
            wx2 = 28 + i * 14; wy2 = 30 + i * 10
            pygame.draw.line(s, (0, 0, 0), (wx2, wy2), (wx2 + 6, wy2 + 8), 2)

        # BOSS label glow
        try:
            font = pygame.font.Font(None, 20)
            lbl = font.render("BOSS", True, (255, 220, 0))
            s.blit(lbl, (45 - lbl.get_width()//2, 2))
        except Exception:
            pass

        return s

    def update(self, player):
        self.tick += 1
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        d  = math.hypot(dx, dy) or 1
        # Charge speed boost when close
        charge = 1.0 + max(0, (200 - d) / 200) * 0.8
        self.fx += (dx/d) * self.speed * charge
        self.fy += (dy/d) * self.speed * charge
        self.rect.x = int(self.fx); self.rect.y = int(self.fy)

        # Rotate toward player
        angle = math.degrees(math.atan2(-dy, dx))

        if self.hurt_flash > 0:
            self.hurt_flash -= 1
            flash_surf = self._surf.copy()
            flash_surf.fill((255, 80, 80, 160), special_flags=pygame.BLEND_RGBA_ADD)
            self.image = pygame.transform.rotate(flash_surf, angle)
        else:
            self.image = pygame.transform.rotate(self._surf, angle)

        self.rect = self.image.get_rect(center=self.rect.center)

    def on_hit(self, damage):
        self.health -= damage
        self.hurt_flash = 8

    def draw_healthbar(self, screen):
        bx = self.rect.centerx - 50
        by = self.rect.top - 14
        # background
        pygame.draw.rect(screen, (40, 10, 10), (bx, by, 100, 10), border_radius=5)
        # fill
        ratio = max(self.health / self.max_hp, 0)
        fill_c = (50, 220, 50) if ratio > 0.5 else (255, 200, 0) if ratio > 0.25 else (220, 30, 30)
        pygame.draw.rect(screen, fill_c, (bx, by, int(100 * ratio), 10), border_radius=5)
        # border
        pygame.draw.rect(screen, (200, 180, 0), (bx, by, 100, 10), 2, border_radius=5)


# ─── EXTRA LIFE NOTIFICATION ─────────────────────────
class LifeNotification:
    """Floating '+ LIFE' text that rises and fades."""
    def __init__(self, x, y):
        self.x = float(x); self.y = float(y)
        self.life = 90; self.total = 90
        self.done = False

    def update(self):
        self.y -= 1.2
        self.life -= 1
        if self.life <= 0: self.done = True

    def draw(self, screen, font):
        alpha = int(255 * self.life / self.total)
        scale = 1.0 + 0.5 * (1 - self.life / self.total) * (self.life / self.total) * 4
        txt = font.render("+ LIFE", True, (80, 255, 80))
        w = int(txt.get_width() * scale); h = int(txt.get_height() * scale)
        if w > 0 and h > 0:
            scaled = pygame.transform.scale(txt, (w, h))
            scaled.set_alpha(alpha)
            screen.blit(scaled, (int(self.x) - w//2, int(self.y) - h//2))


# ─── BOSS ARRIVAL BANNER ─────────────────────────────
class BossBanner:
    """Full-width dramatic boss warning banner."""
    def __init__(self):
        self.life  = 180; self.total = 180
        self.done  = False

    def update(self):
        self.life -= 1
        if self.life <= 0: self.done = True

    def draw(self, screen, font_big, font_med):
        t = self.life / self.total
        # phase: slide in, hold, slide out
        if t > 0.75:
            slide = (1 - t) / 0.25
        elif t < 0.15:
            slide = t / 0.15
        else:
            slide = 1.0

        panel_h = 100
        py = int(SCREEN_HEIGHT//2 - panel_h//2)
        panel_w = int(SCREEN_WIDTH * slide)
        panel_x = SCREEN_WIDTH//2 - panel_w//2

        if panel_w < 4: return

        # dark red panel
        surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(surf, (100, 0, 0, 220), (0, 0, panel_w, panel_h), border_radius=10)
        pygame.draw.rect(surf, (255, 40, 0, 200), (0, 0, panel_w, panel_h), 3, border_radius=10)
        screen.blit(surf, (panel_x, py))

        if panel_w > 300:
            alpha = int(255 * min(1.0, (panel_w - 300) / 200))
            title = font_big.render("⚠  BOSS INCOMING  ⚠", True, (255, 60, 0))
            title.set_alpha(alpha)
            screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, py + 12))
            sub = font_med.render("Survive the wave boss to continue!", True, (255, 200, 80))
            sub.set_alpha(alpha)
            screen.blit(sub, (SCREEN_WIDTH//2 - sub.get_width()//2, py + 62))


# ─── HUD ────────────────────────────────────────────
def draw_hud(screen, player, zombies, wave,
             font_ui, font_small,
             level_name="", level_color=WHITE,
             held_powerup=None, boss=None):

    # ==========================================
    # TOP GLASS BAR
    # ==========================================

    hud = pygame.Surface(
        (SCREEN_WIDTH, 72),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        hud,
        (8, 8, 10, 220),
        (0, 0, SCREEN_WIDTH, 72)
    )

    # subtle bottom border
    pygame.draw.line(
        hud,
        (60, 60, 70),
        (0, 89),
        (SCREEN_WIDTH, 70),
        1
    )

    screen.blit(hud, (0, 0))

    # ==========================================
    # HEALTH BAR PANEL
    # ==========================================

    panel_x = 20
    panel_y = 16

    panel_w = 240
    panel_h = 36

    # shadow
    shadow = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)

    pygame.draw.rect(
        shadow,
        (0, 0, 0, 90),
        (0, 4, panel_w, panel_h),
        border_radius=18
    )

    screen.blit(shadow, (panel_x, panel_y))

    # panel
    pygame.draw.rect(
        screen,
        (18, 18, 22),
        (panel_x, panel_y, panel_w, panel_h),
        border_radius=18
    )

    pygame.draw.rect(
        screen,
        (45, 45, 55),
        (panel_x, panel_y, panel_w, panel_h),
        2,
        border_radius=18
    )

    # ==========================================
    # HEALTH BAR
    # ==========================================

    bar_x = panel_x + 16
    bar_y = panel_y + 16

    bar_w = 160
    bar_h = 18

    pygame.draw.rect(
        screen,
        (40, 40, 45),
        (bar_x, bar_y, bar_w, bar_h),
        border_radius=10
    )

    ratio = max(player.health / MAX_HEALTH, 0)

    # dynamic classy colors
    health_color = (
        (50, 220, 90)
        if ratio > 0.6 else
        (255, 200, 40)
        if ratio > 0.3 else
        (220, 40, 40)
    )

    # glow effect
    if ratio > 0:

        glow = pygame.Surface((bar_w, bar_h), pygame.SRCALPHA)

        pygame.draw.rect(
            glow,
            (*health_color, 70),
            (0, 0, int(bar_w * ratio), bar_h),
            border_radius=10
        )

        screen.blit(glow, (bar_x, bar_y))

        pygame.draw.rect(
            screen,
            health_color,
            (bar_x, bar_y, int(bar_w * ratio), bar_h),
            border_radius=10
        )

    # top shine
    pygame.draw.line(
        screen,
        (255, 255, 255, 35),
        (bar_x + 5, bar_y + 3),
        (bar_x + bar_w - 5, bar_y + 3),
        1
    )

    # HP text
    hp_text = font_ui.render(
        f"{player.health} HP",
        True,
        WHITE
    )

    screen.blit(
        hp_text,
        (bar_x + bar_w + 18, bar_y - 4)
    )

    # ==========================================
    # STATS PANEL
    # ==========================================

    stat_y = 42

    kills = font_ui.render(
        f"KILLS  {player.score}",
        True,
        (255, 200, 40)
    )

    screen.blit(kills, (24, stat_y))

    wave_text = font_ui.render(
        f"WAVE  {wave}",
        True,
        (220, 40, 40)
    )

    screen.blit(wave_text, (220, stat_y))

    zombies_text = font_ui.render(
        f"ZOMBIES  {len(zombies)}",
        True,
        WHITE
    )

    screen.blit(zombies_text, (540, 16))
    weapon_text = font_ui.render(
    f"WEAPON : {player.weapon}",
    True,
    YELLOW
)

    screen.blit(weapon_text, (540, 40))

    # ==========================================
    # EXTRA LIVES — heart icons
    # ==========================================
    heart_x = 20
    heart_y = 70
    for i in range(MAX_LIVES):
        filled = i < player.lives
        col = (220, 40, 80) if filled else (60, 30, 35)
        border_col = (255, 100, 120) if filled else (80, 50, 55)
        hx = heart_x + i * 30
        # heart shape via two circles + triangle
        hs = pygame.Surface((22, 22), pygame.SRCALPHA)
        pygame.draw.circle(hs, col,        (7,  7), 6)
        pygame.draw.circle(hs, col,        (15, 7), 6)
        pygame.draw.polygon(hs, col,       [(1, 9), (11, 21), (21, 9)])
        pygame.draw.circle(hs, border_col, (7,  7), 6, 1)
        pygame.draw.circle(hs, border_col, (15, 7), 6, 1)
        if filled:
            pygame.draw.circle(hs, (255, 160, 170), (9, 5), 2)
        screen.blit(hs, (hx, heart_y))

    lives_lbl = font_small.render("LIVES", True, (160, 80, 100))
    screen.blit(lives_lbl, (heart_x + MAX_LIVES * 30 + 6, heart_y + 4))

    # ==========================================
    # BOSS HEALTH BAR (top-center, large)
    # ==========================================
    if boss is not None:
        bw = 360; bh = 22
        bx = SCREEN_WIDTH//2 - bw//2
        by = 78
        pygame.draw.rect(screen, (30, 10, 10), (bx, by, bw, bh), border_radius=10)
        ratio = max(boss.health / boss.max_hp, 0)
        fill_c = (50, 220, 50) if ratio > 0.5 else (255, 200, 0) if ratio > 0.25 else (220, 30, 30)
        if ratio > 0:
            pygame.draw.rect(screen, fill_c, (bx, by, int(bw * ratio), bh), border_radius=10)
        pygame.draw.rect(screen, (255, 60, 0), (bx, by, bw, bh), 2, border_radius=10)
        boss_lbl = font_ui.render(f"BOSS  {boss.health}/{boss.max_hp}", True, (255, 220, 80))
        screen.blit(boss_lbl, (SCREEN_WIDTH//2 - boss_lbl.get_width()//2, by + 2))

    # ==========================================
    # LEVEL DISPLAY
    # ==========================================

    if level_name:

        lvl = font_ui.render(
            level_name.upper(),
            True,
            level_color
        )

        screen.blit(
            lvl,
            (
                SCREEN_WIDTH - lvl.get_width() - 18,
                54
            )
        )

    # ==========================================
    # POWER-UP HUD (bottom-center)
    # ==========================================
    if held_powerup:
        pdef  = POWERUP_DEFS[held_powerup]
        pcol  = pdef["color"]
        # Panel
        pw, ph = 260, 38
        px2 = SCREEN_WIDTH//2 - pw//2
        py2 = SCREEN_HEIGHT - ph - 8
        panel = pygame.Surface((pw, ph), pygame.SRCALPHA)
        pygame.draw.rect(panel, (10, 10, 14, 210), (0, 0, pw, ph), border_radius=12)
        pygame.draw.rect(panel, (*pcol, 200),       (0, 0, pw, ph), 2, border_radius=12)
        screen.blit(panel, (px2, py2))
        # Icon (mini re-draw of powerup)
        mini = PowerUp(held_powerup).base_image
        mini = pygame.transform.scale(mini, (28, 28))
        screen.blit(mini, (px2 + 8, py2 + 5))
        # Label
        label = font_ui.render(f"{held_powerup}  [F] to use", True, pcol)
        screen.blit(label, (px2 + 42, py2 + 9))


def game_over_screen(screen, bg, score, font_big, font_med):

    # ==========================================
    # BACKGROUND
    # ==========================================

    screen.blit(bg, (0, 0))

    # ==========================================
    # DARK OVERLAY
    # ==========================================

    overlay = pygame.Surface(
        (SCREEN_WIDTH, SCREEN_HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 210))

    screen.blit(overlay, (0, 0))

    # ==========================================
    # BLOOD FOG
    # ==========================================

    blood = pygame.Surface(
        (SCREEN_WIDTH, SCREEN_HEIGHT),
        pygame.SRCALPHA
    )

    for _ in range(14):

        x = random.randint(0, SCREEN_WIDTH)
        y = random.randint(0, SCREEN_HEIGHT)

        pygame.draw.circle(
            blood,
            (120, 0, 0, 40),
            (x, y),
            random.randint(120, 260)
        )

    screen.blit(blood, (0, 0))

    # ==========================================
    # MAIN PANEL
    # ==========================================

    panel_w = 520
    panel_h = 440

    panel_x = SCREEN_WIDTH//2 - panel_w//2
    panel_y = SCREEN_HEIGHT//2 - panel_h//2

    # shadow
    shadow = pygame.Surface(
        (panel_w, panel_h),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        shadow,
        (0, 0, 0, 140),
        (0, 12, panel_w, panel_h),
        border_radius=28
    )

    screen.blit(shadow, (panel_x, panel_y))

    # panel
    pygame.draw.rect(
        screen,
        (10, 10, 14),
        (panel_x, panel_y, panel_w, panel_h),
        border_radius=28
    )

    pygame.draw.rect(
        screen,
        (70, 70, 80),
        (panel_x, panel_y, panel_w, panel_h),
        2,
        border_radius=28
    )

    # ==========================================
    # TITLE
    # ==========================================

    title = font_big.render(
        "YOU DIED",
        True,
        (255, 40, 40)
    )

    screen.blit(
        title,
        (
            SCREEN_WIDTH//2 - title.get_width()//2,
            panel_y + 36
        )
    )

    # ==========================================
    # SCORE
    # ==========================================

    score_txt = font_med.render(
        f"ZOMBIES KILLED : {score}",
        True,
        (255, 210, 60)
    )

    screen.blit(
        score_txt,
        (
            SCREEN_WIDTH//2 - score_txt.get_width()//2,
            panel_y + 130
        )
    )

    # ==========================================
    # BUTTONS
    # ==========================================

    btn_w = 300
    btn_h = 46

    btn_x = SCREEN_WIDTH//2 - btn_w//2

    buttons = [
        ("RESTART  [R]", panel_y + 210),
        ("MAIN MENU  [M]", panel_y + 280),
        ("QUIT GAME  [Q]", panel_y + 350),
    ]

    mouse = pygame.mouse.get_pos()

    for text, y in buttons:

        rect = pygame.Rect(
            btn_x,
            y,
            btn_w,
            btn_h
        )

        hover = rect.collidepoint(mouse)

        # shadow
        sh = pygame.Surface((btn_w, btn_h), pygame.SRCALPHA)

        pygame.draw.rect(
            sh,
            (0,0,0,100),
            (0,6,btn_w,btn_h),
            border_radius=18
        )

        screen.blit(sh, rect)

        # body
        color = (18,18,22)

        border = (
            (255,210,60)
            if hover else
            (60,60,70)
        )

        pygame.draw.rect(
            screen,
            color,
            rect,
            border_radius=18
        )

        # glow
        if hover:

            glow = pygame.Surface(
                (btn_w, btn_h),
                pygame.SRCALPHA
            )

            pygame.draw.rect(
                glow,
                (255,210,60,35),
                (0,0,btn_w,btn_h),
                border_radius=18
            )

            screen.blit(glow, rect)

        pygame.draw.rect(
            screen,
            border,
            rect,
            2,
            border_radius=18
        )

        txt = font_med.render(
            text,
            True,
            WHITE if not hover else (255,220,120)
        )

        screen.blit(
            txt,
            (
                rect.centerx - txt.get_width()//2,
                rect.centery - txt.get_height()//2
            )
        )

    pygame.display.flip()
# ══════════════════════════════════════════════════════
# ─── MENU HELPERS ────────────────────────────────────
# ══════════════════════════════════════════════════════

def draw_menu_bg(screen, tick):
    screen.fill((8, 8, 10))
    for x in range(0, SCREEN_WIDTH, 60):
        pygame.draw.line(screen, (24, 24, 28), (x, 0), (x, SCREEN_HEIGHT))
    for y in range(0, SCREEN_HEIGHT, 60):
        pygame.draw.line(screen, (24, 24, 28), (0, y), (SCREEN_WIDTH, y))
    for cx2, cy2 in [(0,0),(SCREEN_WIDTH,0),(0,SCREEN_HEIGHT),(SCREEN_WIDTH,SCREEN_HEIGHT)]:
        glow = pygame.Surface((360,360), pygame.SRCALPHA)
        pygame.draw.circle(glow, (80, 0, 0, 35), (180,180), 180)
        screen.blit(glow, (cx2-180, cy2-180))

def draw_btn(screen, font, text, rect, hover, danger=False):

    btn = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)

    # Shadow
    shadow = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)

    pygame.draw.rect(
        shadow,
        (0, 0, 0, 120),
        (0, 8, rect.w, rect.h),
        border_radius=20
    )

    screen.blit(shadow, rect)

    # Colors
    bg_color = (18, 18, 22)

    border_color = (
        (255, 210, 60)
        if hover else
        (60, 60, 70)
    )

    text_color = (
        (255, 220, 90)
        if hover else
        WHITE
    )

    # Main body
    pygame.draw.rect(
        btn,
        bg_color,
        (0, 0, rect.w, rect.h),
        border_radius=20
    )

    # Glow
    if hover:

        glow = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)

        pygame.draw.rect(
            glow,
            (255, 200, 40, 45),
            (0, 0, rect.w, rect.h),
            border_radius=20
        )

        btn.blit(glow, (0, 0))

    # Border
    pygame.draw.rect(
        btn,
        border_color,
        (0, 0, rect.w, rect.h),
        2,
        border_radius=20
    )

    # Shine
    pygame.draw.line(
        btn,
        (255,255,255,25),
        (16, 10),
        (rect.w - 16, 10),
        2
    )

    # Text
    txt = font.render(text, True, text_color)

    btn.blit(
        txt,
        (
            rect.w//2 - txt.get_width()//2,
            rect.h//2 - txt.get_height()//2
        )
    )

    screen.blit(btn, rect)

def draw_glow_text(screen, font, text, color, x, y):

    # Multiple glow layers
    for i in range(8):

        glow = font.render(text, True, color)

        glow.set_alpha(18-i)

        screen.blit(
            glow,
            (
                x - i//2,
                y - i//2
            )
        )

    # Main bright text
    txt = font.render(text, True, WHITE)

    screen.blit(txt, (x, y))

# ─── START MENU ─────────────────────────────────────
def show_start_menu(screen, clock, fonts, sel_level, sel_char, level_cfgs, char_names):
    font_big, font_med, font_ui, font_small = fonts
    tick = 0
    BW, BH = 250,46
    cx = SCREEN_WIDTH // 2
    btns = [
        ("Start Game",        "start",  False),
        ("Level Select",      "level",  False),
        ("Character Select",  "char",   False),
        ("Quit",              "quit",   True ),
    ]
    rects = [pygame.Rect(cx - BW//2, 230+ i*64, BW, BH) for i in range(len(btns))]

    while True:
        clock.tick(FPS)
        tick += 1
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(rects):
                    if rect.collidepoint(mx, my):
                        action = btns[i][1]
                        if action == 'quit':
                            pygame.quit(); sys.exit()
                        return action

        draw_menu_bg(screen, tick)

        title_text = "ZOMBIE SURVIVAL"

        title_surface = font_big.render(title_text, True, WHITE)

        title_x = cx - title_surface.get_width() // 2

        draw_glow_text(
            screen,
            font_big,
            title_text,
            (255, 40, 40),
                title_x,
                70
            )

        for i, (label, _, danger) in enumerate(btns):
            draw_btn(screen, font_med, label, rects[i], rects[i].collidepoint(mx,my), danger)

        info = font_small.render(
            f"Level: {level_cfgs[sel_level]['name']}    Character: {char_names[sel_char]}",
            True, (80, 85, 120))
        screen.blit(info, (cx - info.get_width()//2, SCREEN_HEIGHT - 40))

        pygame.display.flip()

# ─── LEVEL SELECT ────────────────────────────────────
def show_level_select(screen, clock, fonts, current, level_cfgs):
    font_big, font_med, font_ui, font_small = fonts
    sel = current
    tick = 0
    cx = SCREEN_WIDTH // 2
    BW, BH = 380, 64
    lv_keys  = list(level_cfgs.keys())
    # 2-column grid layout for 6 maps
    cols = 2; col_gap = 20; row_gap = 12
    total_w = cols * BW + (cols-1) * col_gap
    start_x = cx - total_w//2
    lv_rects = []
    for i, lk in enumerate(lv_keys):
        col = i % cols; row = i // cols
        rx = start_x + col * (BW + col_gap)
        ry = 140 + row * (BH + row_gap)
        lv_rects.append(pygame.Rect(rx, ry, BW, BH))
    conf_rect = pygame.Rect(cx-160, 530, 148, 46)
    back_rect = pygame.Rect(cx+12,  530, 148, 46)
    descs = {
        1: "Dark factory floor — perfect for beginners",
        2: "Camo concrete base — balanced combat",
        3: "Red dust & craters — relentless horde",
        4: "Sunny shore — tricky open terrain",
        5: "Frozen tundra — fast aggressive zombies",
        6: "Dense jungle — extreme survival challenge",
    }

    while True:
        clock.tick(FPS)
        tick += 1
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return current
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, r in enumerate(lv_rects):
                    if r.collidepoint(mx, my):
                        sel = lv_keys[i]
                if conf_rect.collidepoint(mx, my):
                    return sel
                if back_rect.collidepoint(mx, my):
                    return current

        draw_menu_bg(screen, tick)
        t = font_big.render("SELECT LEVEL", True, (255,210,60))
        screen.blit(t, (cx - t.get_width()//2, 55))

        for i, lk in enumerate(lv_keys):
            cfg = level_cfgs[lk]
            r   = lv_rects[i]
            is_sel = lk == sel
            hover  = r.collidepoint(mx, my)
            bg_c   = (28,34,58) if is_sel else (18,22,40)
            brd    = cfg['color'] if is_sel else ((50,58,90) if hover else (35,40,65))
            pygame.draw.rect(screen, bg_c, r, border_radius=10)
            pygame.draw.rect(screen, brd,  r, 3 if is_sel else 1, border_radius=10)
            tick_s = "✓ " if is_sel else "  "
            name_s = font_med.render(tick_s + cfg['name'], True, cfg['color'])
            desc_s = font_small.render(descs.get(lk, ""), True, (120,125,160))
            screen.blit(name_s, (r.x+14, r.y + 8))
            screen.blit(desc_s, (r.x+14, r.y + 38))

        draw_btn(screen, font_ui, "Confirm", conf_rect, conf_rect.collidepoint(mx,my))
        draw_btn(screen, font_ui, "Back",    back_rect, back_rect.collidepoint(mx,my))
        pygame.display.flip()

# ─── CHARACTER SELECT ────────────────────────────────
def show_char_select(screen, clock, fonts, current, char_imgs, char_names):
    font_big, font_med, font_ui, font_small = fonts
    sel  = current
    tick = 0
    cx   = SCREEN_WIDTH // 2
    CW, CH = 210, 270
    n = len(char_names)
    total_w = n*CW + (n-1)*30
    start_x = cx - total_w//2
    card_rects = [pygame.Rect(start_x + i*(CW+30), 150, CW, CH) for i in range(n)]
    conf_rect  = pygame.Rect(cx-160, 460, 148, 46)
    back_rect  = pygame.Rect(cx+12,  460, 148, 46)

    while True:
        clock.tick(FPS)
        tick += 1
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return current
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, r in enumerate(card_rects):
                    if r.collidepoint(mx, my):
                        sel = i
                if conf_rect.collidepoint(mx, my):
                    return sel
                if back_rect.collidepoint(mx, my):
                    return current

        draw_menu_bg(screen, tick)
        t = font_big.render("SELECT CHARACTER", True, (255,210,60))
        screen.blit(t, (cx - t.get_width()//2, 55))

        for i, r in enumerate(card_rects):
            is_sel = i == sel
            hover  = r.collidepoint(mx, my)
            bg_c = (18,18,22) if is_sel else (18,22,40)
            brd    = (255,210,60) if is_sel else ((50,58,90) if hover else (35,40,65))
            pygame.draw.rect(screen, bg_c, r, border_radius=12)
            pygame.draw.rect(screen, brd,  r, 3 if is_sel else 1, border_radius=12)
            big = pygame.transform.scale(char_imgs[i], (130,130))
            screen.blit(big, (r.x + CW//2 - 65, r.y + 18))
            ns = font_med.render(char_names[i], True, (0,210,130) if is_sel else WHITE)
            screen.blit(ns, (r.x + CW//2 - ns.get_width()//2, r.y + 160))
            if is_sel:
                ss = font_small.render("Selected", True,(255,210,60))
                screen.blit(ss, (r.x + CW//2 - ss.get_width()//2, r.y + 200))

        draw_btn(screen, font_ui, "Confirm", conf_rect, conf_rect.collidepoint(mx,my))
        draw_btn(screen, font_ui, "Back",    back_rect, back_rect.collidepoint(mx,my))
        pygame.display.flip()


# ══════════════════════════════════════════════════════
# ─── MAIN ────────────────────────────────────════════
# ══════════════════════════════════════════════════════
def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Zombie Survival")
    clock = pygame.time.Clock()

    font_big = pygame.font.Font("fonts/Orbitron-Bold.ttf", 62)

    font_med = pygame.font.Font("fonts/Rajdhani-SemiBold.ttf", 36)

    font_ui = pygame.font.Font("fonts/Rajdhani-Bold.ttf", 24)

    font_small = pygame.font.Font("fonts/Rajdhani-Regular.ttf", 18)
    fonts = (font_big, font_med, font_ui, font_small)

    level_cfgs = {

    1: {
        "name": "WAREHOUSE  [EASY]",
        "color": (120,220,120),
        "map_id": "warehouse",
        "bg_seed": 7,
        "speed_bonus": -0.2,
        "spawn": 110
    },

    2: {
        "name": "MILITARY  [MEDIUM]",
        "color": (255,210,60),
        "map_id": "military",
        "bg_seed": 13,
        "speed_bonus": 0.25,
        "spawn": 80
    },

    3: {
        "name": "MARS  [HARD]",
        "color": (255,70,70),
        "map_id": "mars",
        "bg_seed": 42,
        "speed_bonus": 0.7,
        "spawn": 55
    },

    4: {
        "name": "BEACH  [MEDIUM]",
        "color": (80, 200, 255),
        "map_id": "beach",
        "bg_seed": 77,
        "speed_bonus": 0.1,
        "spawn": 85
    },

    5: {
        "name": "ARCTIC  [HARD]",
        "color": (180, 230, 255),
        "map_id": "arctic",
        "bg_seed": 33,
        "speed_bonus": 0.6,
        "spawn": 60
    },

    6: {
        "name": "FOREST  [EXTREME]",
        "color": (60, 200, 80),
        "map_id": "forest",
        "bg_seed": 55,
        "speed_bonus": 1.0,
        "spawn": 45
    },
}

    char_files = ["assets/survivor1_gun.png", "assets/survivor1_stand.png"]
    char_names = ["Gunner", "Soldier"]
    char_imgs  = [load(f, 58, 58) for f in char_files]   
    zombie_img = load("assets/zoimbie1_stand.png", 58, 58)
    obs_rects = obstacle_rects()

    sel_level = 1
    sel_char  = 0

    def reset():
        cfg = level_cfgs[sel_level]
        bg  = make_background(cfg["map_id"], cfg["bg_seed"])
        p   = Player(char_imgs[sel_char])
        return (p,
                pygame.sprite.Group(),   # zombies
                pygame.sprite.Group(),   # bullets
                pygame.sprite.Group(),   # particles
                pygame.sprite.Group(),   # flashes
                pygame.sprite.Group(),   # powerups
                bg)

    player, zombies, bullets, particles, flashes, powerups, bg = reset()
    z_timer = 0; wave = 1; shake = 0
    powerup_timer = 0
    powerup_spawn_interval = 360
    active_effects  = []
    held_powerup    = None
    # ── New feature state ──
    boss            = None        # current BossZombie or None
    boss_spawned    = False       # has boss been spawned this wave?
    wave_kill_count = 0           # kills this wave (to trigger boss)
    wave_size       = BOSS_WAVE_SIZE  # kills needed before boss
    boss_banner     = None        # BossBanner instance or None
    life_notes      = []          # list of LifeNotification
    state = "menu"

    while True:
        clock.tick(FPS)

        # ══════════ MENU ══════════
        if state == "menu":
            action = show_start_menu(screen, clock, fonts,
                                     sel_level, sel_char, level_cfgs, char_names)
            if action == "start":
                player, zombies, bullets, particles, flashes, powerups, bg = reset()
                z_timer = 0; wave = 1; shake = 0
                powerup_timer = 0; active_effects = []; held_powerup = None
                boss = None; boss_spawned = False; wave_kill_count = 0
                wave_size = BOSS_WAVE_SIZE; boss_banner = None; life_notes = []
                state = "playing"
            elif action == "level":
                sel_level = show_level_select(screen, clock, fonts, sel_level, level_cfgs)
            elif action == "char":
                sel_char = show_char_select(screen, clock, fonts, sel_char, char_imgs, char_names)
            continue

        # ══════════ PLAYING ══════════
        if state == "playing":
            cfg = level_cfgs[sel_level]
            esc_pressed = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    esc_pressed = True
                if event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_1:
                        player.weapon = "PISTOL"

                    if event.key == pygame.K_2:
                        player.weapon = "SHOTGUN"

                    if event.key == pygame.K_3:
                         player.weapon = "SMG"

                    if event.key == pygame.K_4:
                        player.weapon = "SNIPER"

                    if event.key == pygame.K_5:
                        player.weapon = "FLAMETHROWER"

                    if event.key == pygame.K_f and held_powerup:
                        # ── USE the held power-up ──
                        mx2, my2 = pygame.mouse.get_pos()
                        px2, py2 = player.rect.center
                        pdef = POWERUP_DEFS[held_powerup]

                        if held_powerup == "GRENADE":
                            # explode at cursor
                            active_effects.append(
                                ExplosionEffect(mx2, my2, pdef["radius"], (255,160,30), 45))
                            for z in list(zombies):
                                if math.hypot(z.rect.centerx-mx2,
                                              z.rect.centery-my2) < pdef["radius"]:
                                    z.health -= pdef["damage"]
                                    for _ in range(10):
                                        particles.add(Particle(z.rect.centerx,
                                                               z.rect.centery, (255,120,30)))
                                    if z.health <= 0:
                                        z.kill(); player.score += 1

                        elif held_powerup == "NUKE":
                            # full screen wipe
                            active_effects.append(
                                ExplosionEffect(SCREEN_WIDTH//2, SCREEN_HEIGHT//2,
                                                700, (255, 220, 60), 70))
                            for z in list(zombies):
                                for _ in range(8):
                                    particles.add(Particle(z.rect.centerx,
                                                           z.rect.centery, (255,220,60)))
                                z.kill(); player.score += 1
                            # Also nuke the boss
                            if boss is not None:
                                boss.health -= 99
                                if boss.health <= 0:
                                    player.score += 8; wave_kill_count = 0
                                    boss_spawned = False; wave_size = max(6, BOSS_WAVE_SIZE - wave//3)
                                    boss = None

                        elif held_powerup == "ROCKET":
                            # homing to cursor — instant hit all in radius at cursor
                            active_effects.append(
                                ExplosionEffect(mx2, my2, pdef["radius"], (220,80,30), 40))
                            for z in list(zombies):
                                if math.hypot(z.rect.centerx-mx2,
                                              z.rect.centery-my2) < pdef["radius"]:
                                    z.health -= pdef["damage"]
                                    for _ in range(10):
                                        particles.add(Particle(z.rect.centerx,
                                                               z.rect.centery, (220,80,30)))
                                    if z.health <= 0:
                                        z.kill(); player.score += 1
                            if boss is not None and math.hypot(boss.rect.centerx-mx2,
                                                                boss.rect.centery-my2) < pdef["radius"]:
                                boss.on_hit(pdef["damage"] * 3)
                                if boss.health <= 0:
                                    player.score += 8; wave_kill_count = 0
                                    boss_spawned = False; wave_size = max(6, BOSS_WAVE_SIZE - wave//3)
                                    boss = None

                        elif held_powerup == "LASER":
                            active_effects.append(LaserBeam(px2, py2, mx2, my2))
                            dx2 = mx2 - px2; dy2 = my2 - py2
                            d2  = math.hypot(dx2, dy2) or 1
                            for z in list(zombies):
                                zx = z.rect.centerx - px2
                                zy = z.rect.centery - py2
                                cross = abs(zx * dy2 - zy * dx2) / d2
                                dot   = zx * dx2 + zy * dy2
                                if cross < 26 and dot > 0:
                                    z.health -= pdef["damage"]
                                    for _ in range(8):
                                        particles.add(Particle(z.rect.centerx,
                                                               z.rect.centery, (60,210,255)))
                                    if z.health <= 0:
                                        z.kill(); player.score += 1
                            # Laser also damages boss
                            if boss is not None:
                                bx3 = boss.rect.centerx - px2
                                by3 = boss.rect.centery - py2
                                cross3 = abs(bx3 * dy2 - by3 * dx2) / d2
                                dot3   = bx3 * dx2 + by3 * dy2
                                if cross3 < 50 and dot3 > 0:
                                    boss.on_hit(pdef["damage"] * 2)
                                    if boss.health <= 0:
                                        player.score += 8; wave_kill_count = 0
                                        boss_spawned = False; wave_size = max(6, BOSS_WAVE_SIZE - wave//3)
                                        boss = None

                        elif held_powerup == "AIRSTRIKE":
                            # 3 bombs on the 3 nearest zombies (or random spots)
                            targets = sorted(zombies,
                                             key=lambda z: math.hypot(
                                                 z.rect.centerx - px2,
                                                 z.rect.centery - py2))[:3]
                            if not targets:
                                targets_pos = [(random.randint(80, SCREEN_WIDTH-80),
                                                random.randint(100, SCREEN_HEIGHT-80))
                                               for _ in range(3)]
                            else:
                                targets_pos = [(z.rect.centerx, z.rect.centery)
                                               for z in targets]
                            for (tx2, ty2) in targets_pos:
                                active_effects.append(
                                    ExplosionEffect(tx2, ty2, pdef["radius"],
                                                    (200,180,80), 50))
                                for z in list(zombies):
                                    if math.hypot(z.rect.centerx-tx2,
                                                  z.rect.centery-ty2) < pdef["radius"]:
                                        z.health -= pdef["damage"]
                                        for _ in range(10):
                                            particles.add(Particle(z.rect.centerx,
                                                                   z.rect.centery,
                                                                   (200,180,80)))
                                        if z.health <= 0:
                                            z.kill(); player.score += 1

                        held_powerup = None
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if player.shoot_timer <= 0:

                        weapon = WEAPONS[player.weapon]

                        mx2, my2 = pygame.mouse.get_pos()

                        cx2, cy2 = player.rect.center

                        for _ in range(weapon["pellets"]):

                            bullets.add(
                                Bullet(
                                    cx2,
                                    cy2,
                                    mx2,
                                    my2,
                                    damage=weapon["damage"],
                                    speed=weapon["bullet_speed"],
                                    color=weapon["color"],
                                    spread=weapon["spread"],
                                    weapon_name=player.weapon
                                )
                            )

                        flashes.add(Flash(cx2, cy2, player.weapon))

                        player.shoot_timer = weapon["fire_delay"]

            if esc_pressed:
                state = "menu"
                continue

            wave = 1 + player.score // 5
            z_timer += 1

            # ── Only spawn regular zombies when boss is NOT active ──
            if boss is None:
                spawn_rate = max(cfg["spawn"] - wave * 3, 28)
                if z_timer >= spawn_rate:
                    z_timer = 0
                    boost = cfg["speed_bonus"] + wave * 0.05
                    for _ in range(min(1 + wave//2, 5)):
                        zombies.add(Zombie(zombie_img, boost))

            # ── Power-up spawn every 6 seconds ──
            powerup_timer += 1
            if powerup_timer >= powerup_spawn_interval:
                powerup_timer = 0
                kind = random.choice(list(POWERUP_DEFS.keys()))
                powerups.add(PowerUp(kind))

            # ── Player walks over powerup to collect ──
            if held_powerup is None:
                for pu in list(powerups):
                    if player.rect.colliderect(pu.rect):
                        held_powerup = pu.kind
                        pu.kill()
                        break

            player.update()
            bullets.update()
            particles.update()
            flashes.update()
            powerups.update()
            for eff in active_effects:
                eff.update()
            active_effects = [e for e in active_effects if not e.done]
            for z in zombies:
                z.update(player)
            if boss is not None:
                boss.update(player)

            # Bullets stop at obstacles
            for b in list(bullets):
                if any(b.rect.colliderect(r) for r in obs_rects):
                    for _ in range(4):
                        particles.add(Particle(b.rect.centerx, b.rect.centery, (200,200,170)))
                    b.kill()

            # Bullet hits zombie (regular zombies only — boss handled separately)
            hits = pygame.sprite.groupcollide(zombies, bullets, False, True)
            for z, _ in hits.items():
                if isinstance(z, BossZombie):
                    continue  # boss handled separately
                for b in hits[z]:
                     z.health -= b.damage
                for _ in range(8):
                    particles.add(Particle(z.rect.centerx, z.rect.centery))
                if z.health <= 0:
                    z.kill(); player.score += 1; wave_kill_count += 1
                    for _ in range(5):
                        particles.add(Particle(z.rect.centerx, z.rect.centery, YELLOW))

            # ── Bullets hit boss ──
            if boss is not None:
                for b in list(bullets):
                    if boss.rect.colliderect(b.rect):
                        boss.on_hit(b.damage)
                        b.kill()
                        for _ in range(12):
                            particles.add(Particle(boss.rect.centerx,
                                                   boss.rect.centery, (255, 100, 0)))
                        if boss.health <= 0:
                            # Boss defeated!
                            player.score += 8   # bonus kills for boss
                            wave_kill_count = 0
                            boss_spawned = False
                            wave_size = max(6, BOSS_WAVE_SIZE - wave//3)
                            for _ in range(30):
                                particles.add(Particle(boss.rect.centerx,
                                                       boss.rect.centery, (255, 220, 0)))
                            boss = None
                            break

            # ── Trigger boss when wave_kill_count reaches wave_size ──
            if (boss is None and not boss_spawned
                    and wave_kill_count >= wave_size
                    and len(zombies) == 0):
                boss_spawned = True
                boss = BossZombie(wave=wave, speed_bonus=cfg["speed_bonus"])
                # Note: boss is NOT added to zombies group — handled separately
                boss_banner = BossBanner()

            # ── Extra life system ──
            # Check kill milestones
            if player._next_life_idx < len(LIFE_MILESTONES):
                milestone = LIFE_MILESTONES[player._next_life_idx]
                if player.score >= milestone and player.lives < MAX_LIVES:
                    player.lives += 1
                    player._next_life_idx += 1
                    life_notes.append(LifeNotification(
                        player.rect.centerx, player.rect.centery - 40))
                elif player.score >= milestone:
                    player._next_life_idx += 1  # skip milestone if already max lives

            # Zombie hits player
            if player.hurt_timer == 0:
                for z in list(zombies):
                    if z.rect.colliderect(player.rect):
                        player.health    -= 10
                        player.hurt_timer = 50
                        shake             = 12
                        for _ in range(12):
                            particles.add(Particle(player.rect.centerx, player.rect.centery))
                        break
                # Boss hits player — deals more damage
                if boss is not None and boss.rect.colliderect(player.rect):
                    player.health    -= 20
                    player.hurt_timer = 50
                    shake             = 18
                    for _ in range(18):
                        particles.add(Particle(player.rect.centerx,
                                               player.rect.centery, (255, 60, 0)))

            if player.health <= 0:
                if player.lives > 0:
                    # Use an extra life — respawn with full health + brief invincibility
                    player.lives -= 1
                    player.health = MAX_HEALTH
                    player.hurt_timer = 120   # 2s invincibility after respawn
                    shake = 20
                    # Flash respawn particles
                    for _ in range(25):
                        particles.add(Particle(player.rect.centerx,
                                               player.rect.centery, (80, 255, 80)))
                    life_notes.append(LifeNotification(
                        player.rect.centerx, player.rect.centery - 60))
                else:
                    state = "dead"

            ox = oy = 0
            if shake > 0:
                ox = random.randint(-6,6); oy = random.randint(-6,6); shake -= 1

            screen.blit(bg, (ox, oy))
            draw_obstacles(screen)
            powerups.draw(screen)
            for eff in active_effects:
                eff.draw(screen)
            particles.draw(screen)
            zombies.draw(screen)
            # Draw boss with healthbar
            if boss is not None:
                screen.blit(boss.image, boss.rect)
                boss.draw_healthbar(screen)
            bullets.draw(screen)
            flashes.draw(screen)

            if player.hurt_timer > 0 and player.hurt_timer % 6 < 3:
                tint = player.image.copy()
                tint.fill((255,60,60,120), special_flags=pygame.BLEND_RGBA_ADD)
                screen.blit(tint, player.rect)
            else:
                screen.blit(player.image, player.rect)

            draw_hud(screen, player, zombies, wave,
                     font_ui, font_small, cfg["name"], cfg["color"],
                     held_powerup=held_powerup, boss=boss)

            # Life notifications
            for note in list(life_notes):
                note.update()
                note.draw(screen, font_med)
                if note.done: life_notes.remove(note)

            # Boss banner
            if boss_banner is not None:
                boss_banner.update()
                boss_banner.draw(screen, font_big, font_med)
                if boss_banner.done: boss_banner = None

            pygame.display.flip()
            continue

        # ══════════ DEAD ══════════
        if state == "dead":
            game_over_screen(screen, bg, player.score, font_big, font_med)
            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

    # ==========================================
    # MOUSE CLICK BUTTONS
    # ==========================================

                if event.type == pygame.MOUSEBUTTONDOWN:

                    mx, my = pygame.mouse.get_pos()

                    panel_w = 520
                    panel_h = 440

                    panel_x = SCREEN_WIDTH//2 - panel_w//2
                    panel_y = SCREEN_HEIGHT//2 - panel_h//2

                    btn_w = 300
                    btn_h = 46

                    btn_x = SCREEN_WIDTH//2 - btn_w//2

                    restart_rect = pygame.Rect(
                        btn_x,
                        panel_y + 210,
                        btn_w,
                        btn_h
                    )

                    menu_rect = pygame.Rect(
                        btn_x,
                        panel_y + 280,
                        btn_w,
                        btn_h
                    )

                    quit_rect = pygame.Rect(
                        btn_x,
                        panel_y + 350,
                        btn_w,
                        btn_h
                    )

        # RESTART
                    if restart_rect.collidepoint(mx, my):

                        player, zombies, bullets, particles, flashes, powerups, bg = reset()

                        z_timer = 0
                        wave = 1
                        shake = 0
                        powerup_timer = 0; active_effects = []; held_powerup = None
                        boss = None; boss_spawned = False; wave_kill_count = 0
                        wave_size = BOSS_WAVE_SIZE; boss_banner = None; life_notes = []

                        state = "playing"

                    # MENU
                    if menu_rect.collidepoint(mx, my):

                        state = "menu"

                    # QUIT
                    if quit_rect.collidepoint(mx, my):

                        pygame.quit()
                        sys.exit()

    # ==========================================
    # KEYBOARD CONTROLS
    # ==========================================

                if event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_r:

                        player, zombies, bullets, particles, flashes, powerups, bg = reset()

                        z_timer = 0
                        wave = 1
                        shake = 0
                        powerup_timer = 0; active_effects = []; held_powerup = None
                        boss = None; boss_spawned = False; wave_kill_count = 0
                        wave_size = BOSS_WAVE_SIZE; boss_banner = None; life_notes = []

                        state = "playing"

                    if event.key == pygame.K_m:
                        state = "menu"

                    if event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()

main()