from __future__ import annotations

import math
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pygame


# ==============================================================================
# 1. CẤU HÌNH, TIMELINE 38s & BẢNG MÀU GALAXY SẮC NÉT
# ==============================================================================
@dataclass(frozen=True)
class PhaseSpec:
    index: int
    name: str
    start: float
    end: float
    hotkey: str


PHASE_SPECS: Tuple[PhaseSpec, ...] = (
    PhaseSpec(0, "DRIFT_DUST", 0.0, 1.2, "1"),
    PhaseSpec(1, "CODE_TEAR", 1.2, 2.4, "2"),
    PhaseSpec(2, "EYE_AWAKENING", 2.4, 5.6, "3"),
    PhaseSpec(3, "RING_EMERGENCE", 5.6, 13.0, "4"),    # Tia chui từ đồng tử -> vành đai -> thiên thạch ngoài
    PhaseSpec(4, "METEOR_BELT_RING", 13.0, 16.8, "5"),  # Toàn cảnh 2 tầng vành đai + thiên thạch trôi chậm
    PhaseSpec(5, "COLLAPSE_SLIT", 16.8, 19.8, "6"),
    PhaseSpec(6, "SINGULARITY", 19.8, 21.1, "7"),
    PhaseSpec(7, "BIG_BANG", 21.1, 22.1, "8"),
    PhaseSpec(8, "CORE_REBIRTH", 22.1, 25.6, "9"),
    PhaseSpec(9, "FOUR_ARM_CODE", 25.6, 32.8, "0"),     # 4 nhánh code dày hơn & nhấn sáng tinh tế
    PhaseSpec(10, "OUTFLOW_MIST", 32.8, 36.2, "-"),
    PhaseSpec(11, "BLINK_OUTRO", 36.2, 38.0, "="),
)


@dataclass
class SimConfig:
    width: int = 1080
    height: int = 700
    bar_height: int = 40
    fps: int = 30
    cell_w: int = 8          # 1080 / 8 = 135 cột sắc nét
    cell_h: int = 11         # 660 / 11 = 60 hàng
    glow_scale: int = 2      # 540 x 330: hào quang bám sát nét code & viền đá
    fov: float = 660.0
    seed: int = 2026

    # Tổng 39.880 hạt (vành đai thiên thạch cảnh 1 nhập thẳng vào dày nhánh cảnh 2!)
    n_fabric: int = 4200     # 84 * 50
    n_disk: int = 11200      # Vành đai trong 4 tầng (C, B, Cassini, A, F)
    n_lens: int = 2400       # Cung thấu kính mỏng trên/dưới
    n_meteor: int = 3000     # 78 khối thiên thạch rời rạc + đuôi bụi (cảnh 1) -> độ dày nhánh (cảnh 2)
    n_tendril: int = 5200    # 24 tia Bézier từ đồng tử (cảnh 1) -> sống lưng 4 nhánh code (cảnh 2)
    n_sclera: int = 1600
    n_iris: int = 7200       # Vân sợi mống mắt độ nét cao
    n_lid: int = 2600        # Đường mí vuốt dài đuôi phượng
    n_glint: int = 280
    n_ambient: int = 2200    # Sao nền thưa mảnh

    # Timeline 38s
    t_drift_end: float = 1.2
    t_code_end: float = 2.4
    t_eye_end: float = 5.6
    t_disk_blend_end: float = 13.0
    t_spiral_high: float = 16.8
    t_collapse_start: float = 16.8
    t_collapse_end: float = 19.8
    t_bang: float = 21.1
    t_rebirth: float = 22.1
    t_galaxy_lock: float = 25.6
    t_outflow: float = 32.8
    t_outro: float = 36.2
    t_cycle: float = 38.0

    # Tăng nhẹ r_eye_base để mắt vẫn uy nghiêm khi camera lùi ra ôm trọn vành thiên thạch
    r_eye_base: float = 1.78
    r_ring_c_min: float = 4.45
    r_ring_c_max: float = 5.20
    # Khe tối 1: 5.20 .. 5.68
    r_ring_b_min: float = 5.68
    r_ring_b_max: float = 8.85
    # Khe Cassini: 8.85 .. 9.55
    r_ring_a_min: float = 9.55
    r_ring_a_max: float = 11.45
    # Khe Encke: 11.45 .. 11.75
    r_ring_f_min: float = 11.75
    r_ring_f_max: float = 12.15
    # Khe tối lớn bên ngoài: 12.15 .. 14.00
    n_rocks: int = 78
    r_belt_min: float = 14.00
    r_belt_max: float = 17.50

    r_galaxy_max: float = 21.4

    @property
    def cols(self) -> int:
        return self.width // self.cell_w

    @property
    def rows(self) -> int:
        return (self.height - self.bar_height) // self.cell_h

    @property
    def view_w(self) -> int:
        return self.cols * self.cell_w

    @property
    def view_h(self) -> int:
        return self.rows * self.cell_h

    @property
    def glow_w(self) -> int:
        return max(1, self.view_w // self.glow_scale)

    @property
    def glow_h(self) -> int:
        return max(1, self.view_h // self.glow_scale)

    @property
    def n_gal(self) -> int:
        return self.n_fabric + self.n_disk + self.n_lens + self.n_meteor

    @property
    def n_total(self) -> int:
        return (
            self.n_gal
            + self.n_tendril
            + self.n_sclera
            + self.n_iris
            + self.n_lid
            + self.n_glint
            + self.n_ambient
        )


def _rgb(r: float, g: float, b: float) -> np.ndarray:
    return np.array([r, g, b], dtype=np.float32)


class Palette:
    BG_SPACE = (3, 5, 13)
    WHITE_HOT = _rgb(0.98, 0.96, 0.92)
    CREAM_GOLD = _rgb(1.00, 0.88, 0.54)
    SOLAR_GOLD = _rgb(0.98, 0.66, 0.18)
    AMBER = _rgb(0.96, 0.42, 0.14)
    CRIMSON = _rgb(0.88, 0.18, 0.28)
    ROSE_FIRE = _rgb(0.96, 0.28, 0.52)
    MAGENTA = _rgb(0.94, 0.22, 0.72)
    ORCHID = _rgb(0.72, 0.22, 0.96)
    VIOLET = _rgb(0.54, 0.24, 1.00)
    INDIGO = _rgb(0.16, 0.16, 0.58)
    DEEP_SAPPHIRE = _rgb(0.12, 0.38, 0.86)
    CYAN = _rgb(0.10, 0.88, 0.98)
    ICE_BLUE = _rgb(0.64, 0.90, 1.00)
    STEEL_BLUE = _rgb(0.32, 0.52, 0.82)
    WARM_SAND = _rgb(0.92, 0.72, 0.48)
    DOPPLER_BLUE = _rgb(0.58, 0.88, 1.00)
    DOPPLER_RED = _rgb(0.96, 0.28, 0.16)

    ARM_COLORS = np.stack(
        [
            _rgb(0.10, 0.88, 0.98),  # 0: Cyan (0°)
            _rgb(0.98, 0.74, 0.20),  # 1: Gold (90°)
            _rgb(0.96, 0.22, 0.68),  # 2: Magenta (180°)
            _rgb(0.58, 0.24, 1.00),  # 3: Violet (270°)
        ],
        axis=0,
    )
    ARM_OUTER_COLORS = np.stack(
        [
            _rgb(0.16, 0.46, 0.98),  # 0: Cyan -> Sapphire
            _rgb(0.96, 0.34, 0.46),  # 1: Gold -> Coral Rose
            _rgb(0.70, 0.20, 0.94),  # 2: Magenta -> Orchid
            _rgb(0.14, 0.70, 1.00),  # 3: Violet -> Azure
        ],
        axis=0,
    )


FALLBACK_CODE_LINES: Tuple[str, ...] = (
    "def meteor_belt_orbit(rock_id, t, slow_omega):",
    "    p = (1-u)**2 * p0 + 2*(1-u)*u * p1 + u**2 * p2",
    "    arms = thick_braided_code_arms(tier, sub_5, swirl)",
    "    tone = cap * np.tanh(peak / cap)",
    "    return screen_blend(glyph_layer, tight_halo)",
)


# ==============================================================================
# 2. TIỆN ÍCH TOÁN HỌC & MẶT NẠ MỌC MƯỢT
# ==============================================================================
def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else (hi if x > hi else x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = clamp((x - e0) / max(1e-6, e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smootherstep(e0: float, e1: float, x: float) -> float:
    t = clamp((x - e0) / max(1e-6, e1 - e0), 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def ease_out_expo(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 1.0 if t >= 1.0 else 1.0 - math.pow(2.0, -8.5 * t)


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t, 0.0, 1.0)
    return 4.0 * t * t * t if t < 0.5 else 1.0 - math.pow(-2.0 * t + 2.0, 3.0) * 0.5


def smoothstep_vec(e0: float, e1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - e0) / max(1e-6, e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def birth_mask_vec(birth_arr: np.ndarray, p: float, feather: float = 0.14) -> np.ndarray:
    if p >= 0.999:
        return np.ones_like(birth_arr)
    if p <= 0.001:
        return np.zeros_like(birth_arr)
    thresh = p * (1.0 + 2.0 * feather) - feather
    t = np.clip((thresh - (birth_arr - feather)) / max(1e-5, 2.0 * feather), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def reach_mask_vec(dist_u: np.ndarray, reach: float, feather: float = 0.18) -> np.ndarray:
    if reach >= 0.999:
        return np.ones_like(dist_u)
    if reach <= 0.001:
        return np.zeros_like(dist_u)
    front = reach * (1.0 + feather)
    t = np.clip((front - dist_u) / max(1e-5, feather), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix_vec(a: np.ndarray, b: np.ndarray, t: np.ndarray | float) -> np.ndarray:
    if isinstance(t, np.ndarray) and t.ndim == 1:
        t = t[:, None]
    return a * (1.0 - t) + b * t


def gaussian_pulse(t: float, center: float, width: float) -> float:
    d = (t - center) / max(1e-6, width)
    return math.exp(-d * d)


def find_phase(t: float, cycle: float) -> PhaseSpec:
    tc = t % cycle
    for spec in PHASE_SPECS:
        if spec.start <= tc < spec.end:
            return spec
    return PHASE_SPECS[-1]


def build_rotation_matrix(yaw: float, pitch: float, roll: float) -> np.ndarray:
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    ry = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]], dtype=np.float32)
    rx = np.array([[1.0, 0.0, 0.0], [0.0, cp, -sp], [0.0, sp, cp]], dtype=np.float32)
    rz = np.array([[cr, -sr, 0.0], [sr, cr, 0.0], [0.0, 0.0, 1.0]], dtype=np.float32)
    return (rz @ rx @ ry).astype(np.float32)


# ==============================================================================
# 3. KEYFRAMES CAMERA & MẮT (LÙI XA ÔM TRỌN CẢ VÀNH ĐAI THIÊN THẠCH KHỔNG LỒ)
# ==============================================================================
@dataclass
class CameraPose:
    yaw: float
    pitch: float
    roll: float
    distance: float


CAMERA_KEYFRAMES: Tuple[Tuple[float, float, float, float, float], ...] = (
    (0.0, 0.00, 0.00, 0.00, 20.6),
    (2.4, 0.00, 0.00, 0.00, 20.2),
    (5.6, -0.02, -0.14, 0.00, 22.0),
    (9.8, -0.09, -0.30, 0.00, 27.0),     # Ôm trọn 2 tầng vành đai + thiên thạch ngoài
    (13.2, 0.07, -0.32, 0.00, 27.8),
    (16.8, -0.04, -0.35, 0.00, 27.2),
    (19.8, 0.00, -0.14, 0.00, 17.6),
    (21.05, 0.00, 0.00, 0.00, 16.0),
    (21.55, 0.00, 0.00, 0.00, 20.6),
    (25.6, 0.02, 0.02, 0.00, 20.2),
    (30.0, -0.03, 0.03, 0.00, 20.0),
    (32.8, 0.02, 0.04, 0.00, 20.4),
    (36.2, 0.00, 0.01, 0.00, 20.6),
    (38.0, 0.00, 0.00, 0.00, 20.6),
)

# (t, openness, iris_scale, pupil_ratio, slit_x, gain, r, g, b)
EYE_KEYFRAMES: Tuple[Tuple[float, float, float, float, float, float, float, float, float], ...] = (
    (0.00, 0.00, 0.84, 0.44, 0.62, 0.00, 0.96, 0.72, 0.24),
    (2.40, 0.06, 0.94, 0.54, 0.28, 0.00, 0.12, 0.86, 0.98),
    (4.00, 0.96, 1.06, 0.45, 0.54, 1.00, 0.28, 0.84, 0.96),
    (5.60, 1.02, 1.08, 0.43, 0.62, 1.04, 0.96, 0.74, 0.30),
    (9.50, 1.02, 1.08, 0.43, 0.66, 1.04, 0.98, 0.64, 0.18),
    (16.80, 1.00, 1.06, 0.43, 0.66, 1.04, 0.98, 0.54, 0.18),
    (19.80, 0.78, 0.86, 0.64, 0.18, 1.06, 0.94, 0.24, 0.28),
    (21.05, 0.16, 0.26, 0.34, 0.22, 1.10, 1.00, 0.92, 0.82),
    (21.40, 0.02, 0.30, 0.36, 0.26, 0.08, 1.00, 0.92, 0.80),
    (22.55, 0.58, 0.84, 0.42, 0.50, 0.88, 0.90, 0.56, 0.86),
    (23.85, 0.98, 1.06, 0.43, 0.72, 1.04, 0.44, 0.84, 0.98),
    (30.00, 1.00, 1.06, 0.43, 0.76, 1.04, 0.84, 0.78, 0.62),
    (32.80, 0.98, 1.04, 0.43, 0.74, 0.98, 0.96, 0.72, 0.32),
    (36.20, 0.92, 1.00, 0.44, 0.68, 0.86, 0.96, 0.72, 0.26),
    (37.95, 0.00, 0.84, 0.44, 0.62, 0.00, 0.96, 0.72, 0.24),
    (38.00, 0.00, 0.84, 0.44, 0.62, 0.00, 0.96, 0.72, 0.24),
)


class Camera3D:
    def __init__(self, fov: float = 660.0) -> None:
        self.fov = fov
        self.auto_mode = True
        self.user_yaw = 0.0
        self.user_pitch = 0.0
        self.user_roll = 0.0
        self.user_distance = 27.6
        self.yaw = 0.0
        self.pitch = 0.0
        self.roll = 0.0
        self.distance = 20.6
        self.shake_x = 0.0
        self.shake_y = 0.0
        self._dragging = False
        self._last_mouse: Tuple[int, int] = (0, 0)
        self._rot = build_rotation_matrix(0.0, 0.0, 0.0)

    def reset(self) -> None:
        self.auto_mode = True
        self.user_yaw = 0.0
        self.user_pitch = 0.0
        self.user_roll = 0.0
        self.user_distance = 27.6

    def handle_event(self, event: pygame.event.Event, bar_top_y: int) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if event.pos[1] < bar_top_y:
                self._dragging = True
                self._last_mouse = event.pos
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._dragging = False
        elif event.type == pygame.MOUSEMOTION and self._dragging:
            dx = event.pos[0] - self._last_mouse[0]
            dy = event.pos[1] - self._last_mouse[1]
            self._last_mouse = event.pos
            if self.auto_mode:
                self.user_yaw = self.yaw
                self.user_pitch = self.pitch
                self.user_roll = self.roll
                self.user_distance = self.distance
                self.auto_mode = False
            self.user_yaw += dx * 0.0075
            self.user_pitch = clamp(self.user_pitch + dy * 0.0075, -1.40, 1.40)
        elif event.type == pygame.MOUSEWHEEL:
            if self.auto_mode:
                self.user_yaw = self.yaw
                self.user_pitch = self.pitch
                self.user_roll = self.roll
                self.user_distance = self.distance
                self.auto_mode = False
            self.user_distance = clamp(self.user_distance - event.y * 1.1, 9.0, 48.0)

    @staticmethod
    def _sample_keyframes(t: float) -> CameraPose:
        kfs = CAMERA_KEYFRAMES
        if t <= kfs[0][0]:
            return CameraPose(*kfs[0][1:])
        for i in range(len(kfs) - 1):
            t0, y0, p0, r0, d0 = kfs[i]
            t1, y1, p1, r1, d1 = kfs[i + 1]
            if t0 <= t <= t1:
                u = ease_in_out_cubic((t - t0) / max(1e-6, t1 - t0))
                return CameraPose(
                    yaw=lerp(y0, y1, u),
                    pitch=lerp(p0, p1, u),
                    roll=lerp(r0, r1, u),
                    distance=lerp(d0, d1, u),
                )
        return CameraPose(*kfs[-1][1:])

    def update(self, sim_time: float, cfg: SimConfig) -> None:
        tc = sim_time % cfg.t_cycle
        if self.auto_mode:
            pose = self._sample_keyframes(tc)
            env = math.sin(math.pi * tc / cfg.t_cycle)
            self.yaw = pose.yaw + 0.012 * env * math.sin(sim_time * 0.43)
            self.pitch = pose.pitch + 0.008 * env * math.cos(sim_time * 0.31)
            self.roll = pose.roll
            self.distance = pose.distance
        else:
            self.yaw = self.user_yaw
            self.pitch = self.user_pitch
            self.roll = self.user_roll
            self.distance = self.user_distance

        pre_tremble = 0.0
        if cfg.t_collapse_end < tc < cfg.t_bang:
            u = (tc - cfg.t_collapse_end) / max(1e-5, cfg.t_bang - cfg.t_collapse_end)
            pre_tremble = 3.8 * (u ** 3)
        post_bang = 0.0
        if cfg.t_bang <= tc < cfg.t_bang + 1.25:
            post_bang = 9.0 * math.exp(-(tc - cfg.t_bang) * 3.2)
        amp = pre_tremble + post_bang
        if amp > 0.05:
            self.shake_x = amp * (math.sin(sim_time * 57.0) * 0.65 + math.cos(sim_time * 93.0) * 0.35)
            self.shake_y = amp * (math.cos(sim_time * 63.0) * 0.65 + math.sin(sim_time * 89.0) * 0.35)
        else:
            self.shake_x = 0.0
            self.shake_y = 0.0

        self._rot = build_rotation_matrix(self.yaw, self.pitch, self.roll)

    @property
    def rotation(self) -> np.ndarray:
        return self._rot

    def project(
        self, world_pts: np.ndarray, view_w: int, view_h: int
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        cam_pts = world_pts @ self._rot.T
        rel_z = cam_pts[:, 2]
        z = rel_z + self.distance
        valid = z > 0.45
        z_safe = np.where(valid, z, 0.45)
        scale = self.fov / z_safe
        sx = cam_pts[:, 0] * scale + view_w * 0.5 + self.shake_x
        sy = -cam_pts[:, 1] * scale + view_h * 0.5 + self.shake_y
        return sx, sy, z_safe, rel_z, valid


# ==============================================================================
# 4. GLYPH ATLAS (MỊN CHO MẮT + CODE CHO VÀNH/NHÁNH + ĐẶC ĐẬM CHO THIÊN THẠCH)
# ==============================================================================
class GlyphAtlas:
    EYE_RAMP = " .,:;-~=+*x#%@"
    CODE_LOW = ".,:;-~"
    CODE_MID = "=+*/\\<>;:vx"
    CODE_HI = "01{}[]#%&@"
    METEOR_CHARS = "#%@&0OMW"     # Ký tự đặc đậm cho khối đá thiên thạch!
    STAR_CHARS = ".,:+*"
    PRINTABLE = "".join(chr(c) for c in range(32, 127))

    def __init__(self, cell_w: int, cell_h: int, rows: int, cols: int) -> None:
        self.cell_w = cell_w
        self.cell_h = cell_h
        self.rows = rows
        self.cols = cols

        pygame.font.init()
        mono = ["consolas", "dejavusansmono", "menlo", "liberationmono", "couriernew"]
        font_size = max(10, int(cell_h * 1.00))
        self.font = pygame.font.SysFont(mono, font_size, bold=True)

        self.chars: List[str] = list(self.PRINTABLE)
        self.char_to_idx: Dict[str, int] = {ch: i for i, ch in enumerate(self.chars)}
        self.space_idx = 0

        self.masks = np.stack([self._rasterize_char(ch) for ch in self.chars], axis=0)
        self.eye_ramp_idx = np.array([self.char_to_idx.get(ch, 0) for ch in self.EYE_RAMP], dtype=np.int32)
        self.code_low_idx = np.array([self.char_to_idx.get(ch, 0) for ch in self.CODE_LOW], dtype=np.int32)
        self.code_mid_idx = np.array([self.char_to_idx.get(ch, 0) for ch in self.CODE_MID], dtype=np.int32)
        self.code_hi_idx = np.array([self.char_to_idx.get(ch, 0) for ch in self.CODE_HI], dtype=np.int32)
        self.meteor_idx = np.array([self.char_to_idx.get(ch, 0) for ch in self.METEOR_CHARS], dtype=np.int32)
        self.star_idx = np.array([self.char_to_idx.get(ch, 0) for ch in self.STAR_CHARS], dtype=np.int32)
        self.code_grid = self._build_code_wall_grid()

    def _rasterize_char(self, ch: str) -> np.ndarray:
        surf = pygame.Surface((self.cell_w, self.cell_h), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 0))
        if ch != " ":
            glyph = self.font.render(ch, True, (255, 255, 255))
            rect = glyph.get_rect(center=(self.cell_w // 2, self.cell_h // 2))
            surf.blit(glyph, rect)
        alpha = pygame.surfarray.array_alpha(surf).astype(np.float32)
        rgb = pygame.surfarray.array3d(surf).max(axis=2).astype(np.float32)
        lum = np.clip(rgb * (alpha / 255.0), 0.0, 255.0).astype(np.uint8)
        return lum.T

    def _build_code_wall_grid(self) -> np.ndarray:
        try:
            raw_lines = Path(__file__).read_text(encoding="utf-8").splitlines()
            lines = [ln.strip() for ln in raw_lines if len(ln.strip()) >= 14]
        except OSError:
            lines = []
        if len(lines) < 12:
            lines = list(FALLBACK_CODE_LINES)
        joined = "  ".join(lines)
        total = len(joined)
        grid = np.zeros((self.rows, self.cols), dtype=np.int32)
        cursor = 0
        for r in range(self.rows):
            for c in range(self.cols):
                ch = joined[(cursor + c + r * 37) % total]
                grid[r, c] = self.char_to_idx.get(ch, self.space_idx)
            cursor = (cursor + self.cols + (r % 5) * 19) % total
        return grid


# ==============================================================================
# 5. NGÂN HÀNG 39.880 HẠT (VÀNH TRONG + 78 THIÊN THẠCH + 4 NHÁNH CODE DÀY HƠN)
# ==============================================================================
class ParticleBank:
    def __init__(self, cfg: SimConfig) -> None:
        self.cfg = cfg
        rng = np.random.default_rng(cfg.seed)

        i0 = 0
        self.s_fab = slice(i0, i0 + cfg.n_fabric); i0 += cfg.n_fabric
        self.s_disk = slice(i0, i0 + cfg.n_disk); i0 += cfg.n_disk
        self.s_lens = slice(i0, i0 + cfg.n_lens); i0 += cfg.n_lens
        self.s_meteor = slice(i0, i0 + cfg.n_meteor); i0 += cfg.n_meteor
        self.s_tendril = slice(i0, i0 + cfg.n_tendril); i0 += cfg.n_tendril
        self.s_sclera = slice(i0, i0 + cfg.n_sclera); i0 += cfg.n_sclera
        self.s_iris = slice(i0, i0 + cfg.n_iris); i0 += cfg.n_iris
        self.s_lid = slice(i0, i0 + cfg.n_lid); i0 += cfg.n_lid
        self.s_glint = slice(i0, i0 + cfg.n_glint); i0 += cfg.n_glint
        self.s_amb = slice(i0, i0 + cfg.n_ambient)
        self.s_gal = slice(0, cfg.n_gal)

        n = cfg.n_total

        # 1) Bụi sáng mở đầu
        self.drift_pos = np.stack(
            [
                rng.uniform(-18.0, 18.0, n),
                rng.uniform(-11.0, 11.0, n),
                rng.uniform(-4.0, 10.0, n),
            ],
            axis=1,
        ).astype(np.float32)
        self.drift_vel = rng.uniform(-0.28, 0.28, (n, 3)).astype(np.float32)
        self.drift_color_id = rng.integers(0, 6, n)
        self.drift_sparse = rng.random(n) < 0.028

        # 2) Lưới không-thời gian uốn quanh mắt (84 x 50)
        nf = cfg.n_fabric
        g_cols, g_rows = 84, nf // 84
        gx = np.linspace(-16.5, 16.5, g_cols, dtype=np.float32)
        gy = np.linspace(-9.8, 9.8, g_rows, dtype=np.float32)
        xx, yy = np.meshgrid(gx, gy)
        self.fab_x0 = (xx.ravel() + rng.normal(0.0, 0.14, nf)).astype(np.float32)
        self.fab_y0 = (yy.ravel() + rng.normal(0.0, 0.12, nf)).astype(np.float32)
        self.fab_r0 = np.sqrt(self.fab_x0 ** 2 + self.fab_y0 ** 2)
        self.fab_ang0 = np.arctan2(self.fab_y0, self.fab_x0)
        self.fab_band = rng.uniform(0.0, 1.0, nf).astype(np.float32)

        # 3) Vành đai trong 4 tầng có khe Cassini rõ nét (Scene 1)
        nd = cfg.n_disk
        p_roll = rng.random(nd).astype(np.float32)
        self.disk_tier = np.where(
            p_roll < 0.18, 0, np.where(p_roll < 0.74, 1, np.where(p_roll < 0.92, 2, 3))
        ).astype(np.int32)
        r_u = rng.random(nd).astype(np.float32)
        disk_r = np.where(
            self.disk_tier == 0,
            cfg.r_ring_c_min + r_u * (cfg.r_ring_c_max - cfg.r_ring_c_min),
            np.where(
                self.disk_tier == 1,
                cfg.r_ring_b_min + np.power(r_u, 0.92) * (cfg.r_ring_b_max - cfg.r_ring_b_min),
                np.where(
                    self.disk_tier == 2,
                    cfg.r_ring_a_min + r_u * (cfg.r_ring_a_max - cfg.r_ring_a_min),
                    cfg.r_ring_f_min + r_u * (cfg.r_ring_f_max - cfg.r_ring_f_min),
                ),
            ),
        ).astype(np.float32)
        self.disk_r = disk_r
        self.disk_norm_r = np.clip(
            (disk_r - cfg.r_ring_c_min) / (cfg.r_ring_f_max - cfg.r_ring_c_min), 0.0, 1.0
        )
        self.disk_ang0 = rng.uniform(0.0, 2.0 * math.pi, nd).astype(np.float32)
        ring_thick = np.where(self.disk_tier == 3, 0.035, 0.055 + 0.08 * self.disk_norm_r)
        self.disk_y0 = (rng.normal(0.0, 1.0, nd) * ring_thick).astype(np.float32)
        self.disk_birth = rng.uniform(0.0, 0.88, nd).astype(np.float32)

        # 4) Vòm thấu kính mỏng sắc trên/dưới
        nl = cfg.n_lens
        self.lens_side = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), nl)
        self.lens_theta = rng.uniform(0.08, math.pi - 0.08, nl).astype(np.float32)
        self.lens_rad = np.power(rng.random(nl).astype(np.float32), 0.90)
        self.lens_jitter = rng.normal(0.0, 0.045, nl).astype(np.float32)
        self.lens_phase = rng.uniform(0.0, 2.0 * math.pi, nl).astype(np.float32)
        self.lens_birth = rng.uniform(0.0, 0.88, nl).astype(np.float32)

        # 5) VÀNH ĐAI THIÊN THẠCH KHỔNG LỒ RỜI RẠC (78 khối đá 3D quay rất chậm!)
        nr = cfg.n_rocks
        nm = cfg.n_meteor
        base_angles = np.linspace(0.0, 2.0 * math.pi, nr, endpoint=False, dtype=np.float32)
        # Jitter lớn để tạo cụm 2-3 tảng xen giữa các khoảng tối rời rạc tự nhiên!
        self.rock_ang0 = base_angles + rng.uniform(-0.068, 0.068, nr).astype(np.float32)
        self.rock_r0 = rng.uniform(cfg.r_belt_min, cfg.r_belt_max, nr).astype(np.float32)
        self.rock_y0 = rng.normal(0.0, 0.62, nr).astype(np.float32)
        # Tốc độ quay RẤT CHẬM (0.048..0.080 rad/s — chậm ~4-5x vành đai trong!)
        self.rock_omega = rng.uniform(0.048, 0.080, nr).astype(np.float32)
        # Cỡ đá đa dạng: 20% thiên thạch khổng lồ, 40% đá vừa, 40% đá nhỏ rời
        s_roll = rng.random(nr).astype(np.float32)
        self.rock_size = np.where(
            s_roll < 0.20,
            rng.uniform(0.56, 0.82, nr),
            np.where(s_roll < 0.60, rng.uniform(0.32, 0.54, nr), rng.uniform(0.20, 0.32, nr)),
        ).astype(np.float32)
        self.rock_aspect = rng.uniform(0.72, 1.38, (nr, 3)).astype(np.float32)
        self.rock_tumble_spd = rng.uniform(0.24, 0.68, nr).astype(np.float32)
        self.rock_phase = rng.uniform(0.0, 2.0 * math.pi, nr).astype(np.float32)
        self.rock_hue_shift = rng.uniform(0.0, 1.0, nr).astype(np.float32)
        self.rock_birth = rng.uniform(0.0, 0.90, nr).astype(np.float32)

        # Phân bố 3.000 hạt vào 78 tảng (tảng to ăn nhiều hạt hơn để phủ đặc khối đá!)
        n_core = int(nm * 0.72)
        rock_w = np.power(self.rock_size.astype(np.float64), 1.55)
        rock_probs = rock_w / np.sum(rock_w)
        rock_id_core = rng.choice(nr, size=n_core, p=rock_probs).astype(np.int32)
        rock_id_wake = rng.choice(nr, size=nm - n_core, p=rock_probs).astype(np.int32)
        self.meteor_rock_id = np.concatenate([rock_id_core, rock_id_wake])
        self.meteor_is_wake = np.concatenate(
            [np.zeros(n_core, dtype=bool), np.ones(nm - n_core, dtype=bool)]
        )

        # Hình dáng đá góc cạnh lởm chởm (faceted irregular offset)
        phi_m = rng.uniform(0.0, 2.0 * math.pi, nm).astype(np.float32)
        cos_el = rng.uniform(-1.0, 1.0, nm).astype(np.float32)
        sin_el = np.sqrt(np.maximum(0.0, 1.0 - cos_el * cos_el))
        shell_r = np.power(rng.random(nm).astype(np.float32), 0.36)
        lump = 0.68 + 0.34 * np.cos(phi_m * 3.0 + cos_el * 2.4)
        dx_m = sin_el * np.cos(phi_m) * shell_r * lump
        dy_m = cos_el * shell_r * lump
        dz_m = sin_el * np.sin(phi_m) * shell_r * lump
        local_unit = np.stack([dx_m, dy_m, dz_m], axis=1).astype(np.float32)
        scale_m = self.rock_size[self.meteor_rock_id][:, None] * self.rock_aspect[self.meteor_rock_id]
        self.meteor_off = (local_unit * scale_m).astype(np.float32)

        # Đuôi mảnh vụn kéo trôi nhẹ phía sau mỗi thiên thạch
        self.meteor_wake_lag = rng.uniform(0.015, 0.145, nm).astype(np.float32)
        self.meteor_wake_jit = rng.normal(0.0, 0.18, (nm, 3)).astype(np.float32)

        # 6) 24 tia cong Bézier chui từ quanh đồng tử -> cắm vào vành đai (Scene 1)
        nt = cfg.n_tendril
        self.tendril_ray_id = (np.arange(nt) % 24).astype(np.int32)
        self.tendril_arm = (np.arange(nt) % 4).astype(np.int32)
        self.tendril_sub = rng.integers(0, 5, nt).astype(np.int32)
        self.tendril_u = np.power(rng.random(nt).astype(np.float32), 0.72)
        self.tendril_r_start_u = rng.random(nt).astype(np.float32)
        self.tendril_r_end = (4.6 + np.power(rng.random(nt).astype(np.float32), 0.85) * 4.2).astype(np.float32)
        self.tendril_swirl = (0.72 + rng.uniform(-0.14, 0.42, nt)).astype(np.float32)
        self.tendril_spread = rng.normal(0.0, 1.0, nt).astype(np.float32)
        self.tendril_phase = rng.uniform(0.0, 2.0 * math.pi, nt).astype(np.float32)
        self.tendril_birth = rng.uniform(0.0, 0.88, nt).astype(np.float32)

        # 7) Vân năng lượng trong hốc mắt trái/phải
        nsc = cfg.n_sclera
        self.sclera_side = np.where(np.arange(nsc) % 2 == 0, 1.0, -1.0).astype(np.float32)
        self.sclera_u = np.power(rng.random(nsc).astype(np.float32), 0.82)
        self.sclera_v = rng.uniform(-1.0, 1.0, nsc).astype(np.float32)
        self.sclera_phase = rng.uniform(0.0, 2.0 * math.pi, nsc).astype(np.float32)

        # 8) Mống mắt vân sợi hướng tâm độ nét cao
        ni = cfg.n_iris
        self.iris_theta = rng.uniform(0.0, 2.0 * math.pi, ni).astype(np.float32)
        self.iris_u = np.power(rng.random(ni).astype(np.float32), 0.82)
        self.iris_fiber_jit = rng.normal(0.0, 0.016, ni).astype(np.float32)
        self.iris_phase = rng.uniform(0.0, 2.0 * math.pi, ni).astype(np.float32)

        # 9) Mí mắt vuốt dài đuôi phượng
        nld = cfg.n_lid
        self.lid_side = rng.choice(np.array([-1.0, 1.0], dtype=np.float32), nld)
        self.lid_u = rng.uniform(-1.46, 1.46, nld).astype(np.float32)
        self.lid_thick = (rng.normal(0.0, 1.0, nld) * (0.032 + 0.088 * np.abs(self.lid_u) ** 1.9)).astype(np.float32)
        self.lid_phase = rng.uniform(0.0, 2.0 * math.pi, nld).astype(np.float32)

        # 10) Ánh phản chiếu giác mạc
        ngl = cfg.n_glint
        self.glint_is_main = np.arange(ngl) < int(ngl * 0.72)
        self.glint_t = rng.uniform(-1.0, 1.0, ngl).astype(np.float32)
        self.glint_j = rng.normal(0.0, 0.020, ngl).astype(np.float32)

        # 11) Sao bụi tinh tế rất thưa
        na = cfg.n_ambient
        self.amb_pos = np.stack(
            [
                rng.uniform(-26.0, 26.0, na),
                rng.uniform(-16.0, 16.0, na),
                rng.uniform(4.0, 16.0, na),
            ],
            axis=1,
        ).astype(np.float32)
        self.amb_col_id = rng.integers(0, 6, na)
        self.amb_twinkle = rng.uniform(0.0, 2.0 * math.pi, na).astype(np.float32)
        self.amb_size_bri = np.power(rng.random(na).astype(np.float32), 1.85)

        # 12) 4 nhánh thiên hà CODE (20.800 hạt -> DÀY HƠN, 5 sợi bện mỗi nhánh!)
        ng = cfg.n_gal
        self.gal_arm = (np.arange(ng) % 4).astype(np.int32)
        self.gal_is_blast = (np.arange(ng) % 10) == 0
        t_roll = rng.random(ng).astype(np.float32)
        self.gal_tier = np.where(t_roll < 0.34, 0, np.where(t_roll < 0.80, 1, 2)).astype(np.int32)
        # 5 sợi bện (-1.0, -0.5, 0.0, 0.5, 1.0) lấp đầy thân nhánh chắc chắn, không bị slim!
        self.gal_sub_arm = (rng.integers(0, 5, ng).astype(np.float32) - 2.0) * 0.5
        self.gal_u = np.power(rng.random(ng).astype(np.float32), 0.60)
        self.gal_r_mult = rng.uniform(0.84, 1.32, ng).astype(np.float32)
        self.gal_spread = rng.normal(0.0, 1.0, ng).astype(np.float32)
        self.gal_z = (rng.normal(0.0, 1.0, ng) * (0.05 + 0.24 * self.gal_u)).astype(np.float32)
        self.gal_birth = rng.uniform(0.0, 0.88, ng).astype(np.float32)
        self.gal_burst_v = rng.uniform(0.72, 1.48, ng).astype(np.float32)
        phi = rng.uniform(0.0, 2.0 * math.pi, ng).astype(np.float32)
        elev = rng.uniform(-0.38, 0.38, ng).astype(np.float32)
        self.gal_burst_dir = np.stack(
            [
                np.cos(phi) * np.cos(elev),
                np.sin(phi) * np.cos(elev),
                np.sin(elev),
            ],
            axis=1,
        ).astype(np.float32)

        # Trọng số glow gốc
        self.base_glow_weight = np.full(n, 0.14, dtype=np.float32)
        self.base_glow_weight[self.s_fab] = 0.12
        self.base_glow_weight[self.s_disk] = 0.18
        self.base_glow_weight[self.s_lens] = 0.16
        self.base_glow_weight[self.s_meteor] = 0.16
        self.base_glow_weight[self.s_tendril] = 0.20
        self.base_glow_weight[self.s_sclera] = 0.12
        self.base_glow_weight[self.s_iris] = 0.16
        self.base_glow_weight[self.s_lid] = 0.22
        self.base_glow_weight[self.s_glint] = 0.24
        self.base_glow_weight[self.s_amb] = 0.10

        self.twinkle_phase = rng.uniform(0.0, 2.0 * math.pi, n).astype(np.float32)
        self.twinkle_speed = rng.uniform(1.6, 5.8, n).astype(np.float32)
        self.glyph_rand = rng.uniform(0.0, 1.0, n).astype(np.float32)


# ==============================================================================
# 6. MÔ PHỎNG — 2 TẦNG VÀNH ĐAI + 78 THIÊN THẠCH + 4 NHÁNH CODE DÀY SÁNG
# ==============================================================================
class CosmicEyeSimulation:
    def __init__(self, cfg: SimConfig, atlas: GlyphAtlas) -> None:
        self.cfg = cfg
        self.atlas = atlas
        self.bank = ParticleBank(cfg)

        self.doppler_enabled = True
        self.slit_mode = "auto"
        self.gaze_enabled = True

        self.ring_rot = build_rotation_matrix(0.0, 0.0, -0.20)

        n = cfg.n_total
        self.pos = np.zeros((n, 3), dtype=np.float32)
        self.col = np.zeros((n, 3), dtype=np.float32)
        self.bri = np.zeros(n, dtype=np.float32)
        self.glow_w = np.zeros(n, dtype=np.float32)
        self.vel_dir = np.zeros((n, 3), dtype=np.float32)
        self.streak_len = np.zeros(n, dtype=np.float32)
        self.ch_idx = np.zeros(n, dtype=np.int32)
        self.tendril_u_active = np.ones(n, dtype=np.float32)
        self.is_code_particle = np.zeros(n, dtype=bool)
        self.is_meteor_body = np.zeros(n, dtype=bool)
        self.is_meteor_wake = np.zeros(n, dtype=bool)

        self._swirl_dt = 0.01
        self._swirl_max_v = cfg.t_outro - cfg.t_bang
        self._swirl_lut = self._build_swirl_lut()

        self.eye_openness = 0.0
        self.eye_iris_r = cfg.r_eye_base
        self.eye_pupil_r = 0.62
        self.eye_pupil_slit_x = 0.62
        self.eye_rx = cfg.r_eye_base * 2.52
        self.eye_ry = cfg.r_eye_base * 1.18
        self.eye_gain = 0.0
        self.eye_tint = Palette.SOLAR_GOLD.copy()
        self.pupil_world_center = np.zeros(3, dtype=np.float32)
        self.socket_world_center = np.zeros(3, dtype=np.float32)
        self.eye_in_world_space = False
        self.eye_side = np.array([1.0, 0.0], dtype=np.float32)
        self.eye_up = np.array([0.0, 1.0], dtype=np.float32)
        self.look_x = 0.0
        self.look_y = 0.0
        self.iris_quad_mix = 0.0
        self.swirl_rot_now = 0.0
        self.in_ring_mode = False
        self.scene2_accent = 0.0

        self.code_wall_mix = 0.0
        self.code_wall_shift = 0.0
        self.code_slit_open = 0.0
        self.bang_age = -1.0
        self.flash_intensity = 0.0
        self.flare_intensity = 0.0
        self.aberration_px = 0.0
        self.singularity_charge = 0.0
        self.phase_spec = PHASE_SPECS[0]

    def _build_swirl_lut(self) -> np.ndarray:
        steps = int(round(self._swirl_max_v / self._swirl_dt)) + 2
        lut = np.zeros(steps, dtype=np.float32)
        acc = 0.0
        for i in range(1, steps):
            v = i * self._swirl_dt
            w_fast = lerp(0.76, 0.42, smootherstep(0.0, 5.2, v))
            omega = lerp(w_fast, 0.24, smootherstep(10.5, 15.1, v))
            acc += omega * self._swirl_dt
            lut[i] = acc
        return lut

    def _sample_swirl(self, v: float) -> float:
        vc = clamp(v, 0.0, self._swirl_max_v)
        pos = vc / self._swirl_dt
        idx = int(pos)
        frac = pos - idx
        if idx >= len(self._swirl_lut) - 1:
            return float(self._swirl_lut[-1])
        return float(lerp(self._swirl_lut[idx], self._swirl_lut[idx + 1], frac))

    @staticmethod
    def _sample_eye_keyframes(t: float) -> Tuple[float, float, float, float, float, np.ndarray]:
        kfs = EYE_KEYFRAMES
        if t <= kfs[0][0]:
            _, op, ir, pr, sx, gn, r, g, b = kfs[0]
            return op, ir, pr, sx, gn, _rgb(r, g, b)
        for i in range(len(kfs) - 1):
            t0, op0, ir0, pr0, sx0, gn0, r0, g0, b0 = kfs[i]
            t1, op1, ir1, pr1, sx1, gn1, r1, g1, b1 = kfs[i + 1]
            if t0 <= t <= t1:
                u = ease_in_out_cubic((t - t0) / max(1e-6, t1 - t0))
                return (
                    lerp(op0, op1, u),
                    lerp(ir0, ir1, u),
                    lerp(pr0, pr1, u),
                    lerp(sx0, sx1, u),
                    lerp(gn0, gn1, u),
                    _rgb(lerp(r0, r1, u), lerp(g0, g1, u), lerp(b0, b1, u)),
                )
        _, op, ir, pr, sx, gn, r, g, b = kfs[-1]
        return op, ir, pr, sx, gn, _rgb(r, g, b)

    def _eye_to_world(self, x_loc: np.ndarray, y_loc: np.ndarray, z_loc: np.ndarray, cam: Camera3D) -> np.ndarray:
        if self.eye_in_world_space:
            return np.stack([x_loc, y_loc, z_loc], axis=1).astype(np.float32)
        s = self.eye_side
        u = self.eye_up
        cx = x_loc * s[0] + y_loc * u[0]
        cy = x_loc * s[1] + y_loc * u[1]
        return np.stack([cx, cy, z_loc], axis=1).astype(np.float32) @ cam.rotation

    def _eye_dir_to_world(self, dx_loc: np.ndarray, dy_loc: np.ndarray, dz_loc: np.ndarray, cam: Camera3D) -> np.ndarray:
        if self.eye_in_world_space:
            return np.stack([dx_loc, dy_loc, dz_loc], axis=1).astype(np.float32)
        s = self.eye_side
        u = self.eye_up
        cx = dx_loc * s[0] + dy_loc * u[0]
        cy = dx_loc * s[1] + dy_loc * u[1]
        return np.stack([cx, cy, dz_loc], axis=1).astype(np.float32) @ cam.rotation

    def _update_eye_state(self, t: float, sim_time: float, cam: Camera3D, gaze_target: Tuple[float, float]) -> None:
        c = self.cfg
        op, ir_s, pr, sx, gn, tint = self._sample_eye_keyframes(t)
        breathe = 0.018 * math.sin(sim_time * 1.45) * smoothstep(3.2, 5.2, t) * (1.0 - smoothstep(35.0, 37.8, t))

        self.eye_openness = max(0.0, op + breathe)
        self.eye_iris_r = c.r_eye_base * ir_s
        self.eye_pupil_r = self.eye_iris_r * pr
        self.eye_pupil_slit_x = sx
        self.eye_gain = gn
        self.eye_tint = tint

        self.eye_side = np.array([1.0, 0.0], dtype=np.float32)
        self.eye_up = np.array([0.0, 1.0], dtype=np.float32)

        self.iris_quad_mix = (
            smoothstep(c.t_bang + 0.35, c.t_bang + 1.95, t)
            * (1.0 - smoothstep(c.t_outro - 0.6, c.t_outro + 0.9, t))
            * 0.92
        )

        self.eye_in_world_space = t >= c.t_bang
        if self.eye_in_world_space:
            tx, ty = gaze_target[0] * 0.14, gaze_target[1] * 0.14
        elif self.gaze_enabled:
            lim = 0.42 if self.in_ring_mode else 1.0
            tx, ty = gaze_target[0] * lim, gaze_target[1] * lim
        else:
            tx = 0.15 * math.sin(sim_time * 0.41)
            ty = 0.06 * math.cos(sim_time * 0.29)
        self.look_x = lerp(self.look_x, clamp(tx, -0.32, 0.32), 0.10)
        self.look_y = lerp(self.look_y, clamp(ty, -0.13, 0.13), 0.10)

        if self.slit_mode == "slit":
            self.eye_pupil_slit_x = 0.22
        elif self.slit_mode == "round":
            self.eye_pupil_slit_x = 0.96

        self.eye_rx = self.eye_iris_r * 2.52
        self.eye_ry = self.eye_iris_r * 1.18

    def _compute_drift(self, t: float, gain: float) -> None:
        b = self.bank
        pos = b.drift_pos + b.drift_vel * t
        pos[:, 0] = ((pos[:, 0] + 18.0) % 36.0) - 18.0
        pos[:, 1] = ((pos[:, 1] + 11.0) % 22.0) - 11.0
        self.pos[:] = pos
        self.streak_len[:] = 0.0

        pal6 = np.stack(
            [Palette.WHITE_HOT, Palette.CYAN, Palette.CREAM_GOLD, Palette.MAGENTA, Palette.VIOLET, Palette.ICE_BLUE],
            axis=0,
        )
        self.col[:] = pal6[b.drift_color_id]
        tw = 0.45 + 0.55 * np.sin(t * b.twinkle_speed + b.twinkle_phase)
        self.bri[:] = np.where(b.drift_sparse, 1.05 * tw * gain, 0.0)

    def _compute_fabric(self, t: float, mix_weight: float) -> None:
        c = self.cfg
        b = self.bank
        sf = b.s_fab
        u = clamp((t - c.t_code_end) / (c.t_eye_end - c.t_code_end), 0.0, 1.0)

        r0 = np.maximum(b.fab_r0, 0.22)
        push = (self.eye_iris_r ** 2) * 1.18 / (r0 + 0.45)
        r_l = r0 + push * (0.48 + 0.52 * u)
        ang = b.fab_ang0 + (0.24 * u) / np.sqrt(r0 + 0.5)
        x = r_l * np.cos(ang)
        y = r_l * np.sin(ang)
        z = 0.20 * np.sin(r0 * 1.0 - t * 2.1) + 1.4
        self.pos[sf] = np.stack([x, y, z], axis=1).astype(np.float32)

        cool_c = mix_vec(Palette.DEEP_SAPPHIRE, Palette.CYAN, b.fab_band[:, None] * 0.55)
        warm_c = mix_vec(Palette.STEEL_BLUE, Palette.WARM_SAND, b.fab_band[:, None] * 0.55)
        c_fab = mix_vec(cool_c, warm_c, smoothstep(0.35, 1.0, u) * 0.55)
        edge = np.exp(-np.abs(r_l - self.eye_iris_r * 1.55) * 1.15)
        c_fab = mix_vec(c_fab, Palette.ICE_BLUE, (edge * 0.48)[:, None])
        bri_fab = (0.22 + 0.28 * b.fab_band + 0.46 * edge) * mix_weight
        self.col[sf] = c_fab
        self.bri[sf] = np.where(r_l < self.eye_iris_r * 1.12, 0.0, bri_fab)
        self.glow_w[sf] = b.base_glow_weight[sf] + edge * 0.14
        self.streak_len[sf] = 0.0
        self.is_code_particle[sf] = True

    def _compute_planetary_ring_and_rays(
        self,
        t: float,
        sim_time: float,
        cam: Camera3D,
        acc_p: float,
        collapse_p: float = 0.0,
    ) -> None:
        """
        5.6s -> 16.8s:
        A) Vành đai trong 4 tầng nghiêng -11.5° (C, B, khe Cassini, A, F)
        B) 24 tia Bézier 3D chui từ quanh đồng tử cắm vào vành đai
        C) Cung thấu kính mỏng trên/dưới
        D) VÀNH ĐAI THIÊN THẠCH KHỔNG LỒ (78 tảng đá rời rạc quay rất chậm bên ngoài!)
        """
        c = self.cfg
        b = self.bank
        sd = b.s_disk
        sl = b.s_lens
        sm = b.s_meteor
        st = b.s_tendril
        r_mat = self.ring_rot

        ray_reach = smootherstep(0.00, 0.50, acc_p)
        ray_density = smootherstep(0.02, 0.58, acc_p)
        ring_inner_reach = smootherstep(0.16, 0.72, acc_p)
        ring_outer_reach = smootherstep(0.38, 0.90, acc_p)
        ring_density = smootherstep(0.18, 0.92, acc_p)
        belt_vis = smootherstep(0.46, 0.98, acc_p)
        lens_vis = smootherstep(0.30, 0.88, acc_p) * (1.0 - smoothstep(0.0, 0.65, collapse_p))

        pull = 1.0 - 0.78 * (collapse_p ** 1.42)
        spin_boost = 1.0 + 4.4 * collapse_p

        # --- A) HỆ VÀNH ĐAI TRONG 4 TẦNG ---
        r_now = np.maximum(self.eye_iris_r * 1.15, b.disk_r * pull)
        omega = (2.8 / np.power(np.maximum(0.8, b.disk_r), 0.72)) * spin_boost
        ang = b.disk_ang0 + t * omega * 0.42

        lx = r_now * np.cos(ang)
        ly = b.disk_y0 * (1.0 - 0.55 * collapse_p)
        lz = r_now * np.sin(ang)
        ring_pos = np.stack([lx, ly, lz], axis=1).astype(np.float32) @ r_mat.T
        ring_vel = np.stack([-np.sin(ang), np.zeros_like(ang), np.cos(ang)], axis=1).astype(np.float32) @ r_mat.T

        self.pos[sd] = ring_pos
        self.vel_dir[sd] = ring_vel
        self.streak_len[sd] = (0.36 + 0.56 * collapse_p) * (0.65 + 0.35 * (b.disk_tier == 1))
        self.is_code_particle[sd] = True

        ringlet = 0.5 + 0.5 * np.sin(b.disk_r * 13.5)
        b_core_band = (b.disk_tier == 1).astype(np.float32)
        f_edge_band = (b.disk_tier == 3).astype(np.float32)

        nr = b.disk_norm_r
        c_ring = mix_vec(Palette.CREAM_GOLD, Palette.SOLAR_GOLD, smoothstep_vec(0.0, 0.25, nr))
        c_ring = mix_vec(c_ring, Palette.AMBER, smoothstep_vec(0.22, 0.48, nr))
        c_ring = mix_vec(c_ring, Palette.ROSE_FIRE, smoothstep_vec(0.45, 0.70, nr))
        c_ring = mix_vec(c_ring, Palette.MAGENTA, smoothstep_vec(0.66, 0.86, nr))
        c_ring = mix_vec(c_ring, Palette.ORCHID, smoothstep_vec(0.84, 0.96, nr))
        c_ring = np.where(f_edge_band[:, None] > 0.5, mix_vec(Palette.CYAN, Palette.VIOLET, 0.45)[None, :], c_ring)

        tier_bri = np.where(
            b.disk_tier == 0,
            0.52 + 0.30 * ringlet,
            np.where(
                b.disk_tier == 1,
                0.76 + 0.46 * np.power(ringlet, 1.3),
                np.where(b.disk_tier == 2, 0.56 + 0.36 * ringlet, 0.98),
            ),
        )
        tier_reach = np.where(b.disk_tier <= 1, ring_inner_reach, ring_outer_reach)
        d_birth = birth_mask_vec(b.disk_birth, ring_density, feather=0.16)
        bri_ring = tier_bri * tier_reach * d_birth

        if self.doppler_enabled:
            vel_cam = ring_vel @ cam.rotation.T
            approach = np.clip(-vel_cam[:, 2], -1.0, 1.0)
            bri_ring *= 1.0 + 0.20 * approach
            c_ring = np.where(
                approach[:, None] > 0.0,
                mix_vec(c_ring, Palette.DOPPLER_BLUE, (approach * 0.14)[:, None]),
                mix_vec(c_ring, Palette.DOPPLER_RED, (-approach * 0.16)[:, None]),
            )

        if collapse_p > 0.0:
            ang_norm = (np.arctan2(lz, lx) + math.pi) / (2.0 * math.pi)
            eat_fade = np.clip(1.0 - (collapse_p * 1.18 - ang_norm) * 5.0, 0.0, 1.0)
            eat_fade *= np.clip(1.0 - (collapse_p - 0.72) * 3.4, 0.0, 1.0)
            bri_ring *= eat_fade
            c_ring = mix_vec(c_ring, Palette.AMBER, collapse_p * 0.28)

        inner_b_lip = np.exp(-((b.disk_r - c.r_ring_b_min - 0.25) / 0.38) ** 2)
        self.glow_w[sd] = b.base_glow_weight[sd] + 0.16 * b_core_band * inner_b_lip + 0.24 * f_edge_band
        self.col[sd] = c_ring
        self.bri[sd] = bri_ring

        # --- B) 24 CHÙM TIA BÉZIER 3D CHUI TỪ QUANH ĐỒNG TỬ -> VÀNH ĐAI ---
        tu = b.tendril_u
        self.tendril_u_active[st] = tu
        self.is_code_particle[st] = True

        ray_spin = t * 0.34 * spin_boost
        ray_a0 = (b.tendril_ray_id.astype(np.float32) / 24.0) * (2.0 * math.pi) + ray_spin
        ray_a0 += b.tendril_spread * 0.025

        r_start = self.eye_pupil_r * 1.16 + b.tendril_r_start_u * max(0.18, self.eye_iris_r * 0.88 - self.eye_pupil_r * 1.16)
        p0_x = self.look_x + np.cos(ray_a0) * r_start
        p0_y = self.look_y + np.sin(ray_a0) * r_start
        p0_z = np.full_like(p0_x, -0.24)
        p0_w = self._eye_to_world(p0_x, p0_y, p0_z, cam)

        swirl = b.tendril_swirl * (1.0 - 0.35 * collapse_p)
        ray_a_end = ray_a0 + swirl
        r_end = np.maximum(self.eye_iris_r * 1.12, b.tendril_r_end * pull)
        p2_local = np.stack(
            [
                r_end * np.cos(ray_a_end),
                np.sin(ray_a_end * 3.0 + b.tendril_phase) * 0.14 * (1.0 - collapse_p),
                r_end * np.sin(ray_a_end),
            ],
            axis=1,
        ).astype(np.float32)
        p2_w = p2_local @ r_mat.T

        ray_a_mid = ray_a0 + 0.36 * swirl
        r_mid = 3.25 * pull + 0.45 * b.tendril_r_start_u
        bow_front = np.where(np.sin(ray_a0) < 0.0, -0.95, 0.25)
        p1_local = np.stack(
            [
                r_mid * np.cos(ray_a_mid),
                np.sin(ray_a_mid) * 0.92 * (1.0 - 0.35 * collapse_p),
                r_mid * np.sin(ray_a_mid) + bow_front * (1.0 - collapse_p),
            ],
            axis=1,
        ).astype(np.float32)
        p1_w = p1_local @ r_mat.T

        om = (1.0 - tu)[:, None]
        u1 = tu[:, None]
        pos_t = (om * om) * p0_w + (2.0 * om * u1) * p1_w + (u1 * u1) * p2_w
        tan_t = 2.0 * om * (p1_w - p0_w) + 2.0 * u1 * (p2_w - p1_w)
        tan_norm = np.linalg.norm(tan_t, axis=1, keepdims=True) + 1e-5

        self.pos[st] = pos_t.astype(np.float32)
        self.vel_dir[st] = (tan_t / tan_norm).astype(np.float32)
        self.streak_len[st] = (0.34 + 0.24 * collapse_p) * (0.45 + 0.55 * ray_reach)

        c_t = mix_vec(Palette.CREAM_GOLD, Palette.SOLAR_GOLD, smoothstep_vec(0.0, 0.32, tu))
        c_t = mix_vec(c_t, Palette.AMBER, smoothstep_vec(0.28, 0.65, tu))
        c_t = mix_vec(c_t, Palette.ROSE_FIRE, smoothstep_vec(0.62, 0.96, tu))
        pulse_flow = 0.68 + 0.32 * np.sin(tu * 12.0 - sim_time * 5.2 + b.tendril_phase)
        t_reach = reach_mask_vec(tu, ray_reach, feather=0.18)
        t_birth = birth_mask_vec(b.tendril_birth, ray_density, feather=0.16)
        launch_soft = 0.45 + 0.55 * smoothstep_vec(0.0, 0.14, tu)
        tip_glow = (
            np.exp(-((tu - ray_reach * 1.02) / 0.08) ** 2)
            * 0.38
            * (1.0 - ray_reach)
            * smoothstep(0.04, 0.24, ray_reach)
        )
        bri_t = (0.82 - 0.18 * tu + tip_glow) * launch_soft * pulse_flow * t_reach * t_birth * (1.0 - 0.78 * collapse_p)
        launch_halo = np.exp(-((tu) / 0.16) ** 2) * 0.18
        self.glow_w[st] = b.base_glow_weight[st] + launch_halo
        self.col[st] = c_t
        self.bri[st] = bri_t

        # --- C) CUNG THẤU KÍNH MỎNG SẮC TRÊN/DƯỚI ---
        u_almond = np.cos(b.lens_theta)
        almond_h = self.eye_ry * np.power(np.maximum(0.0, np.sin(b.lens_theta)), 0.78) * self.eye_openness
        arc_x = u_almond * self.eye_rx * (1.06 + b.lens_rad * 0.74)
        arc_y = b.lens_side * (almond_h * 1.12 + b.lens_rad * self.eye_iris_r * 1.38) + b.lens_jitter
        self.pos[sl] = self._eye_to_world(arc_x, arc_y, np.full_like(arc_x, 0.42), cam)
        self.vel_dir[sl] = self._eye_dir_to_world(
            -np.sin(b.lens_theta) * b.lens_side, np.cos(b.lens_theta) * 0.22, np.zeros_like(arc_x), cam
        )
        self.streak_len[sl] = 0.28 * (1.0 - 0.25 * b.lens_rad)
        self.is_code_particle[sl] = True

        c_arch = mix_vec(Palette.CREAM_GOLD, Palette.ROSE_FIRE, smoothstep_vec(0.0, 0.60, b.lens_rad))
        c_arch = mix_vec(c_arch, Palette.VIOLET, smoothstep_vec(0.55, 1.0, b.lens_rad))
        thin_ring = np.exp(-((b.lens_rad - 0.28) / 0.18) ** 2) * 0.85 + 0.18
        shimmer = 0.74 + 0.26 * np.sin(b.lens_phase + t * 3.2 + b.lens_theta * 4.0)
        self.col[sl] = c_arch
        self.bri[sl] = thin_ring * shimmer * lens_vis * birth_mask_vec(b.lens_birth, lens_vis, 0.18)
        self.glow_w[sl] = b.base_glow_weight[sl] + thin_ring * 0.12

        # --- D) VÀNH ĐAI THIÊN THẠCH KHỔNG LỒ RỜI RẠC (QUAY CHẬM BAO QUANH!) ---
        rid = b.meteor_rock_id
        is_wake = b.meteor_is_wake
        r_pull_m = 1.0 - 0.68 * (collapse_p ** 1.48)
        rm = np.maximum(self.eye_iris_r * 1.35, b.rock_r0[rid] * r_pull_m)
        # Orbit rất chậm (nhấn tăng nhẹ chỉ khi bắt đầu collapse)
        m_ang = b.rock_ang0[rid] + t * b.rock_omega[rid] * (1.0 + 3.2 * collapse_p)
        m_ang = np.where(is_wake, m_ang - b.meteor_wake_lag, m_ang)

        rc_x = rm * np.cos(m_ang)
        rc_y = b.rock_y0[rid] * (1.0 - 0.50 * collapse_p)
        rc_z = rm * np.sin(m_ang)
        rock_center = np.stack([rc_x, rc_y, rc_z], axis=1).astype(np.float32)

        # Tự lăn chậm quanh trục riêng cho từng tảng thiên thạch
        tb = t * b.rock_tumble_spd[rid] + b.rock_phase[rid]
        ctb, stb = np.cos(tb), np.sin(tb)
        ox0, oy0, oz0 = b.meteor_off[:, 0], b.meteor_off[:, 1], b.meteor_off[:, 2]
        ox1 = ox0 * ctb + oz0 * stb
        oz1 = -ox0 * stb + oz0 * ctb
        oy1 = oy0 * ctb * 0.96 - oz1 * stb * 0.28
        oz2 = oy0 * stb * 0.28 + oz1 * ctb * 0.96
        off_rot = np.stack([ox1, oy1, oz2], axis=1).astype(np.float32)

        off_final = np.where(is_wake[:, None], b.meteor_wake_jit, off_rot * (1.0 - 0.35 * collapse_p))
        m_pos_local = rock_center + off_final
        m_vel_local = np.stack([-np.sin(m_ang), np.zeros_like(m_ang), np.cos(m_ang)], axis=1).astype(np.float32)

        self.pos[sm] = m_pos_local @ r_mat.T
        self.vel_dir[sm] = m_vel_local @ r_mat.T
        self.streak_len[sm] = np.where(is_wake, 0.52, 0.14 + 0.38 * collapse_p)

        self.is_meteor_body[sm] = ~is_wake
        self.is_meteor_wake[sm] = is_wake

        # Đổ bóng 3D: mặt hướng vào con mắt sáng ấm (vàng/hổ phách/san hô), mặt ngoài lạnh (sapphire/tím)!
        rc_nrm = -rock_center / (np.linalg.norm(rock_center, axis=1, keepdims=True) + 1e-5)
        off_nrm = np.linalg.norm(off_rot, axis=1) + 1e-5
        n_dot_eye = np.sum(off_rot * rc_nrm, axis=1) / off_nrm
        lit = np.clip((n_dot_eye + 0.38) / 1.18, 0.0, 1.0)

        hs = b.rock_hue_shift[rid]
        c_warm = mix_vec(Palette.SOLAR_GOLD, Palette.ROSE_FIRE, hs * 0.72)
        c_warm = mix_vec(c_warm, Palette.CREAM_GOLD, (np.power(lit, 2.2) * 0.48)[:, None])
        c_cool = mix_vec(Palette.DEEP_SAPPHIRE, Palette.VIOLET, hs * 0.85)
        c_rock = mix_vec(c_cool, c_warm, np.power(lit, 0.90))
        c_wake = mix_vec(Palette.AMBER, Palette.ORCHID, hs * 0.75)
        self.col[sm] = np.where(is_wake[:, None], c_wake, c_rock)

        m_birth = birth_mask_vec(b.rock_birth[rid], belt_vis, feather=0.18)
        m_shimmer = 0.84 + 0.16 * np.sin(sim_time * 1.4 + b.rock_phase[rid])
        bri_body = (0.42 + 0.82 * np.power(lit, 0.95)) * m_shimmer
        bri_wake = (0.28 + 0.36 * (1.0 - b.meteor_wake_lag / 0.145)) * m_shimmer
        bri_m = np.where(is_wake, bri_wake, bri_body) * m_birth

        if collapse_p > 0.0:
            bri_m *= np.clip(1.0 - (collapse_p - 0.65) * 2.8, 0.0, 1.0)

        self.bri[sm] = bri_m
        # Nhấn sáng nhẹ đúng ở cạnh đá quay về con mắt
        self.glow_w[sm] = np.where(is_wake, 0.10, 0.10 + 0.24 * np.power(lit, 1.8))

    def _compute_code_spiral_galaxy(self, t: float, sim_time: float) -> None:
        """
        21.1s -> 36.2s:
        100% BÚNG RA TỪ KÝ TỰ CODE (ZERO mây nhựa!)
        - 20.800 hạt thân nhánh (5 sợi bện mỗi nhánh) + 5.200 hạt sống lưng tia -> DÀY ĐẶN HƠN!
        - Nhấn sáng nhẹ trên lõi sống lưng (chói thêm 1 chút xíu xíu thôi, vẫn sang & sâu!).
        """
        c = self.cfg
        b = self.bank
        sg = b.s_gal
        st = b.s_tendril
        v = t - c.t_bang

        swirl_rot = self._sample_swirl(v)
        self.swirl_rot_now = swirl_rot

        arm_reach = smootherstep(1.05, 7.00, v)
        arm_density = smootherstep(1.15, 8.00, v)
        outflow = smootherstep(11.40, 15.00, v)
        fade_out = 1.0 - smootherstep(12.20, 15.05, v)

        # --- A) HẠT NỔ ĐA SẮC (10%) ---
        blast_exp = ease_out_expo(clamp(v / 2.8, 0.0, 1.0))
        r_blast = (0.4 + 21.8 * blast_exp) * (0.65 + 0.35 * b.gal_burst_v)
        pos_blast = b.gal_burst_dir * r_blast[:, None]
        blast_fade = smoothstep(0.0, 0.14, v) * math.exp(-max(0.0, v - 0.15) * 0.94)

        # --- B) 4 NHÁNH THIÊN HÀ CODE DÀY ĐẶN (5 sợi bện + 3 tầng) ---
        arm_base = b.gal_arm.astype(np.float32) * (0.5 * math.pi)
        u_g = b.gal_u
        r_root = max(0.84, self.eye_iris_r * 1.04)
        r_gal_target = r_root + u_g * (c.r_galaxy_max - r_root) * b.gal_r_mult
        r_now = r_gal_target * (1.0 + 0.42 * (outflow ** 1.35))

        spiral_twist = lerp(1.74, 2.28, arm_reach) * np.power(u_g, 0.86)
        tier_sub_off = np.where(b.gal_tier == 1, b.gal_sub_arm * (0.068 + 0.145 * np.power(u_g, 0.82)), 0.0)
        # Nới độ dày tia lên vừa phải (hết slim mà vẫn chừa rãnh tối rõ giữa 4 nhánh!)
        spread_scale = np.where(
            b.gal_tier == 0,
            0.038 + 0.070 * np.power(u_g, 0.86),
            np.where(
                b.gal_tier == 1,
                0.056 + 0.125 * np.power(u_g, 0.84),
                0.102 + 0.250 * np.power(u_g, 0.90),
            ),
        )
        ang_now = arm_base + swirl_rot - spiral_twist + tier_sub_off + (spread_scale + 0.11 * outflow) * b.gal_spread

        ax = self.look_x + r_now * np.cos(ang_now) + b.gal_burst_dir[:, 0] * (1.2 * (outflow ** 1.3))
        ay = self.look_y + r_now * np.sin(ang_now) + b.gal_burst_dir[:, 1] * (1.2 * (outflow ** 1.3))
        az = b.gal_z * (1.0 + 0.55 * outflow)
        pos_arm = np.stack([ax, ay, az], axis=1).astype(np.float32)

        is_blast = b.gal_is_blast
        self.pos[sg] = np.where(is_blast[:, None], pos_blast, pos_arm)
        self.is_code_particle[sg] = True

        tan_dir = np.stack([-np.sin(ang_now), np.cos(ang_now), np.zeros_like(ang_now)], axis=1).astype(np.float32)
        self.vel_dir[sg] = np.where(is_blast[:, None], b.gal_burst_dir, tan_dir).astype(np.float32)

        streak_blast = (1.45 * math.exp(-v * 1.15) + 0.22) * b.gal_burst_v
        streak_arm = np.where(b.gal_tier == 0, 0.54, 0.36) * (1.0 - 0.25 * outflow) * (0.45 + 0.55 * arm_reach)
        self.streak_len[sg] = np.where(is_blast, streak_blast, streak_arm)

        arm_rgb = Palette.ARM_COLORS[b.gal_arm]
        arm_out_rgb = Palette.ARM_OUTER_COLORS[b.gal_arm]
        c_arm = mix_vec(arm_rgb, arm_out_rgb, smoothstep_vec(0.28, 0.90, u_g) * 0.72)
        # Nhấn ánh trắng ấm nhẹ dọc sống lưng nhánh (tier 0) -> lấp lánh rõ nét hơn!
        is_spine = (b.gal_tier == 0).astype(np.float32)
        c_arm = mix_vec(c_arm, Palette.WHITE_HOT, (is_spine * 0.32)[:, None])
        c_blast = mix_vec(Palette.CREAM_GOLD, arm_rgb, smoothstep(0.0, 1.4, v) * 0.78)
        self.col[sg] = np.where(is_blast[:, None], c_blast, c_arm)

        g_reach = reach_mask_vec(u_g, arm_reach, feather=0.20)
        g_birth = birth_mask_vec(b.gal_birth, arm_density, feather=0.18)
        root_taper = 0.38 + 0.62 * smoothstep_vec(0.0, 0.22, u_g)
        tip_glow = (
            np.exp(-((u_g - arm_reach * 1.02) / 0.08) ** 2)
            * 0.40
            * (1.0 - arm_reach)
            * smoothstep(0.06, 0.30, arm_reach)
        )
        tier_bri = np.where(b.gal_tier == 0, 1.22, np.where(b.gal_tier == 1, 0.76, 0.40))
        pulse_wave = 0.80 + 0.20 * np.sin(u_g * 12.0 - sim_time * 3.8 + b.gal_sub_arm * 1.6)
        bri_arm = (tier_bri + tip_glow) * pulse_wave * root_taper * g_reach * g_birth * fade_out
        bri_blast = 1.12 * blast_fade * (0.6 + 0.4 * b.gal_burst_v)
        self.bri[sg] = np.where(is_blast, bri_blast, bri_arm)

        # Hào quang nhấn sáng nhẹ đúng vào lõi sống lưng (0.19 -> 0.42), rìa vẫn gọn nét!
        self.glow_w[sg] = np.where(
            is_blast,
            0.18,
            np.where(b.gal_tier == 0, 0.42, np.where(b.gal_tier == 1, 0.20, 0.13)),
        )

        # --- C) 20 SỢI TIA SỐNG LƯNG DÀY & RỰC NHẸ ---
        tu = b.tendril_u
        self.tendril_u_active[st] = tu
        self.is_code_particle[st] = True
        t_arm_base = b.tendril_arm.astype(np.float32) * (0.5 * math.pi)
        t_ray_off = (b.tendril_sub.astype(np.float32) - 2.0) * 0.085
        t_root_r = self.eye_iris_r * 0.96
        tr = t_root_r + tu * (20.8 + 2.2 * outflow)
        t_twist = lerp(1.70, 2.24, arm_reach) * np.power(tu, 0.86)
        t_ang = t_arm_base + swirl_rot - t_twist + t_ray_off * (0.38 + 0.80 * tu) + b.tendril_spread * (0.022 + 0.048 * tu)

        tx = self.look_x + tr * np.cos(t_ang)
        ty = self.look_y + tr * np.sin(t_ang)
        tz = -0.06 + tu * 0.22
        self.pos[st] = np.stack([tx, ty, tz], axis=1).astype(np.float32)
        self.vel_dir[st] = np.stack([-np.sin(t_ang), np.cos(t_ang), np.zeros_like(t_ang)], axis=1).astype(np.float32)
        self.streak_len[st] = 0.58 * (1.0 - 0.20 * tu) * (0.4 + 0.6 * arm_reach)

        t_arm_rgb = mix_vec(
            Palette.ARM_COLORS[b.tendril_arm],
            Palette.ARM_OUTER_COLORS[b.tendril_arm],
            smoothstep_vec(0.32, 0.95, tu) * 0.68,
        )
        t_arm_rgb = mix_vec(t_arm_rgb, Palette.WHITE_HOT, 0.26)
        t_reach = reach_mask_vec(tu, smootherstep(0.95, 6.20, v), feather=0.18)
        t_birth = birth_mask_vec(b.tendril_birth, smootherstep(1.05, 7.00, v), feather=0.16)
        t_root_soft = 0.40 + 0.60 * smoothstep_vec(0.0, 0.20, tu)
        pulse_flow = 0.74 + 0.26 * np.sin(tu * 13.0 - sim_time * 5.8 + b.tendril_phase)
        self.col[st] = t_arm_rgb
        self.bri[st] = (1.12 - 0.20 * tu) * t_root_soft * pulse_flow * t_reach * t_birth * fade_out
        self.glow_w[st] = 0.36

    def _compute_cosmic_eye(self, t: float, sim_time: float, cam: Camera3D) -> None:
        b = self.bank
        si = b.s_iris
        ssc = b.s_sclera
        sld = b.s_lid
        sgl = b.s_glint

        if self.eye_gain <= 0.01 or self.eye_openness <= 0.02:
            self.bri[si] = 0.0
            self.bri[ssc] = 0.0
            self.bri[sld] = 0.0
            self.bri[sgl] = 0.0
            return

        r_iris = self.eye_iris_r
        r_pup = max(0.06, self.eye_pupil_r)
        slit_sx = max(0.16, self.eye_pupil_slit_x)
        open_amt = self.eye_openness
        lx, ly = self.look_x, self.look_y

        def quad_color_at(ang_arr: np.ndarray) -> np.ndarray:
            rel = ang_arr - self.swirl_rot_now
            w0 = np.power(np.maximum(0.0, np.cos(rel)), 2.2)
            w1 = np.power(np.maximum(0.0, np.cos(rel - 0.5 * math.pi)), 2.2)
            w2 = np.power(np.maximum(0.0, np.cos(rel - math.pi)), 2.2)
            w3 = np.power(np.maximum(0.0, np.cos(rel - 1.5 * math.pi)), 2.2)
            ws = (w0 + w1 + w2 + w3) + 1e-5
            return (
                w0[:, None] * Palette.ARM_COLORS[0]
                + w1[:, None] * Palette.ARM_COLORS[1]
                + w2[:, None] * Palette.ARM_COLORS[2]
                + w3[:, None] * Palette.ARM_COLORS[3]
            ) / ws[:, None]

        # 1) Vân năng lượng trong hốc mắt trái/phải
        sc_u = b.sclera_u
        sc_side = b.sclera_side
        sc_x = lx * 0.35 + sc_side * (r_iris * 0.90 + sc_u * (self.eye_rx * 1.08 - r_iris * 0.90))
        u_sc_lid = np.clip(sc_x / max(1e-3, self.eye_rx * 1.06), -1.0, 1.0)
        sc_max_h = self.eye_ry * np.power(np.maximum(0.0, 1.0 - u_sc_lid * u_sc_lid), 0.76) * open_amt
        sc_y = b.sclera_v * sc_max_h * 0.88 + 0.05 * np.sin(sc_u * 6.0 - sim_time * 3.0 + b.sclera_phase)
        sc_ang = np.arctan2(sc_y - ly, sc_x - lx)

        if self.iris_quad_mix > 0.05:
            c_sc = mix_vec(Palette.INDIGO, quad_color_at(sc_ang), 0.76)
        else:
            c_sc = mix_vec(self.eye_tint, Palette.AMBER, smoothstep_vec(0.25, 0.95, sc_u))
            c_sc = mix_vec(c_sc, Palette.ICE_BLUE, (np.exp(-sc_u * 3.5) * 0.25)[:, None])
        sc_wave = 0.65 + 0.35 * np.sin(sc_u * 9.0 - sim_time * 4.2 + b.sclera_phase)
        sc_vis = (np.abs(u_sc_lid) < 0.995) & (sc_max_h > 0.05)
        bri_sc = (0.30 + 0.42 * (1.0 - sc_u * 0.42)) * sc_wave * self.eye_gain * (1.0 - 0.40 * np.abs(b.sclera_v))
        self.pos[ssc] = self._eye_to_world(sc_x, sc_y, np.full_like(sc_x, -0.10), cam)
        self.col[ssc] = c_sc
        self.bri[ssc] = np.where(sc_vis, bri_sc, 0.0)
        self.glow_w[ssc] = b.base_glow_weight[ssc] + 0.04 * self.scene2_accent
        self.streak_len[ssc] = 0.14 * self.eye_openness
        self.vel_dir[ssc] = self._eye_dir_to_world(sc_side, np.zeros_like(sc_side), np.zeros_like(sc_side), cam)

        # 2) Mống mắt vân sợi hướng tâm + nhấn hào quang collarette
        th = b.iris_theta
        ct, st_a = np.cos(th), np.sin(th)
        a_p = r_pup * slit_sx
        b_p = r_pup
        r_edge = (a_p * b_p) / np.sqrt(np.maximum(1e-5, (b_p * ct) ** 2 + (a_p * st_a) ** 2))
        span = np.maximum(0.02, r_iris - r_edge)
        r_i = r_edge + b.iris_u * span + b.iris_fiber_jit

        ix = lx + ct * r_i
        iy = ly + st_a * r_i
        u_lid = np.clip((ix - lx * 0.18) / max(1e-3, self.eye_rx), -1.0, 1.0)
        lid_h = self.eye_ry * np.power(np.maximum(0.0, 1.0 - u_lid * u_lid), 0.78) * open_amt
        visible_iris = (np.abs(u_lid) < 0.995) & (np.abs(iy) < lid_h * 0.99)

        fibers = 0.5 + 0.5 * np.sin(th * 42.0 + 2.5 * np.sin(th * 7.0 + b.iris_u * 4.5) + sim_time * 0.75)
        crypts = 0.5 + 0.5 * np.cos(th * 18.0 - b.iris_u * 9.5 - sim_time * 0.40)
        fiber_den = 0.24 + 0.76 * np.power(fibers, 1.55) * (0.48 + 0.52 * crypts)

        collarette = np.exp(-((b.iris_u - 0.10) / 0.075) ** 2)
        pupil_feather = smoothstep_vec(0.0, 0.12, b.iris_u)
        limbus = smoothstep_vec(0.82, 1.0, b.iris_u)

        c_mid = self.eye_tint
        c_outer = mix_vec(Palette.INDIGO, Palette.DEEP_SAPPHIRE, 0.55)
        c_inner = Palette.CREAM_GOLD
        if t < self.cfg.t_eye_end:
            c_inner = mix_vec(Palette.CREAM_GOLD, Palette.ICE_BLUE, 0.36)
            c_outer = Palette.DEEP_SAPPHIRE
        elif self.cfg.t_collapse_start <= t < self.cfg.t_bang:
            c_inner = Palette.CREAM_GOLD
            c_outer = Palette.CRIMSON

        c_iris = mix_vec(c_inner, c_mid, smoothstep_vec(0.0, 0.44, b.iris_u))
        c_iris = mix_vec(c_iris, c_outer, smoothstep_vec(0.62, 1.0, b.iris_u))
        if self.iris_quad_mix > 0.01:
            c_iris = mix_vec(c_iris, quad_color_at(th), smoothstep_vec(0.06, 0.62, b.iris_u) * self.iris_quad_mix)
        c_iris = mix_vec(c_iris, Palette.WHITE_HOT, (collarette * (0.30 + 0.08 * self.scene2_accent))[:, None])

        tw_i = 0.86 + 0.14 * np.sin(sim_time * 3.0 + b.iris_phase)
        bri_i = (
            (0.46 + 0.90 * fiber_den + (0.44 + 0.14 * self.scene2_accent) * collarette)
            * (0.42 + 0.58 * pupil_feather)
            * (1.0 - 0.18 * limbus)
            * tw_i
            * self.eye_gain
        )
        self.pos[si] = self._eye_to_world(ix, iy, np.full_like(ix, -0.14), cam)
        self.col[si] = c_iris
        self.bri[si] = np.where(visible_iris, bri_i, 0.0)
        self.glow_w[si] = b.base_glow_weight[si] + collarette * (0.26 + 0.10 * self.scene2_accent)
        self.streak_len[si] = 0.0

        # 3) Mí mắt vuốt dài + nhấn hào quang đỉnh mí
        lu = b.lid_u
        u_clamp = np.clip(lu, -1.0, 1.0)
        arch = np.power(np.maximum(0.0, 1.0 - u_clamp * u_clamp), 0.78)
        ex = lu * self.eye_rx
        wing_tail = np.maximum(0.0, np.abs(lu) - 0.96)
        wing_lift = wing_tail ** 1.35 * (0.28 * b.lid_side + 0.16 * math.sin(sim_time * 1.3))
        ey = b.lid_side * self.eye_ry * arch * open_amt + b.lid_thick + wing_lift

        center_sharp = np.exp(-(lu * lu) * 1.8)
        corner_mist = smoothstep_vec(0.68, 1.46, np.abs(lu))
        if self.iris_quad_mix > 0.05:
            c_lid = mix_vec(quad_color_at(np.arctan2(ey, ex)), Palette.CREAM_GOLD, (center_sharp * 0.34)[:, None])
        else:
            c_lid = mix_vec(Palette.CREAM_GOLD, self.eye_tint, smoothstep_vec(0.0, 0.65, np.abs(lu)))
            c_lid = mix_vec(c_lid, Palette.AMBER, (corner_mist * 0.55)[:, None])
        c_lid = mix_vec(c_lid, Palette.WHITE_HOT, (center_sharp * 0.30 * (b.lid_side > 0).astype(np.float32))[:, None])
        tw_l = 0.84 + 0.16 * np.sin(sim_time * 2.8 + b.lid_phase)
        bri_l = (0.64 + 0.86 * center_sharp) * (1.0 - 0.36 * corner_mist) * tw_l * self.eye_gain

        self.pos[sld] = self._eye_to_world(ex, ey, np.full_like(ex, -0.20), cam)
        self.col[sld] = c_lid
        self.bri[sld] = bri_l
        self.glow_w[sld] = b.base_glow_weight[sld] + center_sharp * (0.22 + 0.08 * self.scene2_accent)
        self.streak_len[sld] = 0.20 * corner_mist
        self.vel_dir[sld] = self._eye_dir_to_world(np.sign(lu), np.zeros_like(lu), np.zeros_like(lu), cam)

        # 4) Ánh phản chiếu giác mạc
        g_main = b.glint_is_main
        arc_ang = np.where(g_main, 2.38 + b.glint_t * 0.42, -0.68 + b.glint_t * 0.24)
        arc_rad = np.where(g_main, r_iris * 0.68, r_iris * 0.72) + b.glint_j
        gx_c = lx + np.cos(arc_ang) * arc_rad
        gy_c = ly + np.sin(arc_ang) * arc_rad
        u_g = np.clip(gx_c / max(1e-3, self.eye_rx), -1.0, 1.0)
        lid_hg = self.eye_ry * np.power(np.maximum(0.0, 1.0 - u_g * u_g), 0.78) * open_amt
        gl_vis = np.abs(gy_c) < lid_hg * 0.94

        c_gl = np.where(g_main[:, None], Palette.ICE_BLUE[None, :], Palette.CREAM_GOLD[None, :])
        taper = np.exp(-(b.glint_t ** 2) * 2.5)
        bri_gl = taper * np.where(g_main, 1.22, 0.60) * self.eye_gain * smoothstep(0.32, 0.75, open_amt)
        self.pos[sgl] = self._eye_to_world(gx_c, gy_c, np.full_like(gx_c, -0.25), cam)
        self.col[sgl] = c_gl
        self.bri[sgl] = np.where(gl_vis, bri_gl, 0.0)
        self.glow_w[sgl] = b.base_glow_weight[sgl] + np.where(g_main, 0.24, 0.08)
        self.streak_len[sgl] = 0.0

    def _compute_ambient_stars(self, t: float) -> None:
        b = self.bank
        sa = b.s_amb
        amb_pal = np.stack(
            [Palette.ICE_BLUE, Palette.CYAN, Palette.CREAM_GOLD, Palette.MAGENTA, Palette.VIOLET, Palette.WHITE_HOT],
            axis=0,
        )
        amb_gain = smoothstep(0.0, 1.0, t) * (1.0 - smoothstep(36.2, 37.8, t))
        self.pos[sa] = b.amb_pos
        self.col[sa] = amb_pal[b.amb_col_id]
        tw = 0.22 + 0.78 * (0.5 + 0.5 * np.sin(t * 2.6 + b.amb_twinkle))
        self.bri[sa] = tw * (0.16 + 0.48 * b.amb_size_bri) * amb_gain
        self.glow_w[sa] = b.base_glow_weight[sa]
        self.streak_len[sa] = 0.0

    def _assign_glyphs(self) -> None:
        b = self.bank
        a = self.atlas
        n = self.cfg.n_total
        out = np.zeros(n, dtype=np.int32)

        # 1) Bảng mịn tự nhiên cho đôi mắt & hạt bụi mở đầu
        g_score = np.power(np.clip(self.bri * 0.90, 0.0, 1.0), 0.74) + (b.glyph_rand - 0.5) * 0.16
        eye_pos = np.clip((g_score * (len(a.eye_ramp_idx) - 1)).astype(np.int32), 1, len(a.eye_ramp_idx) - 1)
        out[:] = a.eye_ramp_idx[eye_pos]

        # 2) Ký tự CODE thật cho vành đai, tia Bézier & 4 nhánh thiên hà
        cm = self.is_code_particle
        if np.any(cm):
            cb = self.bri[cm]
            cr = b.glyph_rand[cm]
            idx_low = a.code_low_idx[(cr * len(a.code_low_idx)).astype(np.int32) % len(a.code_low_idx)]
            idx_mid = a.code_mid_idx[(cr * len(a.code_mid_idx)).astype(np.int32) % len(a.code_mid_idx)]
            idx_hi = a.code_hi_idx[(cr * len(a.code_hi_idx)).astype(np.int32) % len(a.code_hi_idx)]
            out[cm] = np.where(cb < 0.34, idx_low, np.where(cb < 0.70, idx_mid, idx_hi))

        # 3) Ký tự đặc đậm riêng cho 78 tảng thiên thạch & mảnh vụn đuôi!
        mb = self.is_meteor_body
        if np.any(mb):
            mr = b.glyph_rand[mb]
            out[mb] = a.meteor_idx[(mr * len(a.meteor_idx)).astype(np.int32) % len(a.meteor_idx)]

        mw = self.is_meteor_wake
        if np.any(mw):
            wr = b.glyph_rand[mw]
            out[mw] = a.code_low_idx[(wr * len(a.code_low_idx)).astype(np.int32) % len(a.code_low_idx)]

        # 4) Sao nền tĩnh lặng
        sa = b.s_amb
        sr = b.glyph_rand[sa]
        sb = self.bri[sa]
        s_pos = np.clip(((sb * 0.95 + sr * 0.25) * (len(a.star_idx) - 1)).astype(np.int32), 0, len(a.star_idx) - 1)
        out[sa] = a.star_idx[s_pos]

        self.ch_idx = out

    def step(self, sim_time: float, cam: Camera3D, gaze_target: Tuple[float, float]) -> None:
        c = self.cfg
        b = self.bank
        t = sim_time % c.t_cycle
        self.phase_spec = find_phase(t, c.t_cycle)
        self.in_ring_mode = c.t_eye_end <= t < c.t_collapse_end
        self.scene2_accent = smoothstep(c.t_bang + 0.4, c.t_bang + 3.0, t) * (
            1.0 - smoothstep(c.t_outro - 1.2, c.t_outro + 0.8, t)
        )

        self._update_eye_state(t, sim_time, cam, gaze_target)
        self.streak_len[:] = 0.0
        self.glow_w[:] = b.base_glow_weight
        self.tendril_u_active[:] = 1.0
        self.is_code_particle[:] = False
        self.is_meteor_body[:] = False
        self.is_meteor_wake[:] = False

        self.code_wall_mix = 0.0
        self.code_slit_open = 0.0
        self.bang_age = t - c.t_bang if (c.t_bang <= t < c.t_bang + 3.2) else -1.0
        self.singularity_charge = (
            smoothstep(c.t_collapse_end, c.t_bang, t) if (c.t_collapse_end <= t < c.t_bang) else 0.0
        )
        self.flash_intensity = (
            0.24 * math.exp(-max(0.0, t - c.t_bang) * 4.4) if (c.t_bang <= t < c.t_bang + 1.2) else 0.0
        ) + 0.14 * gaussian_pulse(t, c.t_code_end, 0.22)
        self.flare_intensity = (
            0.40 * math.exp(-max(0.0, t - c.t_bang) * 2.2) if (c.t_bang <= t < c.t_bang + 2.0) else 0.0
        ) + 0.28 * self.singularity_charge + 0.18 * gaussian_pulse(t, c.t_code_end + 0.5, 0.85)
        self.aberration_px = (
            4.0 * math.exp(-max(0.0, t - c.t_bang) * 2.8) if (c.t_bang <= t < c.t_bang + 1.4) else 0.0
        )

        if t < c.t_drift_end:
            self._compute_drift(t, smoothstep(0.0, 0.35, t))

        elif t < c.t_code_end:
            self._compute_drift(t, 0.28)
            p_cw = (t - c.t_drift_end) / (c.t_code_end - c.t_drift_end)
            self.code_wall_mix = math.sin(min(1.0, p_cw * 1.15) * math.pi * 0.85)
            self.code_wall_shift = t * 16.0
            self.code_slit_open = ease_out_expo(max(0.0, (p_cw - 0.45) / 0.55))
            if p_cw > 0.52:
                self._compute_fabric(t, smoothstep(0.52, 1.0, p_cw))

        elif t < c.t_eye_end:
            self._compute_fabric(t, 1.0)
            self.bri[b.s_disk] = 0.0
            self.bri[b.s_lens] = 0.0
            self.bri[b.s_meteor] = 0.0
            self.bri[b.s_tendril] = 0.0

        elif t < c.t_disk_blend_end:
            acc_p = clamp((t - c.t_eye_end) / (c.t_disk_blend_end - c.t_eye_end), 0.0, 1.0)
            self._compute_fabric(t, 1.0 - smootherstep(0.04, 0.72, acc_p))
            self._compute_planetary_ring_and_rays(t, sim_time, cam, acc_p=acc_p)

        elif t < c.t_collapse_start:
            self.bri[b.s_fab] = 0.0
            self._compute_planetary_ring_and_rays(t, sim_time, cam, acc_p=1.0)

        elif t < c.t_collapse_end:
            self.bri[b.s_fab] = 0.0
            cp = clamp((t - c.t_collapse_start) / (c.t_collapse_end - c.t_collapse_start), 0.0, 1.0)
            self._compute_planetary_ring_and_rays(t, sim_time, cam, acc_p=1.0, collapse_p=cp)

        elif t < c.t_bang:
            self.bri[b.s_gal] = 0.0
            self.bri[b.s_tendril] = 0.0

        elif t < c.t_outro:
            self._compute_code_spiral_galaxy(t, sim_time)

        else:
            self.bri[b.s_gal] = 0.0
            self.bri[b.s_tendril] = 0.0

        self._compute_cosmic_eye(t, sim_time, cam)
        self._compute_ambient_stars(t)

        self.pupil_world_center = self._eye_to_world(
            np.array([self.look_x], dtype=np.float32),
            np.array([self.look_y], dtype=np.float32),
            np.array([-0.14], dtype=np.float32),
            cam,
        )[0]
        self.socket_world_center = self._eye_to_world(
            np.array([0.0], dtype=np.float32),
            np.array([0.0], dtype=np.float32),
            np.array([-0.14], dtype=np.float32),
            cam,
        )[0]

        tw = 0.88 + 0.12 * np.sin(sim_time * b.twinkle_speed + b.twinkle_phase)
        self.bri = np.clip(self.bri * tw, 0.0, 1.9)
        self.col = np.clip(self.col, 0.0, 1.0)
        self._assign_glyphs()


# ==============================================================================
# 7. BỘ DỰNG HÌNH — HÀO QUANG BÁM SÁT NÉT CODE & ÁNH SÁNG ĐÁ THIÊN THẠCH
# ==============================================================================
class CinematicRenderer:
    def __init__(self, cfg: SimConfig, atlas: GlyphAtlas) -> None:
        self.cfg = cfg
        self.atlas = atlas
        self.glow_enabled = True
        self.bloom_mode = 1
        self.brightness_mult = 1.06

        self.view_w = cfg.view_w
        self.view_h = cfg.view_h
        self.rows = cfg.rows
        self.cols = cfg.cols
        self.gw = cfg.glow_w
        self.gh = cfg.glow_h

        self.glyph_surf = pygame.Surface((self.view_w, self.view_h), depth=32)
        self.glow_surf = pygame.Surface((self.gw, self.gh), depth=32)
        self.final_surf = pygame.Surface((self.view_w, self.view_h), depth=32)
        self._inv_a = pygame.Surface((self.view_w, self.view_h), depth=32)
        self._inv_b = pygame.Surface((self.view_w, self.view_h), depth=32)
        self.vignette = self._build_vignette()

        self._gy = np.linspace(-1.0, 1.0, self.gh, dtype=np.float32)[:, None]
        self._gx = np.linspace(-1.0, 1.0, self.gw, dtype=np.float32)[None, :]
        self._aspect = self.gw / float(self.gh)

        rr = np.linspace(-1.0, 1.0, self.rows, dtype=np.float32)[:, None]
        cc = np.linspace(-1.0, 1.0, self.cols, dtype=np.float32)[None, :]
        self._grid_x = cc
        self._grid_y = rr
        self._col_base = np.arange(self.cols, dtype=np.int32)[None, :]

    def _build_vignette(self) -> pygame.Surface:
        w, h = self.view_w, self.view_h
        yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
        r2 = xx * xx * 0.48 + yy * yy * 0.54
        shade = np.clip(1.0 - 0.14 * np.power(np.clip(r2, 0.0, 2.0), 1.8), 0.86, 1.0)
        alpha = ((1.0 - shade) * 255.0).astype(np.uint8)
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 255))
        pygame.surfarray.pixels_alpha(surf)[:] = alpha.T
        return surf

    @staticmethod
    def _blur_sep(arr: np.ndarray, s: int) -> np.ndarray:
        out = arr * 0.46
        out[:, s:] += arr[:, :-s] * 0.27
        out[:, :-s] += arr[:, s:] * 0.27
        out2 = out * 0.46
        out2[s:, :] += out[:-s, :] * 0.27
        out2[:-s, :] += out[s:, :] * 0.27
        return out2

    def _stamp_code_tear(
        self,
        bri_grid: np.ndarray,
        rgb_grid: np.ndarray,
        idx_grid: np.ndarray,
        sim: CosmicEyeSimulation,
        t: float,
    ) -> None:
        mix = sim.code_wall_mix
        if mix <= 0.01:
            return
        shift_row = (np.sin(np.arange(self.rows, dtype=np.float32) * 0.55 + t * 20.0) * 6.0).astype(np.int32)
        shifted_cols = (self._col_base + int(sim.code_wall_shift) + shift_row[:, None]) % self.cols
        cw_chars = self.atlas.code_grid[np.arange(self.rows)[:, None], shifted_cols]

        slit_w = 0.34 * sim.code_slit_open
        slit_h = 0.22 * sim.code_slit_open
        u = np.clip(self._grid_x / max(0.04, slit_w), -1.0, 1.0)
        arch = np.power(np.maximum(0.0, 1.0 - u * u), 0.78) * slit_h
        dist_out = np.where(np.abs(u) < 0.99, np.abs(self._grid_y) - arch, 1.0)
        tear_mask = np.clip(dist_out * 14.0, 0.0, 1.0) if sim.code_slit_open > 0.01 else 1.0
        rim_glow = np.exp(-((dist_out - 0.02) / 0.065) ** 2) * sim.code_slit_open

        wave = 0.5 + 0.5 * np.sin((self._grid_x ** 2 + self._grid_y ** 2) * 14.0 - t * 18.0)
        cw_bri = mix * (0.48 + 0.46 * wave) * tear_mask + rim_glow * 1.10

        cw_col = np.zeros((self.rows, self.cols, 3), dtype=np.float32)
        cw_col[..., 0] = 0.44 + 0.50 * rim_glow + 0.16 * wave
        cw_col[..., 1] = 0.74 + 0.24 * rim_glow + 0.18 * wave
        cw_col[..., 2] = 0.96 + 0.04 * wave

        win = cw_bri > bri_grid
        bri_grid[win] = cw_bri[win]
        rgb_grid[win] = cw_col[win] * np.minimum(cw_bri[win] * self.brightness_mult, 0.96)[:, None]
        idx_grid[win] = cw_chars[win]

    def _accumulate_to_glow(
        self,
        r_acc: np.ndarray,
        g_acc: np.ndarray,
        b_acc: np.ndarray,
        sx: np.ndarray,
        sy: np.ndarray,
        rgb: np.ndarray,
        weight: np.ndarray,
    ) -> None:
        inv_s = 1.0 / self.cfg.glow_scale
        gx = (sx * inv_s).astype(np.int32)
        gy = (sy * inv_s).astype(np.int32)
        in_b = (gx >= 0) & (gx < self.gw) & (gy >= 0) & (gy < self.gh) & (weight > 0.003)
        if not np.any(in_b):
            return
        fi = gy[in_b] * self.gw + gx[in_b]
        w = weight[in_b]
        c = rgb[in_b]
        n_pix = self.gw * self.gh
        r_acc += np.bincount(fi, weights=c[:, 0] * w, minlength=n_pix)
        g_acc += np.bincount(fi, weights=c[:, 1] * w, minlength=n_pix)
        b_acc += np.bincount(fi, weights=c[:, 2] * w, minlength=n_pix)

    def _build_glow_layer(
        self,
        sim: CosmicEyeSimulation,
        cam: Camera3D,
        sx: np.ndarray,
        sy: np.ndarray,
        rel_z: np.ndarray,
        is_eye_front: np.ndarray,
        is_tendril: np.ndarray,
        eye_cx_px: float,
        eye_cy_px: float,
        sc_eye: float,
        sock_cx_px: float,
        sock_cy_px: float,
        sc_sock: float,
        valid: np.ndarray,
        occluded: np.ndarray,
    ) -> pygame.Surface:
        n_pix = self.gw * self.gh
        r_bg = np.zeros(n_pix, dtype=np.float32)
        g_bg = np.zeros(n_pix, dtype=np.float32)
        b_bg = np.zeros(n_pix, dtype=np.float32)

        r_fg = np.zeros(n_pix, dtype=np.float32)
        g_fg = np.zeros(n_pix, dtype=np.float32)
        b_fg = np.zeros(n_pix, dtype=np.float32)

        in_front = is_eye_front | (rel_z < -0.10) | (is_tendril & (sim.tendril_u_active <= 0.34))

        keep_bg = valid & (~occluded) & (~in_front) & (sim.bri > 0.025)
        w_bg = sim.bri[keep_bg] * sim.glow_w[keep_bg]
        self._accumulate_to_glow(r_bg, g_bg, b_bg, sx[keep_bg], sy[keep_bg], sim.col[keep_bg], w_bg)

        keep_fg = valid & (~occluded) & in_front & (sim.bri > 0.025)
        w_fg = sim.bri[keep_fg] * sim.glow_w[keep_fg]
        self._accumulate_to_glow(r_fg, g_fg, b_fg, sx[keep_fg], sy[keep_fg], sim.col[keep_fg], w_fg)

        st_mask = valid & (~occluded) & (sim.streak_len > 0.06) & (sim.bri > 0.05)
        if np.any(st_mask):
            idx_st = np.flatnonzero(st_mask)[::2]
            base_p = sim.pos[idx_st]
            vdir = sim.vel_dir[idx_st]
            slen = sim.streak_len[idx_st][:, None]
            scol = sim.col[idx_st]
            sbri = sim.bri[idx_st] * sim.glow_w[idx_st]
            front_st = in_front[idx_st]
            for frac, gain in ((0.30, 0.56), (0.64, 0.32)):
                trail_p = base_p - vdir * (slen * frac)
                tx, ty, _, _, tv = cam.project(trail_p, self.view_w, self.view_h)
                m_bg = tv & (~front_st)
                m_fg = tv & front_st
                self._accumulate_to_glow(r_bg, g_bg, b_bg, tx[m_bg], ty[m_bg], scol[m_bg], sbri[m_bg] * gain)
                self._accumulate_to_glow(r_fg, g_fg, b_fg, tx[m_fg], ty[m_fg], scol[m_fg], sbri[m_fg] * gain)

        bg_hdr = np.stack(
            [r_bg.reshape(self.gh, self.gw), g_bg.reshape(self.gh, self.gw), b_bg.reshape(self.gh, self.gw)],
            axis=-1,
        )
        bg_t = self._blur_sep(bg_hdr, 1)
        bg_m = self._blur_sep(bg_t, 2)
        bg_hdr = bg_hdr * 0.30 + bg_t * 0.56 + bg_m * 0.24

        fg_hdr = np.stack(
            [r_fg.reshape(self.gh, self.gw), g_fg.reshape(self.gh, self.gw), b_fg.reshape(self.gh, self.gw)],
            axis=-1,
        )
        fg_t = self._blur_sep(fg_hdr, 1)
        fg_m = self._blur_sep(fg_t, 2)
        fg_hdr = fg_hdr * 0.34 + fg_t * 0.58 + fg_m * 0.20

        g_px = (self._gx + 1.0) * 0.5 * self.view_w
        g_py = (self._gy + 1.0) * 0.5 * self.view_h
        s0, s1 = float(sim.eye_side[0]), -float(sim.eye_side[1])
        u0, u1 = float(sim.eye_up[0]), -float(sim.eye_up[1])

        if sim.eye_gain > 0.08 and sim.eye_openness > 0.14:
            dsx = g_px - sock_cx_px
            dsy = g_py - sock_cy_px
            rx = max(6.0, sim.eye_rx * sc_sock * 0.94)
            ry = max(4.0, sim.eye_ry * sim.eye_openness * sc_sock * 0.92)
            almond_d = np.sqrt(((dsx * s0 + dsy * s1) / rx) ** 2 + ((dsx * u0 + dsy * u1) / ry) ** 2)
            sock_clear = 0.08 + 0.92 * smoothstep_vec(0.76, 1.24, almond_d)
            bg_hdr *= sock_clear[..., None]

        if sim.eye_gain > 0.10 and sim.eye_openness > 0.18:
            dpx = g_px - eye_cx_px
            dpy = g_py - eye_cy_px
            a_p = max(2.0, sim.eye_pupil_r * sim.eye_pupil_slit_x * sc_eye)
            b_p = max(2.0, sim.eye_pupil_r * sc_eye)
            dp_n = np.sqrt(((dpx * s0 + dpy * s1) / a_p) ** 2 + ((dpx * u0 + dpy * u1) / b_p) ** 2)
            pupil_clear = 0.04 + 0.96 * smoothstep_vec(0.76, 1.30, dp_n)
            bg_hdr *= pupil_clear[..., None]
            fg_hdr *= pupil_clear[..., None]

        hdr = bg_hdr + fg_hdr

        eye_cx_n = (eye_cx_px / self.view_w) * 2.0 - 1.0
        eye_cy_n = (eye_cy_px / self.view_h) * 2.0 - 1.0
        dx = (self._gx - eye_cx_n) * self._aspect
        dy = self._gy - eye_cy_n
        dist = np.sqrt(dx * dx + dy * dy) + 1e-5

        if sim.eye_gain > 0.06:
            aura_r = (sim.eye_iris_r * sc_eye / self.view_h) * 1.98
            aura_gain = 0.14 + 0.04 * sim.scene2_accent
            aura = np.exp(-((dist - aura_r) / max(0.055, aura_r * 0.42)) ** 2) * (aura_gain * sim.eye_gain)
            hdr += aura[..., None] * sim.eye_tint[None, None, :]

        if sim.singularity_charge > 0.01:
            ch = sim.singularity_charge
            core = np.exp(-(dist / max(0.04, 0.18 - 0.12 * ch)) ** 2) * (2.0 * ch * ch)
            hdr += core[..., None] * Palette.CREAM_GOLD[None, None, :]

        if sim.bang_age >= 0.0:
            v = sim.bang_age
            ang = np.arctan2(dy, dx)
            turb = 0.022 * np.sin(ang * 7.0 + v * 8.0) + 0.014 * np.cos(ang * 13.0 - v * 6.0)
            d_t = dist + turb

            fireball = np.exp(-(d_t / (0.12 + v * 0.56)) ** 2) * (1.65 * math.exp(-v * 2.8))
            hdr += fireball[..., None] * Palette.CREAM_GOLD[None, None, :]

            r1 = 0.08 + v * 1.50
            w1 = np.exp(-((d_t - r1) / (0.036 + v * 0.045)) ** 2) * (1.40 * math.exp(-v * 1.38))
            r2 = max(0.0, (v - 0.14) * 1.25)
            w2 = np.exp(-((d_t - r2) / (0.042 + v * 0.05)) ** 2) * (1.08 * math.exp(-v * 1.20))
            r3 = max(0.0, (v - 0.28) * 1.00)
            w3 = np.exp(-((d_t - r3) / (0.048 + v * 0.055)) ** 2) * (0.85 * math.exp(-v * 1.08))

            hdr += w1[..., None] * mix_vec(Palette.CREAM_GOLD, Palette.SOLAR_GOLD, min(1.0, v * 0.7))[None, None, :]
            hdr += w2[..., None] * Palette.CYAN[None, None, :]
            hdr += w3[..., None] * Palette.MAGENTA[None, None, :]

        if sim.flare_intensity > 0.02:
            fl = sim.flare_intensity
            streak_y = np.exp(-((dy) / (0.018 + 0.012 * fl)) ** 2)
            streak_x = np.exp(-((dx) / (0.85 + 0.35 * fl)) ** 2)
            flare = streak_y * streak_x * fl * 0.72
            hdr += flare[..., None] * mix_vec(Palette.ICE_BLUE, Palette.CREAM_GOLD, 0.35)[None, None, :]

        # Nén mềm tanh — riêng cảnh 2 mở trần sáng nhẹ thêm chút xíu (0.84 -> 0.89)!
        hdr = np.maximum(0.0, hdr) * (self.brightness_mult + 0.06 * sim.scene2_accent)
        peak = np.max(hdr, axis=-1, keepdims=True)
        flash_boost = 0.08 * clamp(
            sim.singularity_charge + (math.exp(-max(0.0, sim.bang_age) * 2.6) if sim.bang_age >= 0.0 else 0.0),
            0.0,
            1.0,
        )
        cap = min(0.94, 0.84 + 0.05 * sim.scene2_accent + flash_boost)
        mapped_peak = cap * np.tanh(peak / cap)
        tone = hdr * (mapped_peak / (peak + 1e-5))
        sparkle = np.clip((peak - 1.75) / 3.2, 0.0, 0.18 + 0.04 * sim.scene2_accent)
        tone = tone * (1.0 - sparkle) + np.minimum(cap, peak) * sparkle
        lum = tone[..., 0:1] * 0.299 + tone[..., 1:2] * 0.587 + tone[..., 2:3] * 0.114
        sat = np.clip(lum + (tone - lum) * 1.22, 0.0, cap)
        u8 = np.clip(sat * 255.0, 0.0, 255.0).astype(np.uint8)

        ab = int(round(sim.aberration_px))
        if ab >= 1:
            u8_shift = u8.copy()
            u8_shift[..., 0] = np.roll(u8[..., 0], -ab, axis=1)
            u8_shift[..., 2] = np.roll(u8[..., 2], ab, axis=1)
            u8 = u8_shift

        pygame.surfarray.blit_array(self.glow_surf, np.ascontiguousarray(u8.transpose(1, 0, 2)))
        return self.glow_surf

    def _rasterize_glyphs(self, idx_grid: np.ndarray, rgb_grid: np.ndarray) -> None:
        rgb_u8 = np.clip(rgb_grid * 255.0, 0.0, 255.0).astype(np.uint16)
        masks_sel = self.atlas.masks[idx_grid].astype(np.uint16)
        out = ((masks_sel[..., None] * rgb_u8[:, :, None, None, :]) >> 8).astype(np.uint8)
        frame_wh = out.transpose(1, 3, 0, 2, 4).reshape(self.view_w, self.view_h, 3)
        pygame.surfarray.blit_array(self.glyph_surf, frame_wh)

    def render(self, sim: CosmicEyeSimulation, cam: Camera3D, sim_time: float) -> pygame.Surface:
        sx, sy, z, rel_z, valid = cam.project(sim.pos, self.view_w, self.view_h)

        ex_arr, ey_arr, ez_arr, _, _ = cam.project(sim.pupil_world_center[None, :], self.view_w, self.view_h)
        eye_cx_px, eye_cy_px, sc_eye = float(ex_arr[0]), float(ey_arr[0]), cam.fov / float(ez_arr[0])

        sx_arr, sy_arr, sz_arr, _, _ = cam.project(sim.socket_world_center[None, :], self.view_w, self.view_h)
        sock_cx_px, sock_cy_px, sc_sock = float(sx_arr[0]), float(sy_arr[0]), cam.fov / float(sz_arr[0])

        a_px = max(2.0, sim.eye_pupil_r * sim.eye_pupil_slit_x * sc_eye)
        b_px = max(2.0, sim.eye_pupil_r * sc_eye)

        b = sim.bank
        is_eye_front = np.zeros(self.cfg.n_total, dtype=bool)
        is_eye_front[b.s_iris] = True
        is_eye_front[b.s_sclera] = True
        is_eye_front[b.s_lid] = True
        is_eye_front[b.s_glint] = True

        is_tendril = np.zeros(self.cfg.n_total, dtype=bool)
        is_tendril[b.s_tendril] = True

        is_meteor = np.zeros(self.cfg.n_total, dtype=bool)
        if sim.in_ring_mode:
            is_meteor[b.s_meteor] = True

        s0, s1 = float(sim.eye_side[0]), -float(sim.eye_side[1])
        u0, u1 = float(sim.eye_up[0]), -float(sim.eye_up[1])

        dx_rel = sx - eye_cx_px
        dy_rel = sy - eye_cy_px
        dx_p = (dx_rel * s0 + dy_rel * s1) / a_px
        dy_p = (dx_rel * u0 + dy_rel * u1) / b_px
        in_pupil = (dx_p * dx_p + dy_p * dy_p) < 0.96

        dsx = sx - sock_cx_px
        dsy = sy - sock_cy_px
        rx_s = max(6.0, sim.eye_rx * sc_sock * 0.95)
        ry_s = max(4.0, sim.eye_ry * max(0.10, sim.eye_openness) * sc_sock * 0.94)
        almond_d = np.sqrt(((dsx * s0 + dsy * s1) / rx_s) ** 2 + ((dsx * u0 + dsy * u1) / ry_s) ** 2)

        eye_active = (sim.eye_gain > 0.08) & (sim.eye_openness > 0.14)
        # Thiên thạch bay phía trước mắt không bị đồng tử hay hốc mắt cắt lỗ!
        near_meteor = is_meteor & (rel_z < -2.0)
        occluded = eye_active & (~is_eye_front) & (~near_meteor) & (
            in_pupil
            | ((almond_d < 0.94) & (rel_z > -0.10) & ((~is_tendril) | (sim.tendril_u_active > 0.32)))
        )

        ci = (sx // self.cfg.cell_w).astype(np.int32)
        ri = (sy // self.cfg.cell_h).astype(np.int32)
        keep = valid & (~occluded) & (sim.bri > 0.025) & (ci >= 0) & (ci < self.cols) & (ri >= 0) & (ri < self.rows)

        bri_flat = np.zeros(self.rows * self.cols, dtype=np.float32)
        rgb_flat = np.zeros((self.rows * self.cols, 3), dtype=np.float32)
        idx_flat = np.zeros(self.rows * self.cols, dtype=np.int32)

        if np.any(keep):
            depth_gain = np.clip(22.0 / np.maximum(2.5, z[keep]), 0.56, 1.32)
            p_bri = sim.bri[keep] * depth_gain * (self.brightness_mult + 0.05 * sim.scene2_accent)

            t_launch = is_tendril[keep] & (sim.tendril_u_active[keep] <= 0.30)
            front_ring = (~is_eye_front[keep]) & (rel_z[keep] < -0.25) & (almond_d[keep] > 0.85)
            m_front = near_meteor[keep]
            sort_key = p_bri + np.where(
                m_front,
                11.8,
                np.where(t_launch, 11.4, np.where(front_ring, 11.0, np.where(is_eye_front[keep], 10.0, 0.0))),
            )
            order = np.argsort(sort_key)
            cell_ids = (ri[keep] * self.cols + ci[keep])[order]
            b_sorted = p_bri[order]
            bri_flat[cell_ids] = b_sorted
            b_lift = np.minimum(np.power(np.maximum(0.0, b_sorted), 0.82) * 0.99, 0.97)
            rgb_flat[cell_ids] = sim.col[keep][order] * b_lift[:, None]
            idx_flat[cell_ids] = sim.ch_idx[keep][order]

        bri_grid = bri_flat.reshape(self.rows, self.cols)
        rgb_grid = rgb_flat.reshape(self.rows, self.cols, 3)
        idx_grid = idx_flat.reshape(self.rows, self.cols)
        self._stamp_code_tear(bri_grid, rgb_grid, idx_grid, sim, sim_time % self.cfg.t_cycle)

        self._rasterize_glyphs(idx_grid, rgb_grid)

        if self.glow_enabled:
            g_small = self._build_glow_layer(
                sim, cam, sx, sy, rel_z, is_eye_front, is_tendril,
                eye_cx_px, eye_cy_px, sc_eye,
                sock_cx_px, sock_cy_px, sc_sock,
                valid, occluded,
            )
            g_up = pygame.transform.smoothscale(g_small, (self.view_w, self.view_h))
            self._inv_a.fill((255, 255, 255))
            self._inv_a.blit(g_up, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
            self._inv_b.fill((255, 255, 255))
            self._inv_b.blit(self.glyph_surf, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
            self._inv_a.blit(self._inv_b, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
            self.final_surf.fill((255, 255, 255))
            self.final_surf.blit(self._inv_a, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
        else:
            self.final_surf.fill(Palette.BG_SPACE)
            self.final_surf.blit(self.glyph_surf, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        # Bloom tinh tế — riêng cảnh 2 nhấn sáng thêm một chút xíu xíu
        if self.bloom_mode >= 1:
            b_s = pygame.transform.smoothscale(self.final_surf, (max(1, self.view_w // 4), max(1, self.view_h // 4)))
            s2 = sim.scene2_accent
            if self.bloom_mode == 2:
                gain = (int(48 + 16 * s2), int(42 + 15 * s2), int(62 + 18 * s2))
            else:
                gain = (int(28 + 16 * s2), int(25 + 14 * s2), int(36 + 20 * s2))
            b_s.fill(gain, special_flags=pygame.BLEND_RGB_MULT)
            b_up = pygame.transform.smoothscale(b_s, (self.view_w, self.view_h))
            self.final_surf.blit(b_up, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        if sim.flash_intensity > 0.02:
            f = int(clamp(sim.flash_intensity * 95.0 * self.brightness_mult, 0, 36))
            flash_surf = pygame.Surface((self.view_w, self.view_h))
            flash_surf.fill((f, int(f * 0.94), int(min(255, f * 1.05))))
            self.final_surf.blit(flash_surf, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        self.final_surf.blit(self.vignette, (0, 0))
        return self.final_surf


# ==============================================================================
# 8. ỨNG DỤNG CHÍNH & THANH TIMELINE
# ==============================================================================
class CosmicEyeApp:
    def __init__(self, cfg: SimConfig) -> None:
        self.cfg = cfg
        pygame.init()
        pygame.display.set_caption("blackhole.py — Meteorite Belt & Code Galaxy v6")
        self.fullscreen = False
        self.screen = pygame.display.set_mode((cfg.width, cfg.height))
        self.clock = pygame.time.Clock()

        mono = ["consolas", "dejavusansmono", "menlo", "liberationmono", "couriernew"]
        self.hud_font = pygame.font.SysFont(mono, 13)
        self.help_font = pygame.font.SysFont(mono, 12)

        self.atlas = GlyphAtlas(cfg.cell_w, cfg.cell_h, cfg.rows, cfg.cols)
        self.sim = CosmicEyeSimulation(cfg, self.atlas)
        self.camera = Camera3D(cfg.fov)
        self.renderer = CinematicRenderer(cfg, self.atlas)

        self.running = True
        self.paused = False
        self.show_help = False
        self.sim_time = 0.0
        self._scrubbing = False
        self._last_mouse_move = 0.0
        self._mouse_gaze: Tuple[float, float] = (0.0, 0.0)
        self._status_toast: Optional[Tuple[str, float]] = None

    def _toast(self, message: str, duration: float = 1.6) -> None:
        self._status_toast = (message, time.perf_counter() + duration)

    def _toggle_fullscreen(self) -> None:
        self.fullscreen = not self.fullscreen
        flags = pygame.FULLSCREEN | pygame.SCALED if self.fullscreen else 0
        self.screen = pygame.display.set_mode((self.cfg.width, self.cfg.height), flags)

    def _scrub_to_x(self, mx: int) -> None:
        ratio = clamp(mx / max(1, self.cfg.width), 0.0, 0.999)
        self.sim_time = ratio * self.cfg.t_cycle

    def _handle_key(self, key: int, mods: int) -> None:
        c = self.cfg
        if key == pygame.K_ESCAPE:
            self.running = False
        elif key == pygame.K_SPACE:
            self.paused = not self.paused
        elif key == pygame.K_r:
            self.sim_time = 0.0
            self.camera.reset()
            self._toast("Reset timeline & camera")
        elif key == pygame.K_LEFT:
            step = 0.25 if (mods & pygame.KMOD_SHIFT) else 1.5
            self.sim_time = (self.sim_time - step) % c.t_cycle
        elif key == pygame.K_RIGHT:
            step = 0.25 if (mods & pygame.KMOD_SHIFT) else 1.5
            self.sim_time = (self.sim_time + step) % c.t_cycle
        elif key == pygame.K_UP:
            self.renderer.brightness_mult = clamp(self.renderer.brightness_mult + 0.10, 0.45, 1.80)
            self._toast(f"Brightness: {int(self.renderer.brightness_mult * 100)}%")
        elif key == pygame.K_DOWN:
            self.renderer.brightness_mult = clamp(self.renderer.brightness_mult - 0.10, 0.45, 1.80)
            self._toast(f"Brightness: {int(self.renderer.brightness_mult * 100)}%")
        elif key == pygame.K_b:
            self.renderer.bloom_mode = (self.renderer.bloom_mode + 1) % 3
            self._toast(f"Bloom: {('OFF', 'SOFT', 'CINEMA')[self.renderer.bloom_mode]}")
        elif key == pygame.K_g:
            self.renderer.glow_enabled = not self.renderer.glow_enabled
            self._toast(f"Tight Halo: {'ON' if self.renderer.glow_enabled else 'OFF'}")
        elif key == pygame.K_e:
            modes = ("auto", "slit", "round")
            self.sim.slit_mode = modes[(modes.index(self.sim.slit_mode) + 1) % 3]
            self._toast(f"Pupil shape: {self.sim.slit_mode.upper()}")
        elif key == pygame.K_m:
            self.sim.gaze_enabled = not self.sim.gaze_enabled
            self._toast(f"Eye gaze track: {'ON' if self.sim.gaze_enabled else 'AUTO'}")
        elif key == pygame.K_d:
            self.sim.doppler_enabled = not self.sim.doppler_enabled
            self._toast(f"Doppler beaming: {'ON' if self.sim.doppler_enabled else 'OFF'}")
        elif key == pygame.K_c:
            self.camera.auto_mode = not self.camera.auto_mode
            if not self.camera.auto_mode:
                self.camera.user_yaw = self.camera.yaw
                self.camera.user_pitch = self.camera.pitch
                self.camera.user_roll = self.camera.roll
                self.camera.user_distance = self.camera.distance
            self._toast(f"Camera: {'AUTO' if self.camera.auto_mode else 'MANUAL'}")
        elif key == pygame.K_h:
            self.show_help = not self.show_help
        elif key == pygame.K_F11:
            self._toggle_fullscreen()
        elif key == pygame.K_s:
            fname = f"cosmic_eye_{self.sim_time % c.t_cycle:05.2f}s.png"
            pygame.image.save(self.screen, fname)
            self._toast(f"Saved {fname}", 2.2)
        else:
            key_name = pygame.key.name(key)
            for spec in PHASE_SPECS:
                if spec.hotkey == key_name:
                    self.sim_time = spec.start + 0.05
                    self._toast(f"Phase {spec.name} ({spec.start:.1f}s)")
                    break

    def _draw_hud(self, fps_val: float) -> None:
        c = self.cfg
        bar_y = c.height - c.bar_height
        pygame.draw.rect(self.screen, (10, 12, 20), (0, bar_y, c.width, c.bar_height))
        pygame.draw.line(self.screen, (36, 44, 62), (0, bar_y), (c.width, bar_y), 1)

        prog_ratio = (self.sim_time % c.t_cycle) / c.t_cycle
        pygame.draw.rect(self.screen, (26, 32, 48), (0, bar_y, c.width, 4))
        pygame.draw.rect(self.screen, (244, 186, 76), (0, bar_y, int(c.width * prog_ratio), 4))
        for spec in PHASE_SPECS:
            tx = int((spec.start / c.t_cycle) * c.width)
            pygame.draw.line(self.screen, (98, 110, 132), (tx, bar_y), (tx, bar_y + 5), 1)

        cam_tag = "3D auto" if self.camera.auto_mode else "3D free"
        t_cur = self.sim_time % c.t_cycle
        state = " | PAUSED" if self.paused else ""
        text_left = (
            f"Run: meteor_v6   |   particles {c.n_total}   |   {cam_tag}   |   "
            f"{fps_val:.0f} fps   |   {self.sim.phase_spec.name}   |   t={t_cur:05.2f}s{state}"
        )
        self.screen.blit(self.hud_font.render(text_left, True, (198, 208, 226)), (12, bar_y + 13))
        hint = "Up/Dn: bright  B: bloom  G: halo  H: help"
        surf_r = self.hud_font.render(hint, True, (132, 144, 168))
        self.screen.blit(surf_r, (c.width - surf_r.get_width() - 12, bar_y + 13))

        if self._status_toast is not None:
            msg, exp = self._status_toast
            if time.perf_counter() < exp:
                ts = self.help_font.render(msg, True, (248, 218, 138))
                pad = pygame.Surface((ts.get_width() + 18, ts.get_height() + 10), pygame.SRCALPHA)
                pad.fill((12, 14, 24, 220))
                pygame.draw.rect(pad, (124, 108, 76, 225), pad.get_rect(), 1)
                self.screen.blit(pad, (14, 14))
                self.screen.blit(ts, (23, 19))
            else:
                self._status_toast = None

        if self.show_help:
            lines = [
                "SPACE: Pause   R: Reset   Left/Right: Seek (±1.5s, Shift ±0.25s)",
                "Up/Down: Brightness (45%..180%)   Drag: Orbit 3D   Scroll: Zoom",
                "1..9, 0, -, =: Jump (4=Grow, 5=Meteor Belt+Ring, 0=Thick Code Galaxy)",
                "E: Pupil (auto/slit/round)   G: Tight Halo   B: Bloom   S: Save PNG",
            ]
            box_w = 620
            box_h = 22 + len(lines) * 18
            box = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
            box.fill((10, 12, 22, 228))
            pygame.draw.rect(box, (96, 112, 144, 225), box.get_rect(), 1)
            self.screen.blit(box, (14, bar_y - box_h - 10))
            for i, ln in enumerate(lines):
                self.screen.blit(self.help_font.render(ln, True, (212, 222, 238)), (24, bar_y - box_h + i * 18))

    def run(self) -> None:
        last_wall = time.perf_counter()
        bar_top_y = self.cfg.height - self.cfg.bar_height

        while self.running:
            now = time.perf_counter()
            dt = min(0.1, now - last_wall)
            last_wall = now

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    self._handle_key(event.key, event.mod)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and event.pos[1] >= bar_top_y:
                    self._scrubbing = True
                    self._scrub_to_x(event.pos[0])
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    self._scrubbing = False
                elif event.type == pygame.MOUSEMOTION:
                    nx = (event.pos[0] / max(1, self.cfg.width)) * 2.0 - 1.0
                    ny = -((event.pos[1] / max(1, bar_top_y)) * 2.0 - 1.0)
                    self._mouse_gaze = (nx * 0.36, ny * 0.13)
                    self._last_mouse_move = now
                    if self._scrubbing:
                        self._scrub_to_x(event.pos[0])
                self.camera.handle_event(event, bar_top_y)

            if not self.paused and not self._scrubbing:
                self.sim_time += dt

            if now - self._last_mouse_move < 2.6:
                gaze = self._mouse_gaze
            else:
                gaze = (0.15 * math.sin(self.sim_time * 0.41), 0.06 * math.cos(self.sim_time * 0.29))

            self.camera.update(self.sim_time, self.cfg)
            self.sim.step(self.sim_time, self.camera, gaze)
            frame = self.renderer.render(self.sim, self.camera, self.sim_time)

            self.screen.fill((3, 5, 13))
            self.screen.blit(frame, (0, 0))
            fps_val = self.clock.get_fps()
            self._draw_hud(fps_val if fps_val > 0 else float(self.cfg.fps))

            pygame.display.flip()
            self.clock.tick(self.cfg.fps)

        pygame.quit()


def main() -> None:
    app = CosmicEyeApp(SimConfig())
    app.run()


if __name__ == "__main__":
    main()