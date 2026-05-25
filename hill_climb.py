"""
Hill Climb Racing - A 2D Physics Driving Game (Enhanced Edition)
================================================================
A Pygame-based clone of Hill Climb Racing with full menu system,
vehicle selection, and level selection.

Controls:
  Right Arrow / D  → Accelerate
  Left Arrow  / A  → Brake / Reverse
  Mouse              → Navigate menus
  ESC                → Back / Quit

Install:  pip install pygame
Run:      python hill_climb.py
"""

import pygame
import math
import random
import sys
import struct
import io

# ─── Constants ──────────────────────────────────────────────────────────────────

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
FPS = 60

# ── Colors ──
WHITE       = (255, 255, 255)
BLACK       = (0, 0, 0)
SKY_BLUE    = (135, 206, 235)
GROUND_BROWN = (139, 119, 101)
GROUND_DARK = (100, 80, 60)
GREEN       = (60, 180, 60)
DARK_GREEN  = (40, 120, 40)
RED         = (220, 50, 50)
YELLOW      = (255, 215, 0)
ORANGE      = (255, 140, 0)
GRAY        = (100, 100, 100)
DARK_GRAY   = (60, 60, 60)
LIGHT_GRAY  = (180, 180, 180)
FUEL_GREEN  = (0, 200, 80)
FUEL_RED    = (200, 0, 0)
COIN_GOLD   = (255, 200, 0)

# Menu palette – modern flat colors
MENU_BG         = (30, 30, 46)
MENU_BG_LIGHT   = (45, 45, 65)
ACCENT_BLUE     = (80, 140, 240)
ACCENT_HOVER    = (110, 170, 255)
ACCENT_ORANGE   = (240, 150, 50)
ACCENT_GREEN    = (60, 200, 100)
ACCENT_RED      = (220, 60, 60)
CARD_BG         = (50, 50, 72)
CARD_SELECTED   = (70, 70, 110)
CARD_BORDER     = (100, 100, 150)
STAR_GOLD       = (255, 200, 50)
STAR_GRAY       = (80, 80, 100)

# Terrain generation
TERRAIN_SEGMENT_WIDTH = 4
TERRAIN_BASE_HEIGHT   = 400

# Fuel
MAX_FUEL             = 100.0
FUEL_PICKUP_AMOUNT   = 25.0
FUEL_PICKUP_INTERVAL = 800
COIN_INTERVAL        = 400
COIN_VALUE           = 50

# Car dimensions  (base – vehicles override some)
BASE_CAR_WIDTH    = 70
BASE_CAR_HEIGHT   = 30
BASE_WHEEL_RADIUS = 12
WHEEL_OFFSET_X    = 22
WHEEL_OFFSET_Y    = 15

# Physics defaults
GRAVITY        = 0.4
ROTATION_SPEED = 0.08


# ═══════════════════════════════════════════════════════════════════════════════
# SOUND MANAGER  – generates all sounds programmatically (no files needed)
# ═══════════════════════════════════════════════════════════════════════════════

class SoundManager:
    """Generates and manages all game audio."""

    def __init__(self):
        pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
        print("Generating sounds …")

        self.sounds = {
            'engine':     self._engine(),
            'crash':      self._crash(),
            'coin':       self._coin(),
            'fuel':       self._fuel(),
            'music':      self._music(),
            'menu_music': self._menu_music(),
            'click':      self._click(),
            'select':     self._select(),
            'transition': self._transition(),
            'landing':    self._landing(),
        }
        # Volumes
        self.sounds['engine'].set_volume(0.15)
        self.sounds['crash'].set_volume(0.40)
        self.sounds['music'].set_volume(0.08)
        self.sounds['menu_music'].set_volume(0.06)
        self.sounds['click'].set_volume(0.25)
        self.sounds['select'].set_volume(0.20)
        self.sounds['transition'].set_volume(0.18)
        self.sounds['landing'].set_volume(0.30)

        # Channels
        self.music_channel  = pygame.mixer.Channel(1)
        self.engine_channel = pygame.mixer.Channel(2)
        self.sfx_channel    = pygame.mixer.Channel(3)

        print("Sounds ready!")

    # ── helpers ──────────────────────────────────────────────────────────────

    @staticmethod
    def _buf_to_sound(buf):
        buf.seek(0)
        return pygame.mixer.Sound(buffer=buf.read())

    def play(self, name):
        snd = self.sounds.get(name)
        if snd:
            snd.play()

    def play_music(self, name):
        """Loop a music track on the music channel."""
        snd = self.sounds.get(name)
        if snd and not self.music_channel.get_busy():
            self.music_channel.play(snd, -1)

    def stop_music(self):
        self.music_channel.stop()

    def start_engine(self):
        if not self.engine_channel.get_busy():
            self.engine_channel.play(self.sounds['engine'], -1)

    def stop_engine(self):
        if self.engine_channel.get_busy():
            self.engine_channel.stop()

    # ── generators ───────────────────────────────────────────────────────────

    def _engine(self):
        sr, ms = 44100, 500
        n = int(sr * ms / 1000); buf = io.BytesIO(); vol = 0.12
        for i in range(n):
            t = i / sr
            v = (0.5*math.sin(2*math.pi*80*t) + 0.3*math.sin(2*math.pi*120*t)
                 + 0.2*math.sin(2*math.pi*160*t + math.sin(2*math.pi*5*t))) * vol
            buf.write(struct.pack('<h', max(-32767, min(32767, int(v*32767)))))
        return self._buf_to_sound(buf)

    def _crash(self):
        sr, ms = 44100, 600
        n = int(sr * ms / 1000); buf = io.BytesIO(); vol = 0.35
        for i in range(n):
            t = i / sr; d = max(0, 1 - t/(ms/1000))
            v = vol*d*(random.random()*2-1) + 0.3*vol*d*math.sin(2*math.pi*60*t)
            buf.write(struct.pack('<h', max(-32767, min(32767, int(v*32767)))))
        return self._buf_to_sound(buf)

    def _coin(self):
        sr, ms = 44100, 150
        n = int(sr * ms / 1000); buf = io.BytesIO(); vol = 0.2
        for i in range(n):
            t = i / sr; d = max(0, 1 - t/(ms/1000))
            v = vol*d*math.sin(2*math.pi*1200*t) + 0.5*vol*d*math.sin(2*math.pi*1800*t)
            buf.write(struct.pack('<h', max(-32767, min(32767, int(v*32767)))))
        return self._buf_to_sound(buf)

    def _fuel(self):
        sr, ms = 44100, 250
        n = int(sr * ms / 1000); buf = io.BytesIO(); vol = 0.18
        for i in range(n):
            t = i / sr; f = 400 + 800*(t/(ms/1000)); d = max(0, 1 - t/(ms/1000))
            v = vol*d*math.sin(2*math.pi*f*t)
            buf.write(struct.pack('<h', max(-32767, min(32767, int(v*32767)))))
        return self._buf_to_sound(buf)

    def _music(self):
        sr, ms = 44100, 4000
        n = int(sr * ms / 1000); buf = io.BytesIO(); vol = 0.06
        notes = [262,294,330,349,330,294,262,247]; nd = n // len(notes)
        for i in range(n):
            t = i / sr; freq = notes[min(i//nd, len(notes)-1)]
            v = (0.4*math.sin(2*math.pi*freq*t) + 0.3*math.sin(2*math.pi*(freq/2)*t)
                 + 0.2*math.sin(2*math.pi*freq*2*t)*max(0,1-(i%nd)/nd)) * vol
            buf.write(struct.pack('<h', max(-32767, min(32767, int(v*32767)))))
        return self._buf_to_sound(buf)

    def _menu_music(self):
        sr, ms = 44100, 6000
        n = int(sr * ms / 1000); buf = io.BytesIO(); vol = 0.05
        notes = [196, 220, 247, 262, 294, 330, 294, 262, 247, 220, 196, 175]
        nd = n // len(notes)
        for i in range(n):
            t = i / sr; freq = notes[min(i//nd, len(notes)-1)]
            env = max(0, 1 - (i % nd) / nd * 0.5)
            v = (0.5*math.sin(2*math.pi*freq*t)*env
                 + 0.3*math.sin(2*math.pi*(freq/2)*t)
                 + 0.15*math.sin(2*math.pi*freq*1.5*t)*env) * vol
            buf.write(struct.pack('<h', max(-32767, min(32767, int(v*32767)))))
        return self._buf_to_sound(buf)

    def _click(self):
        sr, ms = 44100, 60
        n = int(sr * ms / 1000); buf = io.BytesIO(); vol = 0.25
        for i in range(n):
            t = i / sr; d = max(0, 1 - t/(ms/1000))
            v = vol*d*math.sin(2*math.pi*800*t)
            buf.write(struct.pack('<h', max(-32767, min(32767, int(v*32767)))))
        return self._buf_to_sound(buf)

    def _select(self):
        sr, ms = 44100, 180
        n = int(sr * ms / 1000); buf = io.BytesIO(); vol = 0.2
        for i in range(n):
            t = i / sr; f = 600 + 600*(t/(ms/1000)); d = max(0, 1 - t/(ms/1000))
            v = vol*d*(math.sin(2*math.pi*f*t) + 0.4*math.sin(2*math.pi*f*2*t))
            buf.write(struct.pack('<h', max(-32767, min(32767, int(v*32767)))))
        return self._buf_to_sound(buf)

    def _transition(self):
        sr, ms = 44100, 300
        n = int(sr * ms / 1000); buf = io.BytesIO(); vol = 0.15
        for i in range(n):
            t = i / sr; f = 300 + 400*(t/(ms/1000)); d = max(0, 1 - t/(ms/1000))
            v = vol*d*math.sin(2*math.pi*f*t)
            buf.write(struct.pack('<h', max(-32767, min(32767, int(v*32767)))))
        return self._buf_to_sound(buf)

    def _landing(self):
        """Generate a heavy thud for hard landings."""
        sr, ms = 44100, 300
        n = int(sr * ms / 1000); buf = io.BytesIO(); vol = 0.30
        for i in range(n):
            t = i / sr; d = max(0, 1 - t/(ms/1000))
            v = (vol*d*d*math.sin(2*math.pi*50*t)
                 + 0.3*vol*d*(random.random()*2-1)
                 + 0.2*vol*d*math.sin(2*math.pi*30*t))
            buf.write(struct.pack('<h', max(-32767, min(32767, int(v*32767)))))
        return self._buf_to_sound(buf)


# ═══════════════════════════════════════════════════════════════════════════════
# VEHICLE  – defines vehicle types with distinct physics
# ═══════════════════════════════════════════════════════════════════════════════

class Vehicle:
    """Stores the stats and visual info for one vehicle type."""

    # Pre-defined vehicles  (name, color, stats dict)
    VEHICLES = [
        {
            'name': 'Bike',
            'description': 'Fast but unstable',
            'color': (230, 180, 30),
            'body_color': (230, 180, 30),
            'cabin_color': (200, 150, 20),
            'max_speed': 10.0,
            'acceleration': 0.35,
            'brake_force': 0.25,
            'stability': 0.6,
            'fuel_consumption': 0.04,
            'car_width': 55,
            'car_height': 22,
            'wheel_radius': 13,
            'wheel_offset_x': 20,
            'wheel_offset_y': 14,
            'friction': 0.015,
            'flip_threshold': 2.2,
            # ── New physics properties ──
            'air_torque': 0.008,              # high air control
            'angular_damping': 0.90,          # spins freely
            'mass': 0.8,                      # light
            'suspension_stiffness': 0.35,
            'suspension_damping': 0.5,
        },
        {
            'name': 'Jeep',
            'description': 'Balanced all-rounder',
            'color': RED,
            'body_color': RED,
            'cabin_color': (70, 130, 180),
            'max_speed': 8.0,
            'acceleration': 0.25,
            'brake_force': 0.30,
            'stability': 1.0,
            'fuel_consumption': 0.03,
            'car_width': 70,
            'car_height': 30,
            'wheel_radius': 12,
            'wheel_offset_x': 22,
            'wheel_offset_y': 15,
            'friction': 0.02,
            'flip_threshold': 2.6,
            # ── New physics properties ──
            'air_torque': 0.005,              # moderate air control
            'angular_damping': 0.92,          # balanced damping
            'mass': 1.0,                      # standard
            'suspension_stiffness': 0.40,
            'suspension_damping': 0.6,
        },
        {
            'name': 'Monster Truck',
            'description': 'Slow but very stable',
            'color': (50, 180, 50),
            'body_color': (50, 180, 50),
            'cabin_color': (30, 120, 30),
            'max_speed': 6.0,
            'acceleration': 0.18,
            'brake_force': 0.35,
            'stability': 1.5,
            'fuel_consumption': 0.05,
            'car_width': 85,
            'car_height': 36,
            'wheel_radius': 18,
            'wheel_offset_x': 28,
            'wheel_offset_y': 20,
            'friction': 0.025,
            'flip_threshold': 2.9,
            # ── New physics properties ──
            'air_torque': 0.003,              # sluggish air control
            'angular_damping': 0.95,          # very stable, damps quickly
            'mass': 1.4,                      # heavy
            'suspension_stiffness': 0.50,
            'suspension_damping': 0.7,
        },
    ]

    def __init__(self, index=1):
        """Create a Vehicle from the preset list by index."""
        data = self.VEHICLES[index]
        for k, v in data.items():
            setattr(self, k, v)
        self.index = index

    @classmethod
    def count(cls):
        return len(cls.VEHICLES)

    @classmethod
    def get_data(cls, index):
        return cls.VEHICLES[index]


# ═══════════════════════════════════════════════════════════════════════════════
# LEVEL  – defines difficulty presets for terrain generation
# ═══════════════════════════════════════════════════════════════════════════════

class Level:
    """Stores terrain generation parameters for one level."""

    LEVELS = [
        {
            'name': 'Countryside',
            'description': 'Gentle rolling hills',
            'difficulty': 1,       # 1-3 star rating
            'min_hill': 20,
            'max_hill': 80,
            'freq_lo': 0.001,
            'freq_hi': 0.003,
            'wave_count': 4,
            'difficulty_scale_rate': 0.00001,
            'ground_color': (120, 140, 85),
            'ground_dark': (90, 110, 60),
            'grass_color': (80, 200, 80),
            'sky_color': (150, 210, 240),
            'mountain_color': (120, 160, 110),
        },
        {
            'name': 'Desert',
            'description': 'Steeper sandy dunes',
            'difficulty': 2,
            'min_hill': 40,
            'max_hill': 150,
            'freq_lo': 0.001,
            'freq_hi': 0.005,
            'wave_count': 5,
            'difficulty_scale_rate': 0.00002,
            'ground_color': (180, 155, 110),
            'ground_dark': (150, 125, 80),
            'grass_color': (200, 180, 100),
            'sky_color': (200, 180, 140),
            'mountain_color': (170, 145, 100),
        },
        {
            'name': 'Mountains',
            'description': 'Aggressive slopes & gaps',
            'difficulty': 3,
            'min_hill': 80,
            'max_hill': 220,
            'freq_lo': 0.002,
            'freq_hi': 0.007,
            'wave_count': 6,
            'difficulty_scale_rate': 0.00004,
            'ground_color': (100, 95, 90),
            'ground_dark': (70, 65, 60),
            'grass_color': (60, 130, 60),
            'sky_color': (120, 160, 200),
            'mountain_color': (90, 100, 120),
        },
    ]

    def __init__(self, index=0):
        data = self.LEVELS[index]
        for k, v in data.items():
            setattr(self, k, v)
        self.index = index

    @classmethod
    def count(cls):
        return len(cls.LEVELS)

    @classmethod
    def get_data(cls, index):
        return cls.LEVELS[index]


# ═══════════════════════════════════════════════════════════════════════════════
# TERRAIN  – procedural, level-aware terrain generation
# ═══════════════════════════════════════════════════════════════════════════════

class Terrain:
    """Generates and manages procedural hilly terrain based on a Level."""

    def __init__(self, level: Level):
        self.level = level
        self.points = []
        self.segment_width = TERRAIN_SEGMENT_WIDTH
        self.generated_x = 0

        # Random wave parameters sized by level
        self.waves = []
        for _ in range(level.wave_count):
            self.waves.append({
                'amplitude': random.uniform(level.min_hill, level.max_hill),
                'frequency': random.uniform(level.freq_lo, level.freq_hi),
                'phase': random.uniform(0, 2 * math.pi),
            })

        self._generate_to(SCREEN_WIDTH * 3)

        self.fuel_pickups = []
        self.coins = []
        self._place_collectibles(0, SCREEN_WIDTH * 3)

    # ── height calculation ───────────────────────────────────────────────────

    def _height_at_x(self, x):
        scale = 1.0 + x * self.level.difficulty_scale_rate
        y = TERRAIN_BASE_HEIGHT
        for w in self.waves:
            amp = w['amplitude'] * min(scale, 3.0)
            y += amp * math.sin(w['frequency'] * x + w['phase'])
        return y

    def _generate_to(self, target_x):
        while self.generated_x <= target_x:
            self.points.append((self.generated_x, self._height_at_x(self.generated_x)))
            self.generated_x += self.segment_width

    # ── collectibles ─────────────────────────────────────────────────────────

    def _place_collectibles(self, from_x, to_x):
        start = max(FUEL_PICKUP_INTERVAL, from_x)
        fx = start - (start % FUEL_PICKUP_INTERVAL) + FUEL_PICKUP_INTERVAL
        while fx < to_x:
            self.fuel_pickups.append({'x': fx + random.randint(-100, 100),
                                      'collected': False})
            fx += FUEL_PICKUP_INTERVAL

        start = max(COIN_INTERVAL, from_x)
        cx = start - (start % COIN_INTERVAL) + COIN_INTERVAL
        while cx < to_x:
            self.coins.append({'x': cx + random.randint(-80, 80),
                               'collected': False})
            cx += COIN_INTERVAL

    def ensure_generated(self, camera_x):
        needed = camera_x + SCREEN_WIDTH * 2
        if needed > self.generated_x:
            old = self.generated_x
            self._generate_to(needed + SCREEN_WIDTH)
            self._place_collectibles(old, needed + SCREEN_WIDTH)

    # ── queries ──────────────────────────────────────────────────────────────

    def get_height(self, x):
        if x <= 0:
            return self.points[0][1] if self.points else TERRAIN_BASE_HEIGHT
        idx = int(x / self.segment_width)
        if idx >= len(self.points) - 1:
            return self.points[-1][1]
        x1, y1 = self.points[idx]
        x2, y2 = self.points[idx + 1]
        t = (x - x1) / max(1, x2 - x1)
        return y1 + (y2 - y1) * t

    def get_slope_angle(self, x):
        dx = self.segment_width * 2
        return math.atan2(self.get_height(x + dx) - self.get_height(x - dx), dx * 2)

    # ── drawing ──────────────────────────────────────────────────────────────

    def draw(self, surface, camera_x, camera_y):
        lv = self.level
        start_x = max(0, int(camera_x) - 50)
        end_x = int(camera_x) + SCREEN_WIDTH + 50

        pts = []
        for x in range(start_x, end_x, self.segment_width):
            pts.append((x - camera_x, self.get_height(x) - camera_y))
        if len(pts) < 2:
            return

        # Ground fill
        poly = list(pts) + [(pts[-1][0], SCREEN_HEIGHT+100),
                             (pts[0][0], SCREEN_HEIGHT+100)]
        pygame.draw.polygon(surface, lv.ground_dark, poly)

        # Top layer
        top = list(pts) + [(px, py+40) for px, py in reversed(pts)]
        if len(top) >= 3:
            pygame.draw.polygon(surface, lv.ground_color, top)

        # Grass line
        for i in range(len(pts)-1):
            pygame.draw.line(surface, lv.grass_color, pts[i], pts[i+1], 4)

        # Fuel pickups
        f_small = pygame.font.SysFont('Arial', 12, bold=True)
        for fp in self.fuel_pickups:
            if fp['collected']:
                continue
            fx = fp['x']
            if start_x-50 < fx < end_x+50:
                sx = fx - camera_x
                sy = self.get_height(fx) - camera_y - 30
                pygame.draw.rect(surface, RED, (sx-10, sy-10, 20, 20), border_radius=3)
                pygame.draw.rect(surface, ORANGE, (sx-7, sy-7, 14, 14), border_radius=2)
                pygame.draw.rect(surface, DARK_GRAY, (sx-3, sy-15, 6, 7))
                surface.blit(f_small.render("F", True, WHITE), (sx-4, sy-8))

        # Coins
        c_small = pygame.font.SysFont('Arial', 11, bold=True)
        for coin in self.coins:
            if coin['collected']:
                continue
            cx = coin['x']
            if start_x-50 < cx < end_x+50:
                sx = cx - camera_x
                sy = self.get_height(cx) - camera_y - 35
                pygame.draw.circle(surface, COIN_GOLD, (int(sx), int(sy)), 10)
                pygame.draw.circle(surface, YELLOW, (int(sx), int(sy)), 10, 2)
                pygame.draw.circle(surface, ORANGE, (int(sx), int(sy)), 7)
                surface.blit(c_small.render("$", True, YELLOW), (sx-4, sy-7))


# ═══════════════════════════════════════════════════════════════════════════════
# CAR  – player car with vehicle-specific physics
# ═══════════════════════════════════════════════════════════════════════════════

class Car:
    """
    Player car with two-wheel rigid-body physics.

    Physics Model:
    - Car body has position (x, y), velocity (vx, vy), angle, and angular_velocity.
    - Two wheels (front & rear) are positioned relative to the body center.
    - Each wheel independently detects ground contact.
    - Ground contact produces normal forces that:
        (a) prevent terrain penetration
        (b) create torque that rotates the car body naturally
        (c) apply friction along the terrain surface
    - When airborne the player can apply torque for mid-air rotation.
    - Flip detection uses a timer — the car must stay upside-down on the ground
      for a full duration before Game Over is confirmed, giving recovery time.
    """

    def __init__(self, terrain: Terrain, vehicle: Vehicle):
        self.terrain = terrain
        self.v = vehicle

        # ── Position & velocity ──
        self.x = 100.0
        self.y = terrain.get_height(100) - 30
        self.velocity_x = 0.0
        self.velocity_y = 0.0

        # ── Rotation (rigid-body angular state) ──
        self.angle = 0.0            # body rotation (radians, 0 = upright)
        self.angular_vel = 0.0      # angular velocity (radians/frame)

        # ── Per-wheel state (suspension compression, grounded flag) ──
        self.front_wheel = {'on_ground': True, 'susp': 0.0, 'susp_vel': 0.0}
        self.rear_wheel  = {'on_ground': True, 'susp': 0.0, 'susp_vel': 0.0}

        # ── General state ──
        self.on_ground = True       # True if ANY wheel touches ground
        self.both_grounded = True   # True if BOTH wheels touch ground
        self.flipped = False
        self.fuel = MAX_FUEL
        self.is_accelerating = False

        # ── Flip detection timer ──
        self.flip_timer = 0         # frames spent upside-down on ground
        self.flip_timer_limit = 60  # ~1 second before confirmed flip

        # ── Landing impact (read by GameStateManager for screen shake) ──
        self.landing_impact = 0.0
        self.was_airborne = False
        self.air_time = 0           # frames spent airborne

        # ── Visuals ──
        self.wheel_spin = 0.0
        self.particles = []         # exhaust smoke
        self.dust_particles = []    # landing dust burst

    # ── World position of a wheel ────────────────────────────────────────────

    def _wheel_world_pos(self, side):
        """Get world (x, y) of a wheel. side: -1 = rear, +1 = front."""
        local_x = side * self.v.wheel_offset_x
        local_y = self.v.wheel_offset_y
        cos_a = math.cos(self.angle)
        sin_a = math.sin(self.angle)
        wx = local_x * cos_a - local_y * sin_a + self.x
        wy = local_x * sin_a + local_y * cos_a + self.y
        return wx, wy

    # ══════════════════════════════════════════════════════════════════════════
    # MAIN PHYSICS UPDATE  (called once per frame)
    # ══════════════════════════════════════════════════════════════════════════

    def update(self, keys):

        # --- Post-flip: let the car tumble for visual effect, but no input ---
        if self.flipped:
            self.velocity_y += GRAVITY * self.v.mass
            self.x += self.velocity_x * 0.3
            self.y += self.velocity_y
            self.angle += self.angular_vel
            self.angular_vel *= 0.98
            self._update_particles()
            return

        # ═══════════════ STEP 1: PLAYER INPUT ═══════════════

        drive_force = 0.0
        self.is_accelerating = False

        if self.fuel > 0:
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                drive_force = self.v.acceleration
                self.is_accelerating = True
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                drive_force = -self.v.brake_force
                self.is_accelerating = True

        if self.is_accelerating:
            self.fuel = max(0, self.fuel - self.v.fuel_consumption)

        # ═══════════════ STEP 2: FORCES ═══════════════

        # Drive force applied along the car's forward axis
        cos_a = math.cos(self.angle)
        sin_a = math.sin(self.angle)
        self.velocity_x += drive_force * cos_a
        self.velocity_y += drive_force * sin_a

        # Gravity (scaled by vehicle mass)
        self.velocity_y += GRAVITY * self.v.mass

        # Ground friction (only when grounded)
        if self.on_ground:
            self.velocity_x *= (1 - self.v.friction)

        # Speed cap
        speed = math.hypot(self.velocity_x, self.velocity_y)
        if speed > self.v.max_speed:
            s = self.v.max_speed / speed
            self.velocity_x *= s
            self.velocity_y *= s

        # ═══════════════ STEP 3: INTEGRATE POSITION ═══════════════

        self.x += self.velocity_x
        self.y += self.velocity_y
        self.angle += self.angular_vel

        # ═══════════════ STEP 4: PER-WHEEL TERRAIN COLLISION ═══════════════
        #
        # For each wheel we:
        #   a) Detect penetration into terrain
        #   b) Push the body up (spring force) to resolve overlap
        #   c) Compute TORQUE on the body from the contact point offset
        #      — this is what makes the car tilt / rotate on slopes naturally
        #   d) Apply slope-parallel friction
        #   e) Bounce / kill vertical velocity on landing

        self.landing_impact = 0.0
        any_grounded = False
        both_grounded = True

        for side, wheel in [(-1, self.rear_wheel), (1, self.front_wheel)]:
            wx, wy = self._wheel_world_pos(side)
            terrain_y = self.terrain.get_height(wx)
            wheel_bottom = wy + self.v.wheel_radius
            penetration = wheel_bottom - terrain_y   # >0 means underground

            if penetration > 0:
                # ── This wheel is touching the ground ──
                wheel['on_ground'] = True
                any_grounded = True

                # (a) Spring correction — push body UP proportional to penetration
                correction = penetration * self.v.suspension_stiffness
                correction = min(correction, 15)  # clamp extreme values
                correction -= wheel['susp_vel'] * self.v.suspension_damping * 0.3

                # Linear push (move whole body upward)
                self.y -= correction * 0.7

                # (b) TORQUE from contact — the key to realistic tilting!
                # A vertical push applied at the wheel's attach point creates
                # torque = lever_arm × force.  The lever arm is the signed
                # horizontal distance from the body center to the wheel.
                lever_arm = side * self.v.wheel_offset_x
                torque = -lever_arm * correction * 0.0004 / max(self.v.stability, 0.3)
                self.angular_vel += torque

                # (c) Kill / bounce vertical velocity on landing
                if self.velocity_y > 0:
                    if self.was_airborne and self.velocity_y > 3:
                        self.landing_impact = max(self.landing_impact,
                                                  self.velocity_y * 0.4)
                        self._emit_dust(wx, terrain_y)
                    self.velocity_y *= -0.15   # small bounce
                    if abs(self.velocity_y) < 0.5:
                        self.velocity_y = 0

                # (d) Slope gravity — pulls car downhill along terrain surface
                slope = self.terrain.get_slope_angle(wx)
                self.velocity_x += GRAVITY * math.sin(slope) * 0.5

                # Update per-wheel suspension visuals
                wheel['susp_vel'] = -correction * 0.3
                wheel['susp'] = penetration
            else:
                # Wheel is airborne
                wheel['on_ground'] = False
                both_grounded = False
                wheel['susp'] *= 0.9
                wheel['susp_vel'] *= 0.9

        self.on_ground = any_grounded
        self.both_grounded = both_grounded

        # ═══════════════ STEP 5: ANGULAR PHYSICS ═══════════════

        if self.on_ground:
            # Gentle alignment spring — nudges angle toward terrain slope
            # (the main rotation comes from wheel contact torques above)
            target_angle = self.terrain.get_slope_angle(self.x)
            diff = target_angle - self.angle
            while diff > math.pi:  diff -= 2 * math.pi
            while diff < -math.pi: diff += 2 * math.pi
            self.angular_vel += diff * 0.02 * self.v.stability

            # Stronger damping on ground — car shouldn't wobble forever
            self.angular_vel *= self.v.angular_damping * 0.95
        else:
            # ── AIRBORNE: player controls rotation directly ──
            self.air_time += 1

            # Player torque — RIGHT leans nose-down, LEFT leans nose-up
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.angular_vel += self.v.air_torque
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.angular_vel -= self.v.air_torque

            # Lighter damping in air — retains spin longer
            self.angular_vel *= self.v.angular_damping

            # Subtle aerodynamic alignment toward velocity vector
            vel_angle = math.atan2(self.velocity_y,
                                   max(abs(self.velocity_x), 0.1))
            aero_diff = vel_angle - self.angle
            while aero_diff > math.pi:  aero_diff -= 2 * math.pi
            while aero_diff < -math.pi: aero_diff += 2 * math.pi
            self.angular_vel += aero_diff * 0.0005

        # Track air → ground transitions
        if self.on_ground:
            self.was_airborne = False
            self.air_time = 0
        else:
            self.was_airborne = True

        # ═══════════════ STEP 6: FLIP DETECTION (timed) ═══════════════
        # The car must be upside-down AND on the ground for flip_timer_limit
        # consecutive frames before "flipped" is confirmed.  This gives the
        # player a fair chance to recover from brief inversions.

        norm = self.angle % (2 * math.pi)
        if norm < 0:
            norm += 2 * math.pi
        deviation = abs(norm)
        if deviation > math.pi:
            deviation = 2 * math.pi - deviation

        if deviation > self.v.flip_threshold and self.on_ground:
            self.flip_timer += 1
            if self.flip_timer > self.flip_timer_limit:
                self.flipped = True
        else:
            self.flip_timer = max(0, self.flip_timer - 2)

        # ═══════════════ STEP 7: VISUALS ═══════════════

        self.wheel_spin += self.velocity_x * 0.15

        # Exhaust particles
        if self.is_accelerating and self.fuel > 0:
            hw = self.v.car_width / 2
            rx = self.x - cos_a * (hw + 5)
            ry = self.y - sin_a * (hw + 5) + 5
            self.particles.append({
                'x': rx + random.uniform(-3, 3),
                'y': ry + random.uniform(-3, 3),
                'vx': -self.velocity_x * 0.2 + random.uniform(-0.5, 0.5),
                'vy': random.uniform(-1.5, -0.3),
                'life': random.randint(15, 30), 'ml': 30,
            })

        self._update_particles()

        # Boundary
        if self.x < 50:
            self.x = 50
            self.velocity_x = max(0, self.velocity_x)

    # ── Particle helpers ─────────────────────────────────────────────────────

    def _emit_dust(self, wx, ground_y):
        """Emit a burst of dirt/dust particles at a landing point."""
        for _ in range(8):
            self.dust_particles.append({
                'x': wx + random.uniform(-10, 10),
                'y': ground_y + random.uniform(-5, 2),
                'vx': random.uniform(-2, 2),
                'vy': random.uniform(-3, -0.5),
                'life': random.randint(15, 35), 'ml': 35,
                'color': random.choice([GROUND_BROWN, GROUND_DARK, LIGHT_GRAY]),
            })

    def _update_particles(self):
        """Update exhaust and dust particles."""
        for p in self.particles:
            p['x'] += p['vx']; p['y'] += p['vy']
            p['vy'] += 0.02; p['life'] -= 1
        self.particles = [p for p in self.particles if p['life'] > 0]

        for p in self.dust_particles:
            p['x'] += p['vx']; p['y'] += p['vy']
            p['vy'] += 0.05; p['vx'] *= 0.96; p['life'] -= 1
        self.dust_particles = [p for p in self.dust_particles if p['life'] > 0]

    # ── Drawing ──────────────────────────────────────────────────────────────

    def draw(self, surface, camera_x, camera_y):
        sx = self.x - camera_x
        sy = self.y - camera_y
        v = self.v
        cos_a = math.cos(self.angle)
        sin_a = math.sin(self.angle)

        # ── Dust particles (behind everything) ──
        for p in self.dust_particles:
            px, py = p['x'] - camera_x, p['y'] - camera_y
            alpha = p['life'] / p['ml']
            sz = int(2 + (1 - alpha) * 5)
            c = tuple(max(0, int(ch * alpha)) for ch in p['color'])
            pygame.draw.circle(surface, c, (int(px), int(py)), sz)

        # ── Exhaust particles ──
        for p in self.particles:
            px, py = p['x'] - camera_x, p['y'] - camera_y
            alpha = p['life'] / p['ml']
            g = int(150 * alpha); sz = int(3 + (1 - alpha) * 4)
            pygame.draw.circle(surface, (g, g, g), (int(px), int(py)), sz)

        hw, hh = v.car_width / 2, v.car_height / 2

        # ── Car body ──
        corners = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
        rc = [(cx * cos_a - cy * sin_a + sx,
               cx * sin_a + cy * cos_a + sy) for cx, cy in corners]
        pygame.draw.polygon(surface, v.body_color, rc)
        pygame.draw.polygon(surface, DARK_GRAY, rc, 2)

        # Cabin / windshield
        cab = [(-hw * 0.1, -hh - 2), (hw * 0.55, -hh - 2),
               (hw * 0.45, -hh * 0.1), (-hw * 0.15, -hh * 0.1)]
        rc2 = [(cx * cos_a - cy * sin_a + sx,
                cx * sin_a + cy * cos_a + sy) for cx, cy in cab]
        pygame.draw.polygon(surface, v.cabin_color, rc2)
        pygame.draw.polygon(surface, DARK_GRAY, rc2, 1)

        # ── Wheels with per-wheel suspension offset ──
        for side, wheel in [(-1, self.rear_wheel), (1, self.front_wheel)]:
            lx = side * v.wheel_offset_x
            ly = v.wheel_offset_y + wheel['susp'] * 0.3   # visual suspension
            wx = lx * cos_a - ly * sin_a + sx
            wy = lx * sin_a + ly * cos_a + sy

            pygame.draw.circle(surface, DARK_GRAY, (int(wx), int(wy)), v.wheel_radius)
            pygame.draw.circle(surface, GRAY, (int(wx), int(wy)), v.wheel_radius - 3)
            for sp in range(4):
                a = self.wheel_spin + sp * (math.pi / 2)
                ex = wx + math.cos(a) * (v.wheel_radius - 4)
                ey = wy + math.sin(a) * (v.wheel_radius - 4)
                pygame.draw.line(surface, DARK_GRAY,
                                 (int(wx), int(wy)), (int(ex), int(ey)), 2)
            pygame.draw.circle(surface, LIGHT_GRAY, (int(wx), int(wy)), 3)

        # Headlight
        hlx = hw * cos_a + sx
        hly = hw * sin_a + sy
        pygame.draw.circle(surface, YELLOW, (int(hlx), int(hly)), 4)

        # ── Flip warning indicator (pulsing "FLIP!" near the car) ──
        if self.flip_timer > 10 and not self.flipped:
            pulse = abs(math.sin(pygame.time.get_ticks() * 0.01))
            warn_alpha = int(200 * pulse * min(self.flip_timer / self.flip_timer_limit, 1.0))
            warn_surf = pygame.Surface((80, 24), pygame.SRCALPHA)
            warn_surf.fill((220, 50, 50, warn_alpha))
            wf = pygame.font.SysFont('Arial', 14, bold=True)
            wt = wf.render("FLIP!", True, WHITE)
            warn_surf.blit(wt, (40 - wt.get_width() // 2,
                                12 - wt.get_height() // 2))
            surface.blit(warn_surf, (int(sx - 40), int(sy - 55)))

    # ── Helpers ──────────────────────────────────────────────────────────────

    def get_distance(self):
        return max(0, (self.x - 100) / 10)

    def check_collectibles(self, terrain, sound_mgr):
        coins = 0
        for fp in terrain.fuel_pickups:
            if not fp['collected'] and abs(self.x - fp['x']) < 40:
                fp['collected'] = True
                self.fuel = min(MAX_FUEL, self.fuel + FUEL_PICKUP_AMOUNT)
                sound_mgr.play('fuel')
        for c in terrain.coins:
            if not c['collected'] and abs(self.x - c['x']) < 40:
                c['collected'] = True
                coins += COIN_VALUE
                sound_mgr.play('coin')
        return coins


# ═══════════════════════════════════════════════════════════════════════════════
# CAMERA
# ═══════════════════════════════════════════════════════════════════════════════

class Camera:
    """Smooth-following camera with screen shake support."""

    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        # Screen shake state
        self.shake_intensity = 0.0
        self.shake_offset_x = 0.0
        self.shake_offset_y = 0.0

    def update(self, tx, ty):
        """Smoothly follow target and update shake."""
        self.x += (tx - SCREEN_WIDTH * 0.35 - self.x) * 0.08
        self.y += (ty - SCREEN_HEIGHT * 0.55 - self.y) * 0.08

        # Decay screen shake
        if self.shake_intensity > 0.3:
            self.shake_offset_x = random.uniform(-1, 1) * self.shake_intensity
            self.shake_offset_y = random.uniform(-1, 1) * self.shake_intensity
            self.shake_intensity *= 0.85
        else:
            self.shake_intensity = 0
            self.shake_offset_x = 0
            self.shake_offset_y = 0

    def trigger_shake(self, intensity):
        """Trigger a screen shake with given intensity."""
        self.shake_intensity = max(self.shake_intensity, intensity)

    @property
    def draw_x(self):
        """Camera x with shake offset for drawing."""
        return self.x + self.shake_offset_x

    @property
    def draw_y(self):
        """Camera y with shake offset for drawing."""
        return self.y + self.shake_offset_y


# ═══════════════════════════════════════════════════════════════════════════════
# BUTTON  – reusable menu button with hover / click
# ═══════════════════════════════════════════════════════════════════════════════

class Button:
    """A clickable rounded-rect button with hover highlight."""

    def __init__(self, x, y, w, h, text, color=ACCENT_BLUE,
                 hover_color=ACCENT_HOVER, text_color=WHITE,
                 font_size=24, border_radius=12):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = pygame.font.SysFont('Arial', font_size, bold=True)
        self.border_radius = border_radius
        self.hovered = False
        self._anim_t = 0.0       # small hover animation timer

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        if self.hovered:
            self._anim_t = min(1.0, self._anim_t + 0.12)
        else:
            self._anim_t = max(0.0, self._anim_t - 0.12)

    def draw(self, surface):
        # Interpolate color
        t = self._anim_t
        c = tuple(int(self.color[i] + (self.hover_color[i]-self.color[i])*t) for i in range(3))

        # Slight scale effect
        inflate = int(4 * t)
        r = self.rect.inflate(inflate, inflate)

        pygame.draw.rect(surface, c, r, border_radius=self.border_radius)
        pygame.draw.rect(surface, WHITE, r, 2, border_radius=self.border_radius)

        txt = self.font.render(self.text, True, self.text_color)
        surface.blit(txt, (r.centerx - txt.get_width()//2,
                           r.centery - txt.get_height()//2))

    def clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.hovered)


# ═══════════════════════════════════════════════════════════════════════════════
# SCREEN TRANSITION  – simple fade effect between screens
# ═══════════════════════════════════════════════════════════════════════════════

class Transition:
    """Handles a fade-to-black-then-fade-in screen transition."""

    def __init__(self, duration_frames=20):
        self.dur = duration_frames
        self.timer = 0
        self.active = False
        self.callback = None       # called at midpoint

    def start(self, callback=None):
        self.active = True
        self.timer = 0
        self.callback = callback

    def update(self):
        if not self.active:
            return
        self.timer += 1
        if self.timer == self.dur // 2 and self.callback:
            self.callback()
        if self.timer >= self.dur:
            self.active = False

    def draw(self, surface):
        if not self.active:
            return
        half = self.dur // 2
        if self.timer <= half:
            alpha = int(255 * self.timer / half)
        else:
            alpha = int(255 * (self.dur - self.timer) / half)
        alpha = max(0, min(255, alpha))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, alpha))
        surface.blit(overlay, (0, 0))


# ═══════════════════════════════════════════════════════════════════════════════
# DRAWING HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def draw_parallax_bg(surface, camera_x, camera_y, level: Level):
    """Draw sky, mountains, clouds with level-specific colors."""
    surface.fill(level.sky_color)

    # Mountains
    mo = -camera_x * 0.1
    for i in range(20):
        mx = i*200 + mo % 200 - 200
        my = SCREEN_HEIGHT*0.45 - camera_y*0.05
        pts = [(mx, my+150),
               (mx+100, my + random.Random(i).uniform(-20, 30)),
               (mx+200, my+150)]
        pygame.draw.polygon(surface, level.mountain_color, pts)

    # Clouds
    co = -camera_x * 0.03
    for i in range(10):
        r = random.Random(i+100)
        cx = r.uniform(0,2000) + (co%2000)
        cy = r.uniform(30,150) - camera_y*0.02
        cw, ch = r.uniform(60,140), r.uniform(20,40)
        cs = pygame.Surface((int(cw), int(ch)), pygame.SRCALPHA)
        pygame.draw.ellipse(cs, (255,255,255,90), (0,0,int(cw),int(ch)))
        surface.blit(cs, (int(cx), int(cy)))


def draw_stars(surface, count, difficulty, x, y):
    """Draw difficulty star rating at (x, y)."""
    for i in range(count):
        color = STAR_GOLD if i < difficulty else STAR_GRAY
        sx = x + i * 28
        # Simple 5-point star using polygon
        pts = []
        for j in range(10):
            angle = math.pi/2 + j * math.pi/5
            r = 10 if j % 2 == 0 else 5
            pts.append((sx + r*math.cos(angle), y - r*math.sin(angle)))
        pygame.draw.polygon(surface, color, pts)


def draw_vehicle_preview(surface, vdata, cx, cy, scale=1.0):
    """Draw a small static vehicle preview at center (cx, cy)."""
    hw = vdata['car_width'] / 2 * scale
    hh = vdata['car_height'] / 2 * scale
    wr = int(vdata['wheel_radius'] * scale)
    wox = int(vdata['wheel_offset_x'] * scale)
    woy = int(vdata['wheel_offset_y'] * scale)

    # Body
    body = pygame.Rect(cx-hw, cy-hh, hw*2, hh*2)
    pygame.draw.rect(surface, vdata['body_color'], body, border_radius=5)
    pygame.draw.rect(surface, DARK_GRAY, body, 2, border_radius=5)

    # Cabin
    cab = pygame.Rect(cx - hw*0.1, cy - hh - 4*scale,
                       hw*0.65, hh*0.8)
    pygame.draw.rect(surface, vdata['cabin_color'], cab, border_radius=3)

    # Wheels
    for side in (-1, 1):
        wx = cx + side * wox
        wy = cy + woy
        pygame.draw.circle(surface, DARK_GRAY, (int(wx),int(wy)), wr)
        pygame.draw.circle(surface, GRAY, (int(wx),int(wy)), max(1, wr-3))
        pygame.draw.circle(surface, LIGHT_GRAY, (int(wx),int(wy)), max(1, wr//3))

    # Headlight
    pygame.draw.circle(surface, YELLOW, (int(cx+hw), int(cy)), max(2, int(3*scale)))


def draw_hud(surface, distance, fuel, coins, high_score, vehicle_name, level_name,
             tilt_pct=0.0, air_time=0):
    """In-game HUD with vehicle/level info, fuel bar, and tilt gauge."""
    hud = pygame.Surface((310, 140), pygame.SRCALPHA)
    hud.fill((0, 0, 0, 130))
    surface.blit(hud, (10, 10))

    font  = pygame.font.SysFont('Arial', 22, bold=True)
    small = pygame.font.SysFont('Arial', 14)
    med   = pygame.font.SysFont('Arial', 16)

    # Vehicle / level tag
    tag = small.render(f"{vehicle_name}  |  {level_name}", True, ACCENT_BLUE)
    surface.blit(tag, (20, 14))

    # Distance
    surface.blit(font.render(f"Distance: {int(distance)}m", True, WHITE), (20, 32))

    # Coins & high score
    surface.blit(med.render(f"Coins: {coins}", True, COIN_GOLD), (20, 60))
    surface.blit(med.render(f"Best: {int(high_score)}m", True, LIGHT_GRAY), (150, 60))

    # Fuel bar
    surface.blit(med.render("FUEL", True, WHITE), (20, 88))
    bx, by, bw, bh = 70, 91, 230, 18
    pct = fuel / MAX_FUEL
    pygame.draw.rect(surface, DARK_GRAY, (bx, by, bw, bh), border_radius=4)
    if pct > 0:
        fc = tuple(int(FUEL_RED[i] + (FUEL_GREEN[i]-FUEL_RED[i])*pct) for i in range(3))
        pygame.draw.rect(surface, fc, (bx, by, int(bw*pct), bh), border_radius=4)
    pygame.draw.rect(surface, WHITE, (bx, by, bw, bh), 2, border_radius=4)

    # ── Tilt gauge ──
    surface.blit(med.render("TILT", True, WHITE), (20, 115))
    tx, ty2, tw, th = 70, 118, 230, 12
    pygame.draw.rect(surface, DARK_GRAY, (tx, ty2, tw, th), border_radius=3)
    tilt_clamped = max(0, min(1, tilt_pct))
    if tilt_clamped > 0:
        # Color from green (safe) to red (danger)
        tilt_r = int(min(255, tilt_clamped * 2 * 255))
        tilt_g = int(max(0, (1 - tilt_clamped * 1.5) * 200))
        tilt_color = (tilt_r, tilt_g, 30)
        pygame.draw.rect(surface, tilt_color,
                         (tx, ty2, int(tw * tilt_clamped), th), border_radius=3)
    pygame.draw.rect(surface, WHITE, (tx, ty2, tw, th), 1, border_radius=3)

    # Air time bonus indicator
    if air_time > 30:
        air_sec = air_time / 60.0
        air_txt = small.render(f"AIR: {air_sec:.1f}s", True, ACCENT_BLUE)
        surface.blit(air_txt, (SCREEN_WIDTH - 100, 20))


# ═══════════════════════════════════════════════════════════════════════════════
# GAME STATE MANAGER  – orchestrates all screens
# ═══════════════════════════════════════════════════════════════════════════════

# States
ST_MAIN_MENU     = 'MAIN_MENU'
ST_VEHICLE_SEL   = 'VEHICLE_SELECT'
ST_LEVEL_SEL     = 'LEVEL_SELECT'
ST_PLAYING       = 'PLAYING'
ST_GAME_OVER     = 'GAME_OVER'


class GameStateManager:
    """
    Manages the full game lifecycle:
    menus → vehicle/level select → gameplay → game over → loop.
    """

    def __init__(self, screen, clock, sound_mgr: SoundManager):
        self.screen    = screen
        self.clock     = clock
        self.snd       = sound_mgr
        self.state     = ST_MAIN_MENU
        self.transition = Transition(24)

        # Selections  (remembered across games)
        self.selected_vehicle = 1   # default Jeep
        self.selected_level   = 0   # default Countryside

        # High score per level
        self.high_scores = [0] * Level.count()

        # Gameplay objects  (created on game start)
        self.terrain  = None
        self.car      = None
        self.camera   = None
        self.coins    = 0

        # ── Build menu buttons ──
        self._build_menus()

        # Background animation offset
        self._bg_scroll = 0.0

    # ── menu construction ────────────────────────────────────────────────────

    def _build_menus(self):
        cx = SCREEN_WIDTH // 2
        bw, bh = 260, 52

        # Main menu buttons
        self.mm_buttons = [
            Button(cx-bw//2, 260, bw, bh, "Start Game",      ACCENT_GREEN,(80,230,120)),
            Button(cx-bw//2, 330, bw, bh, "Select Vehicle",   ACCENT_BLUE),
            Button(cx-bw//2, 400, bw, bh, "Select Level",     ACCENT_ORANGE,(255,180,80)),
            Button(cx-bw//2, 470, bw, bh, "Quit",             ACCENT_RED,(240,90,90)),
        ]

        # Vehicle selection cards & back button
        self.vs_back = Button(30, SCREEN_HEIGHT-60, 120, 42, "< Back",
                              ACCENT_RED, (240,90,90), font_size=20)

        # Level selection cards & back button
        self.ls_back = Button(30, SCREEN_HEIGHT-60, 120, 42, "< Back",
                              ACCENT_RED, (240,90,90), font_size=20)

        # Game-over buttons
        gow = 200
        self.go_retry  = Button(cx-gow-10, 470, gow, 50, "Retry",
                                ACCENT_GREEN, (80,230,120))
        self.go_menu   = Button(cx+10, 470, gow, 50, "Main Menu",
                                ACCENT_BLUE)

    # ── start a new game ─────────────────────────────────────────────────────

    def _start_game(self):
        lv  = Level(self.selected_level)
        vh  = Vehicle(self.selected_vehicle)
        self.terrain = Terrain(lv)
        self.car     = Car(self.terrain, vh)
        self.camera  = Camera()
        self.coins   = 0
        self.state   = ST_PLAYING
        self.snd.stop_music()
        self.snd.play_music('music')

    # ── main loop (called externally) ────────────────────────────────────────

    def run(self):
        self.snd.play_music('menu_music')
        running = True

        while running:
            mouse = pygame.mouse.get_pos()
            self.clock.tick(FPS)
            self._bg_scroll += 0.3

            # ── events ──
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    running = False

                if self.transition.active:
                    continue  # ignore input during transitions

                # ── MAIN MENU ──
                if self.state == ST_MAIN_MENU:
                    if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                        running = False
                    for i, btn in enumerate(self.mm_buttons):
                        if btn.clicked(ev):
                            self.snd.play('click')
                            if i == 0:   # Start Game
                                self.transition.start(self._start_game)
                                self.snd.play('transition')
                            elif i == 1: # Vehicle Select
                                self.transition.start(
                                    lambda: setattr(self, 'state', ST_VEHICLE_SEL))
                                self.snd.play('transition')
                            elif i == 2: # Level Select
                                self.transition.start(
                                    lambda: setattr(self, 'state', ST_LEVEL_SEL))
                                self.snd.play('transition')
                            elif i == 3: # Quit
                                running = False

                # ── VEHICLE SELECT ──
                elif self.state == ST_VEHICLE_SEL:
                    if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                        self.snd.play('transition')
                        self.transition.start(
                            lambda: setattr(self, 'state', ST_MAIN_MENU))
                    if self.vs_back.clicked(ev):
                        self.snd.play('transition')
                        self.transition.start(
                            lambda: setattr(self, 'state', ST_MAIN_MENU))
                    # Card clicks
                    if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                        self._handle_vehicle_card_click(mouse)

                # ── LEVEL SELECT ──
                elif self.state == ST_LEVEL_SEL:
                    if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                        self.snd.play('transition')
                        self.transition.start(
                            lambda: setattr(self, 'state', ST_MAIN_MENU))
                    if self.ls_back.clicked(ev):
                        self.snd.play('transition')
                        self.transition.start(
                            lambda: setattr(self, 'state', ST_MAIN_MENU))
                    if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                        self._handle_level_card_click(mouse)

                # ── PLAYING ──
                elif self.state == ST_PLAYING:
                    if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                        self.snd.stop_engine()
                        self.snd.stop_music()
                        self.snd.play('transition')
                        self.transition.start(self._go_main_menu)

                # ── GAME OVER ──
                elif self.state == ST_GAME_OVER:
                    if self.go_retry.clicked(ev):
                        self.snd.play('click')
                        self.snd.play('transition')
                        self.transition.start(self._start_game)
                    if self.go_menu.clicked(ev):
                        self.snd.play('click')
                        self.snd.play('transition')
                        self.transition.start(self._go_main_menu)
                    if ev.type == pygame.KEYDOWN:
                        if ev.key in (pygame.K_r, pygame.K_SPACE):
                            self.snd.play('transition')
                            self.transition.start(self._start_game)

            # ── update ──
            self.transition.update()

            if self.state == ST_MAIN_MENU:
                for btn in self.mm_buttons:
                    btn.update(mouse)

            elif self.state == ST_VEHICLE_SEL:
                self.vs_back.update(mouse)

            elif self.state == ST_LEVEL_SEL:
                self.ls_back.update(mouse)

            elif self.state == ST_PLAYING:
                self._update_gameplay()

            elif self.state == ST_GAME_OVER:
                self.go_retry.update(mouse)
                self.go_menu.update(mouse)

            # ── draw ──
            if self.state == ST_MAIN_MENU:
                self._draw_main_menu()
            elif self.state == ST_VEHICLE_SEL:
                self._draw_vehicle_select(mouse)
            elif self.state == ST_LEVEL_SEL:
                self._draw_level_select(mouse)
            elif self.state == ST_PLAYING:
                self._draw_gameplay()
            elif self.state == ST_GAME_OVER:
                self._draw_game_over()

            self.transition.draw(self.screen)
            pygame.display.flip()

        # Cleanup
        pygame.mixer.quit()
        pygame.quit()
        sys.exit()

    # ── helpers ──────────────────────────────────────────────────────────────

    def _go_main_menu(self):
        self.state = ST_MAIN_MENU
        self.snd.stop_music()
        self.snd.play_music('menu_music')

    def _handle_vehicle_card_click(self, mouse):
        for i in range(Vehicle.count()):
            r = self._vehicle_card_rect(i)
            if r.collidepoint(mouse):
                self.selected_vehicle = i
                self.snd.play('select')

    def _handle_level_card_click(self, mouse):
        for i in range(Level.count()):
            r = self._level_card_rect(i)
            if r.collidepoint(mouse):
                self.selected_level = i
                self.snd.play('select')

    def _vehicle_card_rect(self, idx):
        cw, ch = 260, 280
        gap = 30
        total = Vehicle.count() * cw + (Vehicle.count()-1) * gap
        sx = (SCREEN_WIDTH - total) // 2
        return pygame.Rect(sx + idx*(cw+gap), 140, cw, ch)

    def _level_card_rect(self, idx):
        cw, ch = 270, 280
        gap = 30
        total = Level.count() * cw + (Level.count()-1) * gap
        sx = (SCREEN_WIDTH - total) // 2
        return pygame.Rect(sx + idx*(cw+gap), 140, cw, ch)

    # ── gameplay update ──────────────────────────────────────────────────────

    def _update_gameplay(self):
        keys = pygame.key.get_pressed()
        self.car.update(keys)

        if self.car.is_accelerating and self.car.fuel > 0 and not self.car.flipped:
            self.snd.start_engine()
        else:
            self.snd.stop_engine()

        self.camera.update(self.car.x, self.car.y)

        # Screen shake from hard landings
        if self.car.landing_impact > 0:
            self.camera.trigger_shake(self.car.landing_impact)
            if self.car.landing_impact > 2:
                self.snd.play('landing')

        self.terrain.ensure_generated(self.camera.x)
        self.coins += self.car.check_collectibles(self.terrain, self.snd)

        # Game-over checks
        if self.car.flipped:
            self._trigger_game_over(crash=True)
        elif self.car.fuel <= 0 and abs(self.car.velocity_x) < 0.1:
            self._trigger_game_over(crash=False)

    def _trigger_game_over(self, crash):
        self.state = ST_GAME_OVER
        self.snd.stop_engine()
        self.snd.stop_music()
        if crash:
            self.snd.play('crash')
        d = self.car.get_distance()
        li = self.selected_level
        if d > self.high_scores[li]:
            self.high_scores[li] = d

    # ══════════════════════════════════════════════════════════════════════════
    # DRAW  – each screen
    # ══════════════════════════════════════════════════════════════════════════

    # ── Main Menu ────────────────────────────────────────────────────────────

    def _draw_main_menu(self):
        scr = self.screen
        scr.fill(MENU_BG)

        # Animated scrolling ground decoration at bottom
        gy = SCREEN_HEIGHT - 80
        scroll = int(self._bg_scroll) % 40
        for x in range(-40 + scroll, SCREEN_WIDTH + 40, 40):
            pygame.draw.polygon(scr, MENU_BG_LIGHT,
                                [(x, gy+80), (x+20, gy+50), (x+40, gy+80)])
        pygame.draw.line(scr, ACCENT_GREEN, (0, gy+50), (SCREEN_WIDTH, gy+50), 2)

        # Title
        tf = pygame.font.SysFont('Arial', 52, bold=True)
        sf = pygame.font.SysFont('Arial', 22)

        shadow = tf.render("Hill Climb Racing", True, BLACK)
        scr.blit(shadow, (SCREEN_WIDTH//2 - shadow.get_width()//2 + 3, 83))
        title = tf.render("Hill Climb Racing", True, ACCENT_ORANGE)
        scr.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 80))

        sub = sf.render("Python Edition  -  Enhanced", True, LIGHT_GRAY)
        scr.blit(sub, (SCREEN_WIDTH//2 - sub.get_width()//2, 145))

        # Animated car riding across the bottom
        car_x = (self._bg_scroll * 2) % (SCREEN_WIDTH + 200) - 100
        draw_vehicle_preview(scr, Vehicle.VEHICLES[self.selected_vehicle],
                             car_x, gy + 30, scale=0.8)

        # Selection tags
        tag_font = pygame.font.SysFont('Arial', 14)
        vh_name = Vehicle.VEHICLES[self.selected_vehicle]['name']
        lv_name = Level.LEVELS[self.selected_level]['name']
        tag = tag_font.render(f"Vehicle: {vh_name}   |   Level: {lv_name}", True, LIGHT_GRAY)
        scr.blit(tag, (SCREEN_WIDTH//2 - tag.get_width()//2, 200))

        # Buttons
        for btn in self.mm_buttons:
            btn.draw(scr)

    # ── Vehicle Select ───────────────────────────────────────────────────────

    def _draw_vehicle_select(self, mouse):
        scr = self.screen
        scr.fill(MENU_BG)

        tf = pygame.font.SysFont('Arial', 38, bold=True)
        title = tf.render("Select Vehicle", True, WHITE)
        scr.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 40))

        hf = pygame.font.SysFont('Arial', 14)
        hint = hf.render("Click a card to select  |  ESC to go back", True, LIGHT_GRAY)
        scr.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, 90))

        name_font  = pygame.font.SysFont('Arial', 20, bold=True)
        desc_font  = pygame.font.SysFont('Arial', 14)
        stat_font  = pygame.font.SysFont('Arial', 13)

        for i in range(Vehicle.count()):
            vd = Vehicle.VEHICLES[i]
            r = self._vehicle_card_rect(i)
            selected = (i == self.selected_vehicle)
            hovered = r.collidepoint(mouse)

            # Card background
            bg = CARD_SELECTED if selected else (CARD_BG if not hovered else (60,60,85))
            pygame.draw.rect(scr, bg, r, border_radius=14)
            border_c = ACCENT_BLUE if selected else CARD_BORDER
            pygame.draw.rect(scr, border_c, r, 3 if selected else 1, border_radius=14)

            # "SELECTED" badge
            if selected:
                badge = stat_font.render("SELECTED", True, ACCENT_GREEN)
                scr.blit(badge, (r.x + r.width//2 - badge.get_width()//2, r.y + 8))

            # Vehicle preview
            preview_y = r.y + 80
            draw_vehicle_preview(scr, vd, r.centerx, preview_y, scale=0.85)

            # Name
            n = name_font.render(vd['name'], True, WHITE)
            scr.blit(n, (r.centerx - n.get_width()//2, preview_y + 40))

            # Description
            d = desc_font.render(vd['description'], True, LIGHT_GRAY)
            scr.blit(d, (r.centerx - d.get_width()//2, preview_y + 65))

            # Stats bars
            stats = [
                ("Speed",     vd['max_speed'] / 12.0,   ACCENT_GREEN),
                ("Accel",     vd['acceleration'] / 0.4,  ACCENT_BLUE),
                ("Stability", vd['stability'] / 2.0,     ACCENT_ORANGE),
                ("Fuel Eff.", 1 - vd['fuel_consumption']/0.06, YELLOW),
            ]
            bar_y = preview_y + 90
            for label, pct, color in stats:
                pct = max(0, min(1, pct))
                lbl = stat_font.render(label, True, LIGHT_GRAY)
                scr.blit(lbl, (r.x + 15, bar_y))
                bx = r.x + 85
                bw = r.width - 100
                pygame.draw.rect(scr, DARK_GRAY, (bx, bar_y+3, bw, 8), border_radius=3)
                pygame.draw.rect(scr, color, (bx, bar_y+3, int(bw*pct), 8), border_radius=3)
                bar_y += 20

        self.vs_back.draw(scr)

    # ── Level Select ─────────────────────────────────────────────────────────

    def _draw_level_select(self, mouse):
        scr = self.screen
        scr.fill(MENU_BG)

        tf = pygame.font.SysFont('Arial', 38, bold=True)
        title = tf.render("Select Level", True, WHITE)
        scr.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 40))

        hf = pygame.font.SysFont('Arial', 14)
        hint = hf.render("Click a card to select  |  ESC to go back", True, LIGHT_GRAY)
        scr.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, 90))

        name_font = pygame.font.SysFont('Arial', 22, bold=True)
        desc_font = pygame.font.SysFont('Arial', 15)
        stat_font = pygame.font.SysFont('Arial', 13)

        for i in range(Level.count()):
            ld = Level.LEVELS[i]
            r = self._level_card_rect(i)
            selected = (i == self.selected_level)
            hovered = r.collidepoint(mouse)

            bg = CARD_SELECTED if selected else (CARD_BG if not hovered else (60,60,85))
            pygame.draw.rect(scr, bg, r, border_radius=14)
            border_c = ACCENT_ORANGE if selected else CARD_BORDER
            pygame.draw.rect(scr, border_c, r, 3 if selected else 1, border_radius=14)

            if selected:
                badge = stat_font.render("SELECTED", True, ACCENT_GREEN)
                scr.blit(badge, (r.x + r.width//2 - badge.get_width()//2, r.y + 8))

            # Terrain preview  (mini landscape)
            preview_y = r.y + 60
            preview_h = 80
            # Generate a small terrain preview seeded by level index
            rng = random.Random(i * 42)
            prev_pts = []
            for px in range(0, r.width, 4):
                h = 0
                for wi in range(ld['wave_count']):
                    amp = rng.uniform(ld['min_hill'], ld['max_hill']) * 0.15
                    freq = rng.uniform(ld['freq_lo'], ld['freq_hi']) * 80
                    phase = rng.uniform(0, 6.28)
                    h += amp * math.sin(freq * px + phase)
                sy = preview_y + preview_h//2 + h
                prev_pts.append((r.x + px, sy))

            if len(prev_pts) >= 2:
                poly = list(prev_pts) + [(r.x+r.width, preview_y+preview_h+10),
                                          (r.x, preview_y+preview_h+10)]
                pygame.draw.polygon(scr, ld['ground_dark'], poly)
                for j in range(len(prev_pts)-1):
                    pygame.draw.line(scr, ld['grass_color'], prev_pts[j], prev_pts[j+1], 2)

            # Sky strip
            sky_r = pygame.Rect(r.x+4, preview_y - 10, r.width-8, preview_h//2)
            pygame.draw.rect(scr, ld['sky_color'], sky_r, border_radius=6)

            # Name
            n = name_font.render(ld['name'], True, WHITE)
            scr.blit(n, (r.centerx - n.get_width()//2, preview_y + preview_h + 15))

            # Description
            d = desc_font.render(ld['description'], True, LIGHT_GRAY)
            scr.blit(d, (r.centerx - d.get_width()//2, preview_y + preview_h + 42))

            # Difficulty stars
            draw_stars(scr, 3, ld['difficulty'],
                       r.centerx - 32, preview_y + preview_h + 75)

            # High score
            hs = self.high_scores[i]
            hs_txt = stat_font.render(f"Best: {int(hs)}m", True, COIN_GOLD if hs > 0 else LIGHT_GRAY)
            scr.blit(hs_txt, (r.centerx - hs_txt.get_width()//2,
                               preview_y + preview_h + 90))

        self.ls_back.draw(scr)

    # ── Gameplay ─────────────────────────────────────────────────────────────

    def _draw_gameplay(self):
        scr = self.screen
        lv = Level(self.selected_level)  # just for colors
        # Use draw_x / draw_y which include screen shake offset
        cx, cy = self.camera.draw_x, self.camera.draw_y
        draw_parallax_bg(scr, cx, cy, lv)
        self.terrain.draw(scr, cx, cy)
        self.car.draw(scr, cx, cy)

        vh_name = Vehicle.VEHICLES[self.selected_vehicle]['name']
        lv_name = Level.LEVELS[self.selected_level]['name']
        hs = self.high_scores[self.selected_level]

        # Compute tilt percentage for HUD gauge
        norm = self.car.angle % (2 * math.pi)
        if norm < 0:
            norm += 2 * math.pi
        dev = abs(norm)
        if dev > math.pi:
            dev = 2 * math.pi - dev
        tilt_pct = dev / math.pi   # 0 = upright, 1 = upside-down

        draw_hud(scr, self.car.get_distance(), self.car.fuel, self.coins,
                 hs, vh_name, lv_name,
                 tilt_pct=tilt_pct, air_time=self.car.air_time)

    # ── Game Over ────────────────────────────────────────────────────────────

    def _draw_game_over(self):
        # Draw frozen game underneath
        self._draw_gameplay()

        scr = self.screen
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        scr.blit(overlay, (0, 0))

        tf = pygame.font.SysFont('Arial', 50, bold=True)
        f  = pygame.font.SysFont('Arial', 26)
        sf = pygame.font.SysFont('Arial', 18)

        go = tf.render("GAME OVER", True, RED)
        scr.blit(go, (SCREEN_WIDTH//2 - go.get_width()//2, 120))

        dist = self.car.get_distance()
        hs = self.high_scores[self.selected_level]

        entries = [
            (f"Distance: {int(dist)}m", WHITE),
            (f"Coins: {self.coins}", COIN_GOLD),
            (f"Total Score: {int(dist) + self.coins}", YELLOW),
            (f"Best Distance: {int(hs)}m", LIGHT_GRAY),
        ]
        y = 200
        for text, color in entries:
            t = f.render(text, True, color)
            scr.blit(t, (SCREEN_WIDTH//2 - t.get_width()//2, y))
            y += 40

        if hs <= dist and dist > 0:
            nr = sf.render("NEW RECORD!", True, YELLOW)
            scr.blit(nr, (SCREEN_WIDTH//2 - nr.get_width()//2, y + 5))

        # Vehicle / Level info
        vh_name = Vehicle.VEHICLES[self.selected_vehicle]['name']
        lv_name = Level.LEVELS[self.selected_level]['name']
        info = sf.render(f"{vh_name}  |  {lv_name}", True, ACCENT_BLUE)
        scr.blit(info, (SCREEN_WIDTH//2 - info.get_width()//2, y + 35))

        self.go_retry.draw(scr)
        self.go_menu.draw(scr)

        hint = sf.render("R / SPACE = Retry", True, LIGHT_GRAY)
        scr.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, SCREEN_HEIGHT - 40))


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Hill Climb Racing - Enhanced Python Edition")
    clock = pygame.time.Clock()

    sound_mgr = SoundManager()
    game = GameStateManager(screen, clock, sound_mgr)
    game.run()


if __name__ == "__main__":
    main()
