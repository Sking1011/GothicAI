#!/usr/bin/env python3
"""Generate open-licensed assets/engine-core/ package (UTF-8 font atlas + UI & sky PNGs).

Outputs deterministic, compact PNG + JSON files under assets/engine-core/ (all well under 3 MB,
zero Gothic II files, SIL OFL 1.1 font glyphs + CC0 procedural UI/sky textures).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import unicodedata
from collections.abc import Iterable
from pathlib import Path
from typing import Any

# The Apple TTC and the OFL release of this face carry different licenses.
FONT_SHA256 = "a4951fade06ff8f09b7673aa81ffb65a8cd409e24d3289a6dc670bc4dda2557a"
FONT_CANDIDATES = (
    "PT_Serif-Web-Regular.ttf",
    "/usr/share/fonts/truetype/paratype/PTSerif-Regular.ttf",
)

EXTRA_CODEPOINTS = (
    0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D,
    0x2022, 0x2026, 0x20AC, 0x2116, 0xFFFD,
    0x2190, 0x2191, 0x2192, 0x2193,
    0x25B2, 0x25B6, 0x25BC, 0x25C0,
    0x2713, 0x2715,
)


def codepoints() -> list[int]:
    cps: list[int] = []
    cps.extend(range(0x0020, 0x007F))  # Basic Latin
    cps.extend(range(0x00A0, 0x0100))  # Latin-1 Supplement
    cps.extend(range(0x0400, 0x0460))  # Cyrillic (incl. Yo/yo and East/South Slavic)
    # Include every printable letter and punctuation mark found in Central-European and Russian data.
    for encoding in ("cp1250", "cp1251", "cp1252"):
        cps.extend(map(ord, bytes(range(0x80, 0x100)).decode(encoding, errors="ignore")))
    cps.extend(EXTRA_CODEPOINTS)
    return sorted(set(cps))


def find_font_path(explicit: str | None) -> Path:
    for candidate in ([explicit] if explicit else FONT_CANDIDATES):
        path = Path(candidate)
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == FONT_SHA256:
            return path
    raise ValueError(
        "Pass --font with the OFL release of PT_Serif-Web-Regular.ttf linked in assets/engine-core/LICENSE.md"
    )


def symbol_mask(ch: str):
    """UI symbols absent from PT Serif. Coordinates are in a 16 px design box."""
    from PIL import Image, ImageDraw

    if ch not in "←↑→↓▲▶▼◀✓✕�":
        return None
    box = Image.new("L", (16, 16), 0)
    draw = ImageDraw.Draw(box)
    if ch in "→↑←↓":
        draw.line([(2, 8), (13, 8), (8, 3)], fill=255, width=2)
        draw.line([(13, 8), (8, 13)], fill=255, width=2)
        return box.rotate(90 * "→↑←↓".index(ch))
    if ch in "▶▲◀▼":
        draw.polygon([(3, 2), (14, 8), (3, 14)], fill=255)
        return box.rotate(90 * "▶▲◀▼".index(ch))
    if ch == "✓":
        draw.line([(1, 9), (6, 14), (14, 2)], fill=255, width=2)
    elif ch == "✕":
        draw.line([(3, 3), (12, 12)], fill=255, width=2)
        draw.line([(3, 12), (12, 3)], fill=255, width=2)
    else:
        draw.polygon([(8, 0), (15, 8), (8, 15), (0, 8)], fill=255)
        draw.line([(8, 4), (8, 9)], fill=0, width=2)
        draw.point((8, 12), fill=0)
    return box


def build_font_atlas(out_dir: Path, font_path: Path, px_size: int = 18) -> None:
    from PIL import Image, ImageDraw, ImageFont

    fonts_dir = out_dir / "fonts"
    fonts_dir.mkdir(parents=True, exist_ok=True)

    font = ImageFont.truetype(str(font_path), px_size)
    ascent, descent = font.getmetrics()
    line_height = ascent + descent + 4
    atlas_w, atlas_h = 512, 512
    atlas = Image.new("RGBA", (atlas_w, atlas_h), (255, 255, 255, 0))
    draw = ImageDraw.Draw(atlas)

    pad = 2
    x = pad
    y = pad
    glyphs: dict[str, dict[str, float | int]] = {}

    for cp in codepoints():
        ch = chr(cp)
        # PT Serif has the bases and combining grave but not these four precomposed glyphs.
        if ch in "ЀЍѐѝ":
            ch = unicodedata.normalize("NFD", ch)
        symbol = symbol_mask(ch)
        adv = symbol.width if symbol is not None else max(1, round(font.getlength(ch)))
        bbox = draw.textbbox((0, 0), ch, font=font)
        gw = max(adv, bbox[2] - min(0, bbox[0])) + 2
        if x + gw + pad >= atlas_w:
            x = pad
            y += line_height + pad
            if y + line_height + pad > atlas_h:
                raise RuntimeError("Font atlas overflow; increase atlas_h")

        # Draw crisp white antialiased glyph into alpha channel so GthFont tinting works cleanly.
        mask_img = Image.new("L", (gw, line_height), 0)
        mask_draw = ImageDraw.Draw(mask_img)
        offset_x = max(0, -bbox[0])
        if symbol is None:
            mask_draw.text((offset_x, 2), ch, fill=255, font=font)
        else:
            mask_img.paste(symbol, (0, max(0, ascent + 2 - symbol.height)))
        white = Image.new("RGBA", (gw, line_height), (255, 255, 255, 255))
        atlas.paste(white, (x, y), mask_img)

        glyphs[str(cp)] = {
            "w": min(255, max(1, adv)),
            "u0": round(x / atlas_w, 6),
            "v0": round(y / atlas_h, 6),
            "u1": round((x + adv) / atlas_w, 6),
            "v1": round((y + line_height) / atlas_h, 6),
        }
        x += gw + pad

    png_path = fonts_dir / "engine_font.png"
    atlas.save(png_path, optimize=True)

    meta = {
        "format": 1,
        "name": f"EngineCore-{px_size}",
        "license": "SIL Open Font License 1.1",
        "texture": "engine_font.png",
        "height": line_height,
        "glyphs": glyphs,
    }
    (fonts_dir / "engine_font.json").write_text(
        json.dumps(meta, separators=(",", ":"), sort_keys=False) + "\n",
        encoding="utf-8",
    )


def _hash2(x: int, y: int, seed: int) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def _tile_noise(u: float, v: float, freq: int, seed: int) -> float:
    fx = u * freq
    fy = v * freq
    ix = math.floor(fx)
    iy = math.floor(fy)
    tx = fx - ix
    ty = fy - iy
    sx = tx * tx * (3.0 - 2.0 * tx)
    sy = ty * ty * (3.0 - 2.0 * ty)
    x0 = ix % freq
    x1 = (ix + 1) % freq
    y0 = iy % freq
    y1 = (iy + 1) % freq
    a = _hash2(x0, y0, seed)
    b = _hash2(x1, y0, seed)
    c = _hash2(x0, y1, seed)
    d = _hash2(x1, y1, seed)
    return (a + (b - a) * sx) * (1.0 - sy) + (c + (d - c) * sx) * sy


def _fbm(u: float, v: float, base_freq: int, octaves: int, seed: int) -> float:
    total = 0.0
    amp = 0.5
    norm = 0.0
    freq = base_freq
    for o in range(octaves):
        total += amp * _tile_noise(u, v, freq, seed + o * 97)
        norm += amp
        amp *= 0.5
        freq *= 2
    return total / max(norm, 1e-6)


def build_ui_textures(tex_dir: Path) -> None:
    from PIL import Image, ImageDraw

    tex_dir.mkdir(parents=True, exist_ok=True)

    # 1. MENU_INGAME.PNG — dark slate-stone RPG panel with warm bronze rim.
    w, h = 256, 256
    panel = Image.new("RGBA", (w, h), (18, 20, 24, 242))
    px = panel.load()
    for y in range(h):
        ny = y / (h - 1)
        for x in range(w):
            nx = x / (w - 1)
            grain = (_fbm(nx, ny, 8, 3, 11) - 0.5) * 14.0
            vign = 1.0 - 0.25 * ((nx - 0.5) ** 2 + (ny - 0.5) ** 2) * 4.0
            r = int(max(0, min(255, (24 + grain) * vign)))
            g = int(max(0, min(255, (26 + grain) * vign)))
            b = int(max(0, min(255, (30 + grain) * vign)))
            px[x, y] = (r, g, b, 242)
    draw = ImageDraw.Draw(panel)
    draw.rectangle([0, 0, w - 1, h - 1], outline=(112, 88, 48, 255), width=2)
    draw.rectangle([3, 3, w - 4, h - 4], outline=(62, 50, 32, 220), width=1)
    panel.save(tex_dir / "MENU_INGAME.PNG", optimize=True)

    # 2. INV_SLOT.PNG — beveled dark slot frame.
    sw = 64
    slot = Image.new("RGBA", (sw, sw), (22, 24, 28, 220))
    sdraw = ImageDraw.Draw(slot)
    sdraw.rectangle([0, 0, sw - 1, sw - 1], outline=(98, 78, 46, 235), width=2)
    sdraw.rectangle([2, 2, sw - 3, sw - 3], outline=(38, 34, 30, 200), width=1)
    slot.save(tex_dir / "INV_SLOT.PNG", optimize=True)

    # 3. STARTSCREEN.PNG — moody dark-fantasy twilight landscape vignette.
    bw, bh = 960, 540
    bg = Image.new("RGBA", (bw, bh), (10, 12, 18, 255))
    bpx = bg.load()
    for y in range(bh):
        ny = y / (bh - 1)
        for x in range(bw):
            nx = x / (bw - 1)
            horizon = math.exp(-((ny - 0.62) / 0.22) ** 2)
            glow = math.exp(-((nx - 0.5) ** 2 / 0.18 + (ny - 0.58) ** 2 / 0.08))
            ridge = 0.64 + 0.07 * math.sin(nx * 5.2 + 0.6) + 0.03 * math.sin(nx * 14.0)
            if ny > ridge:
                # Ground silhouette
                r = int(12 + 10 * (1.0 - ny))
                g = int(13 + 9 * (1.0 - ny))
                b = int(16 + 8 * (1.0 - ny))
            else:
                r = int(min(255, 14 + 42 * horizon + 72 * glow))
                g = int(min(255, 18 + 30 * horizon + 44 * glow))
                b = int(min(255, 28 + 34 * horizon + 26 * glow))
            vign = 1.0 - 0.38 * ((nx - 0.5) ** 2 + (ny - 0.5) ** 2) * 2.2
            bpx[x, y] = (
                max(0, int(r * vign)),
                max(0, int(g * vign)),
                max(0, int(b * vign)),
                255,
            )
    bg.save(tex_dir / "STARTSCREEN.PNG", optimize=True)

    # 4. Loading progress & HUD bars.
    def make_bar(name: str, width: int, height: int, fill: tuple[int, int, int, int],
                 border: tuple[int, int, int, int] | None = None) -> None:
        img = Image.new("RGBA", (width, height), fill)
        d = ImageDraw.Draw(img)
        if border:
            d.rectangle([0, 0, width - 1, height - 1], outline=border, width=2)
        img.save(tex_dir / name, optimize=True)

    make_bar("PROGRESS.PNG", 512, 32, (20, 22, 26, 235), (124, 98, 52, 255))
    make_bar("PROGRESS_BAR.PNG", 512, 24, (196, 134, 42, 255))
    make_bar("BAR_BACK.PNG", 256, 24, (18, 20, 24, 220), (110, 88, 48, 255))
    make_bar("BAR_HEALTH.PNG", 256, 16, (178, 38, 34, 255))
    make_bar("BAR_MANA.PNG", 256, 16, (44, 96, 186, 255))
    make_bar("BAR_MISC.PNG", 256, 16, (186, 142, 44, 255))

    # 5. Additional standard UI frames & neutral material fallback (zero missing textures in standalone mode).
    def make_panel_tex(name: str, pw: int, ph: int, fill: tuple[int, int, int, int],
                       rim: tuple[int, int, int, int], inner: tuple[int, int, int, int]) -> None:
        img = Image.new("RGBA", (pw, ph), fill)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, pw - 1, ph - 1], outline=rim, width=2)
        if pw > 8 and ph > 8:
            d.rectangle([3, 3, pw - 4, ph - 4], outline=inner, width=1)
        img.save(tex_dir / name, optimize=True)

    make_panel_tex("DLG_CHOICE.PNG", 512, 192, (16, 18, 22, 228), (138, 108, 56, 255), (68, 54, 34, 210))
    make_panel_tex("DLG_AMBIENT.PNG", 512, 112, (14, 16, 20, 212), (120, 94, 48, 245), (56, 46, 30, 190))
    make_panel_tex("INV_BACK.PNG", 256, 256, (16, 18, 22, 232), (114, 90, 50, 255), (56, 46, 32, 200))
    make_panel_tex("INV_SLOT_HIGHLIGHTED.PNG", 64, 64, (44, 36, 24, 230), (212, 164, 72, 255), (144, 110, 48, 220))
    make_panel_tex("INV_SLOT_EQUIPPED.PNG", 64, 64, (28, 40, 30, 230), (116, 178, 96, 255), (64, 104, 54, 210))
    make_panel_tex("CONSOLE.PNG", 256, 128, (12, 14, 18, 224), (92, 76, 46, 235), (42, 36, 26, 180))
    make_panel_tex("FOCUS_HIGHLIGHT.PNG", 128, 32, (20, 22, 26, 185), (196, 152, 68, 235), (96, 74, 36, 160))
    make_panel_tex("U.PNG", 64, 64, (24, 26, 30, 210), (108, 86, 48, 225), (50, 42, 28, 180))

    # LOADING.PNG — reuse the twilight startscreen backdrop with a warm horizon glow.
    bg.save(tex_dir / "LOADING.PNG", optimize=True)

    # DEFAULT.PNG — subtle neutral stone-plaster fallback (never ugly checkerboard).
    dn = 64
    dimg = Image.new("RGBA", (dn, dn), (168, 164, 156, 255))
    dpx = dimg.load()
    for y in range(dn):
        for x in range(dn):
            n = (_fbm(x / dn, y / dn, 4, 3, 55) - 0.5) * 26.0
            r = int(max(0, min(255, 166 + n)))
            g = int(max(0, min(255, 162 + n)))
            b = int(max(0, min(255, 154 + n)))
            dpx[x, y] = (r, g, b, 255)
    dimg.save(tex_dir / "DEFAULT.PNG", optimize=True)


def build_sky_textures(tex_dir: Path) -> None:
    from PIL import Image

    tex_dir.mkdir(parents=True, exist_ok=True)
    n = 128

    def make_clouds(name: str, seed: int, thresh: float, alpha_scale: float) -> None:
        img = Image.new("RGBA", (n, n), (255, 255, 255, 0))
        px = img.load()
        for y in range(n):
            v = y / n
            for x in range(n):
                u = x / n
                val = _fbm(u, v, 4, 4, seed)
                a = max(0.0, min(1.0, (val - thresh) / max(1e-3, 1.0 - thresh)))
                shade = int(225 + 30 * a)
                px[x, y] = (shade, shade, min(255, shade + 4), int(a * alpha_scale * 255))
        img.save(tex_dir / name, optimize=True)

    make_clouds("SKYDAY_LAYER0_A0.PNG", 101, 0.42, 0.85)
    make_clouds("SKYDAY_LAYER1_A0.PNG", 202, 0.50, 0.55)
    make_clouds("SKYNIGHT_LAYER1_A0.PNG", 303, 0.48, 0.45)

    # Starfield layer for night sky.
    stars = Image.new("RGBA", (n, n), (12, 16, 28, 255))
    spx = stars.load()
    for y in range(n):
        for x in range(n):
            h = _hash2(x, y, 777)
            if h > 0.992:
                b = int(170 + (h - 0.992) / 0.008 * 85)
                spx[x, y] = (b, b, min(255, b + 12), 255)
    stars.save(tex_dir / "SKYNIGHT_LAYER0_A0.PNG", optimize=True)

    # Soft radial discs for sun and moon.
    for name, tint in (("UNSUN5.PNG", (255, 244, 210)), ("MOON.PNG", (222, 230, 246))):
        sz = 64
        disc = Image.new("RGBA", (sz, sz), (*tint, 0))
        dpx = disc.load()
        for y in range(sz):
            dy = (y - sz * 0.5) / (sz * 0.45)
            for x in range(sz):
                dx = (x - sz * 0.5) / (sz * 0.45)
                r2 = dx * dx + dy * dy
                if r2 < 1.0:
                    a = int(max(0.0, min(1.0, (1.0 - r2) ** 1.6)) * 255)
                    dpx[x, y] = (*tint, a)
        disc.save(tex_dir / name, optimize=True)


def _quat_euler(rx: float = 0.0, ry: float = 0.0, rz: float = 0.0) -> list[float]:
    """Euler angles (radians, XYZ order) -> unit glTF quaternion [x, y, z, w]."""
    cx, sx = math.cos(rx * 0.5), math.sin(rx * 0.5)
    cy, sy = math.cos(ry * 0.5), math.sin(ry * 0.5)
    cz, sz = math.cos(rz * 0.5), math.sin(rz * 0.5)
    x = sx * cy * cz + cx * sy * sz
    y = cx * sy * cz - sx * cy * sz
    z = cx * cy * sz + sx * sy * cz
    w = cx * cy * cz - sx * sy * sz
    n = math.sqrt(x * x + y * y + z * z + w * w)
    return [round(x / n, 5), round(y / n, 5), round(z / n, 5), round(w / n, 5)]


def _tr_rot(bone: str, times: list[float], eulers: list[tuple[float, float, float]]) -> dict[str, Any]:
    return {
        "bone": bone,
        "times": [round(t, 4) for t in times],
        "rotation": [_quat_euler(*e) for e in eulers],
    }


def _tr_pos(bone: str, times: list[float], positions: list[tuple[float, float, float]]) -> dict[str, Any]:
    return {
        "bone": bone,
        "times": [round(t, 4) for t in times],
        "translation": [[round(v[0], 4), round(v[1], 4), round(v[2], 4)] for v in positions],
    }


def _tr_both(
    bone: str,
    times: list[float],
    positions: list[tuple[float, float, float]],
    eulers: list[tuple[float, float, float]],
) -> dict[str, Any]:
    return {
        "bone": bone,
        "times": [round(t, 4) for t in times],
        "translation": [[round(v[0], 4), round(v[1], 4), round(v[2], 4)] for v in positions],
        "rotation": [_quat_euler(*e) for e in eulers],
    }


def _build_core_humanoid_clips() -> list[dict[str, Any]]:
    """Build the shared CC0 1.0 Action-RPG humanoid clip set (37 clips)."""
    tr_rot = _tr_rot
    tr_pos = _tr_pos
    tr_both = _tr_both

    def locomotion_tracks(
        dur: float, stride_z: float, leg_amp: float, knee_amp: float, arm_amp: float, lean: float
    ) -> list[dict[str, Any]]:
        ts = [dur * k / 4.0 for k in range(5)]
        return [
            tr_pos("root", ts, [(0.0, 0.0, stride_z * k / 4.0) for k in range(5)]),
            tr_pos("pelvis", ts, [(0.0, 0.87, 0.0), (0.0, 0.90, 0.0), (0.0, 0.87, 0.0), (0.0, 0.90, 0.0), (0.0, 0.87, 0.0)]),
            tr_rot("spine_01", ts, [(lean, 0.06, 0.0), (lean, 0.0, 0.0), (lean, -0.06, 0.0), (lean, 0.0, 0.0), (lean, 0.06, 0.0)]),
            tr_rot("thigh_l", ts, [(-leg_amp, 0.0, 0.0), (0.0, 0.0, 0.0), (leg_amp, 0.0, 0.0), (0.0, 0.0, 0.0), (-leg_amp, 0.0, 0.0)]),
            tr_rot("calf_l", ts, [(0.10, 0.0, 0.0), (knee_amp, 0.0, 0.0), (0.15, 0.0, 0.0), (0.05, 0.0, 0.0), (0.10, 0.0, 0.0)]),
            tr_rot("foot_l", ts, [(0.08, 0.0, 0.0), (-0.12, 0.0, 0.0), (-0.06, 0.0, 0.0), (0.04, 0.0, 0.0), (0.08, 0.0, 0.0)]),
            tr_rot("thigh_r", ts, [(leg_amp, 0.0, 0.0), (0.0, 0.0, 0.0), (-leg_amp, 0.0, 0.0), (0.0, 0.0, 0.0), (leg_amp, 0.0, 0.0)]),
            tr_rot("calf_r", ts, [(0.15, 0.0, 0.0), (0.05, 0.0, 0.0), (0.10, 0.0, 0.0), (knee_amp, 0.0, 0.0), (0.15, 0.0, 0.0)]),
            tr_rot("foot_r", ts, [(-0.06, 0.0, 0.0), (0.04, 0.0, 0.0), (0.08, 0.0, 0.0), (-0.12, 0.0, 0.0), (-0.06, 0.0, 0.0)]),
            tr_rot("upperarm_l", ts, [(arm_amp, 0.0, -0.10), (0.0, 0.0, -0.10), (-arm_amp, 0.0, -0.10), (0.0, 0.0, -0.10), (arm_amp, 0.0, -0.10)]),
            tr_rot("lowerarm_l", ts, [(-0.35, 0.0, 0.0)] * 5),
            tr_rot("upperarm_r", ts, [(-arm_amp, 0.0, 0.10), (0.0, 0.0, 0.10), (arm_amp, 0.0, 0.10), (0.0, 0.0, 0.10), (-arm_amp, 0.0, 0.10)]),
            tr_rot("lowerarm_r", ts, [(-0.35, 0.0, 0.0)] * 5),
        ]

    idle_t = [0.0, 0.5, 1.0, 1.5, 2.0]
    jump_t = [0.0, 0.12, 0.30, 0.48, 0.60]
    fall_t = [0.0, 0.30, 0.60]
    atk_t = [0.0, 0.16, 0.33, 0.48, 0.64]
    atk2h_t = [0.0, 0.22, 0.44, 0.64, 0.84]
    side_t = [0.0, 0.14, 0.27, 0.42, 0.56]
    side2h_t = [0.0, 0.18, 0.36, 0.54, 0.72]
    fist_t = [0.0, 0.10, 0.22, 0.34, 0.44]
    parry_t = [0.0, 0.08, 0.32, 0.44, 0.52]
    parry2h_t = [0.0, 0.10, 0.36, 0.48, 0.58]
    jumpb_t = [0.0, 0.10, 0.24, 0.38, 0.48]
    dash_t = [0.0, 0.10, 0.24, 0.36, 0.44]
    stumble_t = [0.0, 0.10, 0.24, 0.40]
    die_t = [0.0, 0.18, 0.44, 0.64, 0.80]
    dead_t = [0.0, 1.0]
    bow_aim_t = [0.0, 0.22, 0.50]
    bow_shoot_t = [0.0, 0.10, 0.26, 0.42]
    cast_t = [0.0, 0.18, 0.38, 0.56, 0.72]
    heal_t = [0.0, 0.24, 0.54, 0.80, 1.00]
    sneak_t = [0.0, 0.60, 1.20]
    sneak_walk_t = [0.0, 0.30, 0.60, 0.90, 1.20]
    sit_t = [0.0, 1.0, 2.0]
    stand_t = [0.0, 0.22, 0.48, 0.70]
    g1_t = [0.0, 0.40, 1.00, 1.65, 2.20]
    g2_t = [0.0, 0.35, 0.85, 1.35, 1.90]
    g3_t = [0.0, 0.30, 0.80, 1.30, 1.75]
    g4_t = [0.0, 0.35, 0.85, 1.40, 1.85]

    clips: list[dict[str, Any]] = [
        # 1. Idle / breathing stance
        {
            "name": "S_RUN",
            "layer": 1,
            "loop": True,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.12,
            "blend_out": 0.12,
            "tracks": [
                tr_pos("pelvis", idle_t, [(0.0, 0.880, 0.0), (0.0, 0.892, 0.0), (0.0, 0.880, 0.0), (0.0, 0.868, 0.0), (0.0, 0.880, 0.0)]),
                tr_rot("spine_02", idle_t, [(0.02, 0.0, 0.0), (-0.04, 0.02, 0.0), (0.02, 0.0, 0.0), (0.05, -0.02, 0.0), (0.02, 0.0, 0.0)]),
                tr_rot("head", idle_t, [(0.0, 0.0, 0.0), (-0.03, 0.08, 0.0), (0.0, 0.0, 0.0), (0.02, -0.08, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", idle_t, [(0.06, 0.0, -0.10), (0.02, 0.0, -0.14), (0.06, 0.0, -0.10), (0.10, 0.0, -0.08), (0.06, 0.0, -0.10)]),
                tr_rot("lowerarm_l", idle_t, [(-0.18, 0.0, 0.0), (-0.22, 0.0, 0.0), (-0.18, 0.0, 0.0), (-0.15, 0.0, 0.0), (-0.18, 0.0, 0.0)]),
                tr_rot("upperarm_r", idle_t, [(0.06, 0.0, 0.10), (0.02, 0.0, 0.14), (0.06, 0.0, 0.10), (0.10, 0.0, 0.08), (0.06, 0.0, 0.10)]),
                tr_rot("lowerarm_r", idle_t, [(-0.20, 0.0, 0.0), (-0.24, 0.0, 0.0), (-0.20, 0.0, 0.0), (-0.16, 0.0, 0.0), (-0.20, 0.0, 0.0)]),
            ],
        },
        # 2. Walk loop
        {
            "name": "S_WALKL",
            "layer": 1,
            "loop": True,
            "move": True,
            "next": "S_WALKL",
            "blend_in": 0.12,
            "blend_out": 0.12,
            "tracks": locomotion_tracks(1.00, 1.38, 0.38, 0.55, 0.32, 0.05),
        },
        # 3. Run loop
        {
            "name": "S_RUNL",
            "layer": 1,
            "loop": True,
            "move": True,
            "next": "S_RUNL",
            "blend_in": 0.10,
            "blend_out": 0.10,
            "tracks": locomotion_tracks(0.72, 2.48, 0.68, 0.95, 0.62, 0.14),
        },
        # 4. Jump
        {
            "name": "S_JUMP",
            "layer": 1,
            "loop": False,
            "move": True,
            "next": "S_RUN",
            "blend_in": 0.06,
            "blend_out": 0.10,
            "tracks": [
                tr_pos("root", jump_t, [(0.0, 0.0, 0.0), (0.0, 0.0, 0.12), (0.0, 0.0, 0.42), (0.0, 0.0, 0.68), (0.0, 0.0, 0.75)]),
                tr_pos("pelvis", jump_t, [(0.0, 0.88, 0.0), (0.0, 0.74, 0.0), (0.0, 1.12, 0.0), (0.0, 0.78, 0.0), (0.0, 0.88, 0.0)]),
                tr_rot("spine_01", jump_t, [(0.0, 0.0, 0.0), (0.24, 0.0, 0.0), (0.10, 0.0, 0.0), (0.22, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_l", jump_t, [(0.0, 0.0, 0.0), (-0.45, 0.0, 0.0), (-0.75, 0.0, 0.0), (-0.40, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_l", jump_t, [(0.0, 0.0, 0.0), (0.75, 0.0, 0.0), (1.10, 0.0, 0.0), (0.65, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_r", jump_t, [(0.0, 0.0, 0.0), (-0.45, 0.0, 0.0), (-0.55, 0.0, 0.0), (-0.40, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_r", jump_t, [(0.0, 0.0, 0.0), (0.75, 0.0, 0.0), (0.85, 0.0, 0.0), (0.65, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", jump_t, [(0.06, 0.0, -0.10), (0.35, 0.0, -0.25), (-0.90, 0.0, -0.35), (0.15, 0.0, -0.20), (0.06, 0.0, -0.10)]),
                tr_rot("upperarm_r", jump_t, [(0.06, 0.0, 0.10), (0.35, 0.0, 0.25), (-0.90, 0.0, 0.35), (0.15, 0.0, 0.20), (0.06, 0.0, 0.10)]),
            ],
        },
        # 5. Airborne fall loop
        {
            "name": "S_FALLDN",
            "layer": 1,
            "loop": True,
            "fly": True,
            "next": "S_FALLDN",
            "blend_in": 0.10,
            "blend_out": 0.10,
            "tracks": [
                tr_rot("spine_01", fall_t, [(0.12, 0.0, 0.0), (0.18, 0.0, 0.0), (0.12, 0.0, 0.0)]),
                tr_rot("upperarm_l", fall_t, [(-0.75, 0.0, -0.55), (-0.95, 0.0, -0.65), (-0.75, 0.0, -0.55)]),
                tr_rot("upperarm_r", fall_t, [(-0.85, 0.0, 0.60), (-0.65, 0.0, 0.50), (-0.85, 0.0, 0.60)]),
                tr_rot("thigh_l", fall_t, [(-0.45, 0.0, 0.0), (-0.25, 0.0, 0.0), (-0.45, 0.0, 0.0)]),
                tr_rot("calf_l", fall_t, [(0.55, 0.0, 0.0), (0.35, 0.0, 0.0), (0.55, 0.0, 0.0)]),
                tr_rot("thigh_r", fall_t, [(-0.25, 0.0, 0.0), (-0.45, 0.0, 0.0), (-0.25, 0.0, 0.0)]),
                tr_rot("calf_r", fall_t, [(0.35, 0.0, 0.0), (0.55, 0.0, 0.0), (0.35, 0.0, 0.0)]),
            ],
        },
        # 6. Primary 1H overhead/diagonal melee attack (with Gothic hit/combo events)
        {
            "name": "S_1HATTACK",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "",
            "blend_in": 0.07,
            "blend_out": 0.10,
            "events": {"opt_frame": [10], "hit_end": [14], "combo_window": [9, 17]},
            "tracks": [
                tr_pos("pelvis", atk_t, [(0.0, 0.88, 0.0), (0.0, 0.85, -0.04), (0.0, 0.83, 0.08), (0.0, 0.85, 0.04), (0.0, 0.88, 0.0)]),
                tr_rot("spine_02", atk_t, [(0.0, 0.0, 0.0), (-0.10, -0.42, 0.0), (0.16, 0.44, 0.0), (0.08, 0.22, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", atk_t, [(-0.10, 0.0, 0.10), (-1.85, -0.25, 0.35), (-0.30, 0.48, -0.28), (-0.22, 0.18, 0.04), (-0.10, 0.0, 0.10)]),
                tr_rot("lowerarm_r", atk_t, [(-0.20, 0.0, 0.0), (-0.70, 0.0, 0.0), (-0.15, 0.0, 0.0), (-0.25, 0.0, 0.0), (-0.20, 0.0, 0.0)]),
                tr_rot("upperarm_l", atk_t, [(0.06, 0.0, -0.10), (-0.25, 0.18, -0.22), (0.28, -0.18, -0.26), (0.12, 0.0, -0.15), (0.06, 0.0, -0.10)]),
                tr_rot("thigh_l", atk_t, [(0.0, 0.0, 0.0), (-0.12, 0.0, 0.0), (-0.28, 0.0, 0.0), (-0.14, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_l", atk_t, [(0.0, 0.0, 0.0), (0.18, 0.0, 0.0), (0.34, 0.0, 0.0), (0.16, 0.0, 0.0), (0.0, 0.0, 0.0)]),
            ],
        },
        # 7. Left-to-right horizontal slash
        {
            "name": "T_1HATTACKL",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.07,
            "blend_out": 0.10,
            "events": {"opt_frame": [8], "hit_end": [12], "combo_window": [7, 15]},
            "tracks": [
                tr_rot("spine_02", side_t, [(0.0, 0.0, 0.0), (0.06, 0.45, 0.0), (0.10, -0.45, 0.0), (0.04, -0.20, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", side_t, [(-0.10, 0.0, 0.10), (-1.05, 0.70, -0.45), (-0.95, -0.55, 0.55), (-0.45, -0.20, 0.22), (-0.10, 0.0, 0.10)]),
                tr_rot("lowerarm_r", side_t, [(-0.20, 0.0, 0.0), (-0.55, 0.0, 0.0), (-0.18, 0.0, 0.0), (-0.24, 0.0, 0.0), (-0.20, 0.0, 0.0)]),
            ],
        },
        # 8. Right-to-left horizontal slash
        {
            "name": "T_1HATTACKR",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.07,
            "blend_out": 0.10,
            "events": {"opt_frame": [8], "hit_end": [12], "combo_window": [7, 15]},
            "tracks": [
                tr_rot("spine_02", side_t, [(0.0, 0.0, 0.0), (0.06, -0.45, 0.0), (0.10, 0.48, 0.0), (0.04, 0.22, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", side_t, [(-0.10, 0.0, 0.10), (-0.95, -0.55, 0.58), (-1.05, 0.72, -0.42), (-0.45, 0.24, -0.10), (-0.10, 0.0, 0.10)]),
                tr_rot("lowerarm_r", side_t, [(-0.20, 0.0, 0.0), (-0.50, 0.0, 0.0), (-0.20, 0.0, 0.0), (-0.26, 0.0, 0.0), (-0.20, 0.0, 0.0)]),
            ],
        },
        # 9. Defensive parry / block (active defWindow frames 2..13)
        {
            "name": "T_1HPARADE_0",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.05,
            "blend_out": 0.10,
            "events": {"combo_window": [2, 13]},
            "tracks": [
                tr_pos("pelvis", parry_t, [(0.0, 0.88, 0.0), (0.0, 0.82, -0.04), (0.0, 0.82, -0.04), (0.0, 0.85, -0.02), (0.0, 0.88, 0.0)]),
                tr_rot("spine_02", parry_t, [(0.0, 0.0, 0.0), (0.08, -0.25, 0.0), (0.08, -0.25, 0.0), (0.04, -0.10, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", parry_t, [(-0.10, 0.0, 0.10), (-1.15, 0.45, -0.20), (-1.15, 0.45, -0.20), (-0.55, 0.20, -0.05), (-0.10, 0.0, 0.10)]),
                tr_rot("lowerarm_r", parry_t, [(-0.20, 0.0, 0.0), (-1.10, 0.0, 0.35), (-1.10, 0.0, 0.35), (-0.60, 0.0, 0.15), (-0.20, 0.0, 0.0)]),
                tr_rot("upperarm_l", parry_t, [(0.06, 0.0, -0.10), (-0.65, -0.35, -0.18), (-0.65, -0.35, -0.18), (-0.30, -0.15, -0.12), (0.06, 0.0, -0.10)]),
                tr_rot("lowerarm_l", parry_t, [(-0.18, 0.0, 0.0), (-0.85, 0.0, 0.0), (-0.85, 0.0, 0.0), (-0.45, 0.0, 0.0), (-0.18, 0.0, 0.0)]),
                tr_rot("thigh_l", parry_t, [(0.0, 0.0, 0.0), (-0.24, 0.0, 0.0), (-0.24, 0.0, 0.0), (-0.12, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_l", parry_t, [(0.0, 0.0, 0.0), (0.36, 0.0, 0.0), (0.36, 0.0, 0.0), (0.18, 0.0, 0.0), (0.0, 0.0, 0.0)]),
            ],
        },
        # 10. Backward combat jump-back / back dodge
        {
            "name": "T_1HJUMPB",
            "layer": 1,
            "loop": False,
            "move": True,
            "next": "S_RUN",
            "blend_in": 0.05,
            "blend_out": 0.08,
            "events": {"combo_window": [2, 10]},
            "tracks": [
                tr_pos("root", jumpb_t, [(0.0, 0.0, 0.0), (0.0, 0.0, -0.25), (0.0, 0.0, -0.78), (0.0, 0.0, -1.18), (0.0, 0.0, -1.25)]),
                tr_pos("pelvis", jumpb_t, [(0.0, 0.88, 0.0), (0.0, 0.78, 0.0), (0.0, 0.96, 0.0), (0.0, 0.80, 0.0), (0.0, 0.88, 0.0)]),
                tr_rot("spine_01", jumpb_t, [(0.0, 0.0, 0.0), (0.20, 0.0, 0.0), (0.12, 0.0, 0.0), (0.16, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_l", jumpb_t, [(0.0, 0.0, 0.0), (-0.35, 0.0, 0.0), (-0.55, 0.0, 0.0), (-0.30, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_l", jumpb_t, [(0.0, 0.0, 0.0), (0.55, 0.0, 0.0), (0.85, 0.0, 0.0), (0.45, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_r", jumpb_t, [(0.0, 0.0, 0.0), (-0.25, 0.0, 0.0), (-0.45, 0.0, 0.0), (-0.28, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_r", jumpb_t, [(0.0, 0.0, 0.0), (0.45, 0.0, 0.0), (0.70, 0.0, 0.0), (0.40, 0.0, 0.0), (0.0, 0.0, 0.0)]),
            ],
        },
        # 11. Left sidestep dodge (glTF +X = character Left)
        {
            "name": "T_1HDASHL",
            "layer": 1,
            "loop": False,
            "move": True,
            "next": "S_RUN",
            "blend_in": 0.05,
            "blend_out": 0.08,
            "tracks": [
                tr_pos("root", dash_t, [(0.0, 0.0, 0.0), (0.28, 0.0, 0.0), (0.88, 0.0, 0.0), (1.26, 0.0, 0.0), (1.35, 0.0, 0.0)]),
                tr_pos("pelvis", dash_t, [(0.0, 0.88, 0.0), (0.0, 0.78, 0.0), (0.0, 0.84, 0.0), (0.0, 0.80, 0.0), (0.0, 0.88, 0.0)]),
                tr_rot("spine_01", dash_t, [(0.0, 0.0, 0.0), (0.14, 0.0, -0.22), (0.16, 0.0, -0.18), (0.08, 0.0, -0.08), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_l", dash_t, [(0.0, 0.0, 0.0), (-0.30, 0.0, 0.20), (-0.42, 0.0, 0.16), (-0.22, 0.0, 0.08), (0.0, 0.0, 0.0)]),
                tr_rot("calf_l", dash_t, [(0.0, 0.0, 0.0), (0.48, 0.0, 0.0), (0.62, 0.0, 0.0), (0.34, 0.0, 0.0), (0.0, 0.0, 0.0)]),
            ],
        },
        # 12. Right sidestep dodge (glTF -X = character Right)
        {
            "name": "T_1HDASHR",
            "layer": 1,
            "loop": False,
            "move": True,
            "next": "S_RUN",
            "blend_in": 0.05,
            "blend_out": 0.08,
            "tracks": [
                tr_pos("root", dash_t, [(0.0, 0.0, 0.0), (-0.28, 0.0, 0.0), (-0.88, 0.0, 0.0), (-1.26, 0.0, 0.0), (-1.35, 0.0, 0.0)]),
                tr_pos("pelvis", dash_t, [(0.0, 0.88, 0.0), (0.0, 0.78, 0.0), (0.0, 0.84, 0.0), (0.0, 0.80, 0.0), (0.0, 0.88, 0.0)]),
                tr_rot("spine_01", dash_t, [(0.0, 0.0, 0.0), (0.14, 0.0, 0.22), (0.16, 0.0, 0.18), (0.08, 0.0, 0.08), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_r", dash_t, [(0.0, 0.0, 0.0), (-0.30, 0.0, -0.20), (-0.42, 0.0, -0.16), (-0.22, 0.0, -0.08), (0.0, 0.0, 0.0)]),
                tr_rot("calf_r", dash_t, [(0.0, 0.0, 0.0), (0.48, 0.0, 0.0), (0.62, 0.0, 0.0), (0.34, 0.0, 0.0), (0.0, 0.0, 0.0)]),
            ],
        },
        # 13. Forward lunge dodge (glTF +Z = forward)
        {
            "name": "T_1HDASHF",
            "layer": 1,
            "loop": False,
            "move": True,
            "next": "S_RUN",
            "blend_in": 0.05,
            "blend_out": 0.08,
            "tracks": [
                tr_pos("root", dash_t, [(0.0, 0.0, 0.0), (0.0, 0.0, 0.30), (0.0, 0.0, 0.96), (0.0, 0.0, 1.36), (0.0, 0.0, 1.45)]),
                tr_pos("pelvis", dash_t, [(0.0, 0.88, 0.0), (0.0, 0.74, 0.0), (0.0, 0.78, 0.0), (0.0, 0.80, 0.0), (0.0, 0.88, 0.0)]),
                tr_rot("spine_01", dash_t, [(0.0, 0.0, 0.0), (0.38, 0.0, 0.0), (0.34, 0.0, 0.0), (0.16, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_l", dash_t, [(0.0, 0.0, 0.0), (-0.52, 0.0, 0.0), (-0.40, 0.0, 0.0), (-0.20, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_l", dash_t, [(0.0, 0.0, 0.0), (0.72, 0.0, 0.0), (0.58, 0.0, 0.0), (0.30, 0.0, 0.0), (0.0, 0.0, 0.0)]),
            ],
        },
        # 14. Hit stagger forward/up
        {
            "name": "T_STUMBLE",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.04,
            "blend_out": 0.10,
            "tracks": [
                tr_pos("pelvis", stumble_t, [(0.0, 0.88, 0.0), (0.0, 0.84, -0.08), (0.0, 0.85, -0.05), (0.0, 0.88, 0.0)]),
                tr_rot("spine_01", stumble_t, [(0.0, 0.0, 0.0), (-0.28, -0.14, 0.0), (-0.18, -0.08, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("head", stumble_t, [(0.0, 0.0, 0.0), (-0.32, 0.16, 0.0), (-0.16, 0.08, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", stumble_t, [(0.06, 0.0, -0.10), (-0.35, 0.0, -0.48), (-0.18, 0.0, -0.28), (0.06, 0.0, -0.10)]),
                tr_rot("upperarm_r", stumble_t, [(0.06, 0.0, 0.10), (-0.35, 0.0, 0.48), (-0.18, 0.0, 0.28), (0.06, 0.0, 0.10)]),
            ],
        },
        # 15. Hit stagger heavy
        {
            "name": "T_STUMBLEB",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.04,
            "blend_out": 0.10,
            "tracks": [
                tr_pos("pelvis", stumble_t, [(0.0, 0.88, 0.0), (0.0, 0.81, -0.12), (0.0, 0.84, -0.06), (0.0, 0.88, 0.0)]),
                tr_rot("spine_01", stumble_t, [(0.0, 0.0, 0.0), (-0.38, 0.16, 0.0), (-0.22, 0.08, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("head", stumble_t, [(0.0, 0.0, 0.0), (-0.36, -0.18, 0.0), (-0.18, -0.08, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", stumble_t, [(0.06, 0.0, -0.10), (-0.45, 0.0, -0.55), (-0.22, 0.0, -0.30), (0.06, 0.0, -0.10)]),
                tr_rot("upperarm_r", stumble_t, [(0.06, 0.0, 0.10), (-0.45, 0.0, 0.55), (-0.22, 0.0, 0.30), (0.06, 0.0, 0.10)]),
            ],
        },
        # 16. Death collapse -> S_DEAD
        {
            "name": "T_DEAD",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_DEAD",
            "blend_in": 0.06,
            "blend_out": 0.08,
            "tracks": [
                tr_both(
                    "pelvis",
                    die_t,
                    [(0.0, 0.88, 0.0), (0.0, 0.72, -0.12), (0.0, 0.34, -0.38), (0.0, 0.18, -0.52), (0.0, 0.16, -0.55)],
                    [(0.0, 0.0, 0.0), (-0.35, 0.0, 0.05), (-1.10, 0.0, 0.08), (-1.46, 0.0, 0.06), (-1.50, 0.0, 0.06)],
                ),
                tr_rot("spine_01", die_t, [(0.0, 0.0, 0.0), (-0.18, 0.0, 0.0), (-0.12, 0.0, 0.0), (-0.04, 0.0, 0.0), (-0.02, 0.0, 0.0)]),
                tr_rot("head", die_t, [(0.0, 0.0, 0.0), (-0.22, 0.10, 0.0), (0.10, 0.22, 0.0), (0.14, 0.28, 0.0), (0.14, 0.28, 0.0)]),
                tr_rot("upperarm_l", die_t, [(0.06, 0.0, -0.10), (-0.30, 0.0, -0.40), (-0.15, 0.0, -0.75), (0.08, 0.0, -0.95), (0.10, 0.0, -0.98)]),
                tr_rot("upperarm_r", die_t, [(0.06, 0.0, 0.10), (-0.25, 0.0, 0.35), (-0.10, 0.0, 0.70), (0.06, 0.0, 0.88), (0.08, 0.0, 0.92)]),
                tr_rot("thigh_l", die_t, [(0.0, 0.0, 0.0), (-0.35, 0.0, 0.0), (-0.18, 0.0, 0.12), (0.05, 0.0, 0.18), (0.06, 0.0, 0.20)]),
                tr_rot("calf_l", die_t, [(0.0, 0.0, 0.0), (0.65, 0.0, 0.0), (0.40, 0.0, 0.0), (0.18, 0.0, 0.0), (0.16, 0.0, 0.0)]),
                tr_rot("thigh_r", die_t, [(0.0, 0.0, 0.0), (-0.25, 0.0, 0.0), (-0.10, 0.0, -0.10), (0.04, 0.0, -0.15), (0.05, 0.0, -0.16)]),
                tr_rot("calf_r", die_t, [(0.0, 0.0, 0.0), (0.50, 0.0, 0.0), (0.28, 0.0, 0.0), (0.12, 0.0, 0.0), (0.10, 0.0, 0.0)]),
            ],
        },
        # 17. Dead lying loop
        {
            "name": "S_DEAD",
            "layer": 1,
            "loop": True,
            "move": False,
            "next": "S_DEAD",
            "blend_in": 0.08,
            "blend_out": 0.08,
            "tracks": [
                tr_both("pelvis", dead_t, [(0.0, 0.16, -0.55)] * 2, [(-1.50, 0.0, 0.06)] * 2),
                tr_rot("spine_01", dead_t, [(-0.02, 0.0, 0.0)] * 2),
                tr_rot("head", dead_t, [(0.14, 0.28, 0.0)] * 2),
                tr_rot("upperarm_l", dead_t, [(0.10, 0.0, -0.98)] * 2),
                tr_rot("upperarm_r", dead_t, [(0.08, 0.0, 0.92)] * 2),
                tr_rot("thigh_l", dead_t, [(0.06, 0.0, 0.20)] * 2),
                tr_rot("calf_l", dead_t, [(0.16, 0.0, 0.0)] * 2),
                tr_rot("thigh_r", dead_t, [(0.05, 0.0, -0.16)] * 2),
                tr_rot("calf_r", dead_t, [(0.10, 0.0, 0.0)] * 2),
            ],
        },
        # 18. Dialog gesture 01 (layer 2 upper-body calm gesture)
        {
            "name": "T_DIALOGGESTURE_01",
            "layer": 2,
            "loop": False,
            "move": False,
            "next": "",
            "blend_in": 0.22,
            "blend_out": 0.28,
            "tracks": [
                tr_rot("spine_02", g1_t, [(0.0, 0.0, 0.0), (0.04, 0.06, 0.0), (0.02, -0.05, 0.0), (0.03, 0.03, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("head", g1_t, [(0.0, 0.0, 0.0), (0.05, 0.08, 0.04), (-0.03, -0.06, -0.03), (0.03, 0.04, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", g1_t, [(0.06, 0.0, 0.10), (-0.52, 0.18, 0.24), (-0.64, -0.10, 0.30), (-0.36, 0.10, 0.18), (0.06, 0.0, 0.10)]),
                tr_rot("lowerarm_r", g1_t, [(-0.20, 0.0, 0.0), (-0.88, 0.0, 0.15), (-0.72, 0.0, 0.22), (-0.65, 0.0, 0.10), (-0.20, 0.0, 0.0)]),
                tr_rot("upperarm_l", g1_t, [(0.06, 0.0, -0.10), (-0.24, -0.10, -0.18), (-0.42, 0.06, -0.24), (-0.20, -0.06, -0.14), (0.06, 0.0, -0.10)]),
                tr_rot("lowerarm_l", g1_t, [(-0.18, 0.0, 0.0), (-0.55, 0.0, -0.10), (-0.74, 0.0, -0.16), (-0.44, 0.0, -0.08), (-0.18, 0.0, 0.0)]),
            ],
        },
        # 19. Dialog gesture 02 (layer 2 upper-body lively two-hand gesture)
        {
            "name": "T_DIALOGGESTURE_02",
            "layer": 2,
            "loop": False,
            "move": False,
            "next": "",
            "blend_in": 0.20,
            "blend_out": 0.25,
            "tracks": [
                tr_rot("spine_02", g2_t, [(0.0, 0.0, 0.0), (0.07, -0.08, 0.0), (0.09, 0.09, 0.0), (0.05, -0.04, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("head", g2_t, [(0.0, 0.0, 0.0), (-0.04, -0.10, -0.04), (0.06, 0.10, 0.05), (-0.02, -0.04, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", g2_t, [(0.06, 0.0, -0.10), (-0.68, -0.14, -0.32), (-0.52, 0.16, -0.24), (-0.58, -0.10, -0.28), (0.06, 0.0, -0.10)]),
                tr_rot("lowerarm_l", g2_t, [(-0.18, 0.0, 0.0), (-0.98, 0.0, -0.18), (-0.74, 0.0, -0.12), (-0.86, 0.0, -0.16), (-0.18, 0.0, 0.0)]),
                tr_rot("upperarm_r", g2_t, [(0.06, 0.0, 0.10), (-0.64, 0.16, 0.30), (-0.74, -0.14, 0.34), (-0.50, 0.12, 0.24), (0.06, 0.0, 0.10)]),
                tr_rot("lowerarm_r", g2_t, [(-0.20, 0.0, 0.0), (-0.94, 0.0, 0.18), (-0.82, 0.0, 0.22), (-0.78, 0.0, 0.14), (-0.20, 0.0, 0.0)]),
            ],
        },
        # 20. Walk stance idle (calm standing posture for walk mode)
        {
            "name": "S_WALK",
            "layer": 1,
            "loop": True,
            "move": False,
            "next": "S_WALK",
            "blend_in": 0.14,
            "blend_out": 0.14,
            "tracks": [
                tr_pos("pelvis", idle_t, [(0.0, 0.880, 0.0), (0.0, 0.888, 0.0), (0.0, 0.880, 0.0), (0.0, 0.872, 0.0), (0.0, 0.880, 0.0)]),
                tr_rot("spine_02", idle_t, [(0.01, 0.0, 0.0), (-0.02, 0.02, 0.0), (0.01, 0.0, 0.0), (0.03, -0.02, 0.0), (0.01, 0.0, 0.0)]),
                tr_rot("head", idle_t, [(0.0, 0.0, 0.0), (-0.02, 0.05, 0.0), (0.0, 0.0, 0.0), (0.02, -0.05, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", idle_t, [(0.04, 0.0, -0.08), (0.02, 0.0, -0.10), (0.04, 0.0, -0.08), (0.06, 0.0, -0.06), (0.04, 0.0, -0.08)]),
                tr_rot("lowerarm_l", idle_t, [(-0.14, 0.0, 0.0), (-0.16, 0.0, 0.0), (-0.14, 0.0, 0.0), (-0.12, 0.0, 0.0), (-0.14, 0.0, 0.0)]),
                tr_rot("upperarm_r", idle_t, [(0.04, 0.0, 0.08), (0.02, 0.0, 0.10), (0.04, 0.0, 0.08), (0.06, 0.0, 0.06), (0.04, 0.0, 0.08)]),
                tr_rot("lowerarm_r", idle_t, [(-0.14, 0.0, 0.0), (-0.16, 0.0, 0.0), (-0.14, 0.0, 0.0), (-0.12, 0.0, 0.0), (-0.14, 0.0, 0.0)]),
            ],
        },
        # 21. Backward walk loop
        {
            "name": "S_WALKBL",
            "layer": 1,
            "loop": True,
            "move": True,
            "next": "S_WALKBL",
            "blend_in": 0.12,
            "blend_out": 0.12,
            "tracks": locomotion_tracks(1.10, -1.05, -0.30, 0.45, -0.22, -0.04),
        },
        # 22. Backward combat dash
        {
            "name": "T_1HDASHB",
            "layer": 1,
            "loop": False,
            "move": True,
            "next": "S_RUN",
            "blend_in": 0.05,
            "blend_out": 0.08,
            "events": {"combo_window": [2, 10]},
            "tracks": [
                tr_pos("root", dash_t, [(0.0, 0.0, 0.0), (0.0, 0.0, -0.28), (0.0, 0.0, -0.86), (0.0, 0.0, -1.24), (0.0, 0.0, -1.32)]),
                tr_pos("pelvis", dash_t, [(0.0, 0.88, 0.0), (0.0, 0.78, 0.0), (0.0, 0.84, 0.0), (0.0, 0.80, 0.0), (0.0, 0.88, 0.0)]),
                tr_rot("spine_01", dash_t, [(0.0, 0.0, 0.0), (0.18, 0.0, 0.0), (0.12, 0.0, 0.0), (0.10, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_l", dash_t, [(0.0, 0.0, 0.0), (-0.34, 0.0, 0.0), (-0.48, 0.0, 0.0), (-0.26, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_l", dash_t, [(0.0, 0.0, 0.0), (0.52, 0.0, 0.0), (0.72, 0.0, 0.0), (0.38, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_r", dash_t, [(0.0, 0.0, 0.0), (-0.26, 0.0, 0.0), (-0.38, 0.0, 0.0), (-0.22, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_r", dash_t, [(0.0, 0.0, 0.0), (0.42, 0.0, 0.0), (0.58, 0.0, 0.0), (0.30, 0.0, 0.0), (0.0, 0.0, 0.0)]),
            ],
        },
        # 23. Two-handed heavy overhead attack
        {
            "name": "S_2HATTACK",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "",
            "blend_in": 0.08,
            "blend_out": 0.12,
            "events": {"opt_frame": [13], "hit_end": [18], "combo_window": [12, 22]},
            "tracks": [
                tr_pos("pelvis", atk2h_t, [(0.0, 0.88, 0.0), (0.0, 0.84, -0.06), (0.0, 0.80, 0.10), (0.0, 0.84, 0.05), (0.0, 0.88, 0.0)]),
                tr_rot("spine_02", atk2h_t, [(0.0, 0.0, 0.0), (-0.18, -0.35, 0.0), (0.24, 0.38, 0.0), (0.12, 0.16, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", atk2h_t, [(-0.14, 0.0, 0.12), (-2.15, -0.18, 0.25), (-0.22, 0.42, -0.32), (-0.20, 0.16, 0.04), (-0.14, 0.0, 0.12)]),
                tr_rot("lowerarm_r", atk2h_t, [(-0.24, 0.0, 0.0), (-0.82, 0.0, 0.0), (-0.18, 0.0, 0.0), (-0.28, 0.0, 0.0), (-0.24, 0.0, 0.0)]),
                tr_rot("upperarm_l", atk2h_t, [(-0.14, 0.0, -0.12), (-2.05, 0.22, -0.22), (-0.30, -0.36, 0.26), (-0.22, -0.14, -0.04), (-0.14, 0.0, -0.12)]),
                tr_rot("lowerarm_l", atk2h_t, [(-0.24, 0.0, 0.0), (-0.80, 0.0, 0.0), (-0.24, 0.0, 0.0), (-0.28, 0.0, 0.0), (-0.24, 0.0, 0.0)]),
                tr_rot("thigh_l", atk2h_t, [(0.0, 0.0, 0.0), (-0.16, 0.0, 0.0), (-0.34, 0.0, 0.0), (-0.18, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_l", atk2h_t, [(0.0, 0.0, 0.0), (0.24, 0.0, 0.0), (0.42, 0.0, 0.0), (0.20, 0.0, 0.0), (0.0, 0.0, 0.0)]),
            ],
        },
        # 24. Two-handed left-to-right sweep
        {
            "name": "T_2HATTACKL",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.08,
            "blend_out": 0.12,
            "events": {"opt_frame": [11], "hit_end": [16], "combo_window": [10, 19]},
            "tracks": [
                tr_rot("spine_02", side2h_t, [(0.0, 0.0, 0.0), (0.08, 0.56, 0.0), (0.14, -0.56, 0.0), (0.06, -0.24, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", side2h_t, [(-0.14, 0.0, 0.12), (-1.10, 0.82, -0.45), (-0.98, -0.64, 0.62), (-0.48, -0.24, 0.24), (-0.14, 0.0, 0.12)]),
                tr_rot("lowerarm_r", side2h_t, [(-0.24, 0.0, 0.0), (-0.64, 0.0, 0.0), (-0.20, 0.0, 0.0), (-0.28, 0.0, 0.0), (-0.24, 0.0, 0.0)]),
                tr_rot("upperarm_l", side2h_t, [(-0.14, 0.0, -0.12), (-0.96, 0.68, -0.40), (-0.92, -0.58, 0.45), (-0.44, -0.20, 0.16), (-0.14, 0.0, -0.12)]),
                tr_rot("lowerarm_l", side2h_t, [(-0.24, 0.0, 0.0), (-0.68, 0.0, 0.0), (-0.28, 0.0, 0.0), (-0.30, 0.0, 0.0), (-0.24, 0.0, 0.0)]),
            ],
        },
        # 25. Two-handed right-to-left sweep
        {
            "name": "T_2HATTACKR",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.08,
            "blend_out": 0.12,
            "events": {"opt_frame": [11], "hit_end": [16], "combo_window": [10, 19]},
            "tracks": [
                tr_rot("spine_02", side2h_t, [(0.0, 0.0, 0.0), (0.08, -0.56, 0.0), (0.14, 0.56, 0.0), (0.06, 0.24, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", side2h_t, [(-0.14, 0.0, 0.12), (-0.98, -0.64, 0.62), (-1.10, 0.82, -0.45), (-0.48, 0.26, -0.14), (-0.14, 0.0, 0.12)]),
                tr_rot("lowerarm_r", side2h_t, [(-0.24, 0.0, 0.0), (-0.60, 0.0, 0.0), (-0.22, 0.0, 0.0), (-0.28, 0.0, 0.0), (-0.24, 0.0, 0.0)]),
                tr_rot("upperarm_l", side2h_t, [(-0.14, 0.0, -0.12), (-0.92, -0.58, 0.45), (-0.96, 0.68, -0.40), (-0.44, 0.22, -0.18), (-0.14, 0.0, -0.12)]),
                tr_rot("lowerarm_l", side2h_t, [(-0.24, 0.0, 0.0), (-0.64, 0.0, 0.0), (-0.28, 0.0, 0.0), (-0.30, 0.0, 0.0), (-0.24, 0.0, 0.0)]),
            ],
        },
        # 26. Two-handed defensive parry / block
        {
            "name": "T_2HPARADE_0",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.06,
            "blend_out": 0.10,
            "events": {"combo_window": [2, 15]},
            "tracks": [
                tr_pos("pelvis", parry2h_t, [(0.0, 0.88, 0.0), (0.0, 0.80, -0.05), (0.0, 0.80, -0.05), (0.0, 0.84, -0.02), (0.0, 0.88, 0.0)]),
                tr_rot("spine_02", parry2h_t, [(0.0, 0.0, 0.0), (0.10, -0.32, 0.0), (0.10, -0.32, 0.0), (0.05, -0.14, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", parry2h_t, [(-0.14, 0.0, 0.12), (-1.28, 0.52, -0.24), (-1.28, 0.52, -0.24), (-0.62, 0.24, -0.06), (-0.14, 0.0, 0.12)]),
                tr_rot("lowerarm_r", parry2h_t, [(-0.24, 0.0, 0.0), (-1.18, 0.0, 0.42), (-1.18, 0.0, 0.42), (-0.64, 0.0, 0.18), (-0.24, 0.0, 0.0)]),
                tr_rot("upperarm_l", parry2h_t, [(-0.14, 0.0, -0.12), (-1.05, -0.42, 0.18), (-1.05, -0.42, 0.18), (-0.52, -0.20, 0.04), (-0.14, 0.0, -0.12)]),
                tr_rot("lowerarm_l", parry2h_t, [(-0.24, 0.0, 0.0), (-1.05, 0.0, -0.35), (-1.05, 0.0, -0.35), (-0.56, 0.0, -0.14), (-0.24, 0.0, 0.0)]),
            ],
        },
        # 27. Unarmed fist punch
        {
            "name": "S_FISTATTACK",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "",
            "blend_in": 0.05,
            "blend_out": 0.08,
            "events": {"opt_frame": [6], "hit_end": [9], "combo_window": [5, 12]},
            "tracks": [
                tr_pos("pelvis", fist_t, [(0.0, 0.88, 0.0), (0.0, 0.86, -0.03), (0.0, 0.85, 0.08), (0.0, 0.86, 0.04), (0.0, 0.88, 0.0)]),
                tr_rot("spine_02", fist_t, [(0.0, 0.0, 0.0), (0.04, -0.30, 0.0), (0.10, 0.42, 0.0), (0.06, 0.18, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", fist_t, [(-0.35, 0.0, 0.16), (-0.20, -0.22, 0.24), (-1.38, 0.12, -0.06), (-0.75, 0.06, 0.08), (-0.35, 0.0, 0.16)]),
                tr_rot("lowerarm_r", fist_t, [(-1.10, 0.0, 0.0), (-1.35, 0.0, 0.0), (-0.12, 0.0, 0.0), (-0.72, 0.0, 0.0), (-1.10, 0.0, 0.0)]),
                tr_rot("upperarm_l", fist_t, [(-0.42, 0.0, -0.16), (-0.55, -0.14, -0.20), (-0.32, 0.12, -0.22), (-0.38, 0.0, -0.18), (-0.42, 0.0, -0.16)]),
                tr_rot("lowerarm_l", fist_t, [(-1.15, 0.0, 0.0), (-1.25, 0.0, 0.0), (-1.20, 0.0, 0.0), (-1.18, 0.0, 0.0), (-1.15, 0.0, 0.0)]),
            ],
        },
        # 28. Bow aim & draw stance
        {
            "name": "T_BOW_AIM",
            "layer": 1,
            "loop": True,
            "move": False,
            "next": "T_BOW_AIM",
            "blend_in": 0.10,
            "blend_out": 0.10,
            "tracks": [
                tr_rot("spine_02", bow_aim_t, [(0.04, -0.58, 0.0), (0.05, -0.62, 0.0), (0.04, -0.58, 0.0)]),
                tr_rot("head", bow_aim_t, [(0.0, 0.56, 0.0), (0.0, 0.60, 0.0), (0.0, 0.56, 0.0)]),
                tr_rot("upperarm_l", bow_aim_t, [(-1.38, 0.42, -0.10), (-1.40, 0.44, -0.10), (-1.38, 0.42, -0.10)]),
                tr_rot("lowerarm_l", bow_aim_t, [(-0.14, 0.0, 0.0), (-0.12, 0.0, 0.0), (-0.14, 0.0, 0.0)]),
                tr_rot("upperarm_r", bow_aim_t, [(-1.25, -0.58, 0.42), (-1.28, -0.62, 0.46), (-1.25, -0.58, 0.42)]),
                tr_rot("lowerarm_r", bow_aim_t, [(-1.62, 0.0, 0.0), (-1.68, 0.0, 0.0), (-1.62, 0.0, 0.0)]),
            ],
        },
        # 29. Bow shoot / release
        {
            "name": "T_BOW_SHOOT",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.04,
            "blend_out": 0.10,
            "tracks": [
                tr_rot("spine_02", bow_shoot_t, [(0.05, -0.62, 0.0), (0.02, -0.55, 0.0), (0.02, -0.30, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("head", bow_shoot_t, [(0.0, 0.60, 0.0), (0.0, 0.54, 0.0), (0.0, 0.28, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", bow_shoot_t, [(-1.40, 0.44, -0.10), (-1.46, 0.42, -0.12), (-0.85, 0.22, -0.10), (0.06, 0.0, -0.10)]),
                tr_rot("lowerarm_l", bow_shoot_t, [(-0.12, 0.0, 0.0), (-0.16, 0.0, 0.0), (-0.22, 0.0, 0.0), (-0.18, 0.0, 0.0)]),
                tr_rot("upperarm_r", bow_shoot_t, [(-1.28, -0.62, 0.46), (-1.12, -0.82, 0.58), (-0.52, -0.32, 0.28), (0.06, 0.0, 0.10)]),
                tr_rot("lowerarm_r", bow_shoot_t, [(-1.68, 0.0, 0.0), (-1.22, 0.0, 0.0), (-0.62, 0.0, 0.0), (-0.20, 0.0, 0.0)]),
            ],
        },
        # 29b. Bow reload / nock arrow (emits MUNITION_PLACE so manual ranged combat can exit Raising)
        {
            "name": "T_BOWRELOAD",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_BOWAIM",
            "blend_in": 0.06,
            "blend_out": 0.08,
            "events": {"munition_place": [4]},
            "tracks": [
                tr_rot("upperarm_r", [0.0, 0.18, 0.36], [(-0.45, -0.25, 0.20), (-1.75, -0.40, 0.35), (-1.25, -0.58, 0.42)]),
                tr_rot("lowerarm_r", [0.0, 0.18, 0.36], [(-0.55, 0.0, 0.0), (-1.45, 0.0, 0.0), (-1.62, 0.0, 0.0)]),
            ],
        },
        # 30. Offensive magic spell cast
        {
            "name": "T_CAST",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.08,
            "blend_out": 0.12,
            "tracks": [
                tr_pos("pelvis", cast_t, [(0.0, 0.88, 0.0), (0.0, 0.85, -0.04), (0.0, 0.84, 0.08), (0.0, 0.86, 0.04), (0.0, 0.88, 0.0)]),
                tr_rot("spine_02", cast_t, [(0.0, 0.0, 0.0), (-0.10, -0.12, 0.0), (0.14, 0.12, 0.0), (0.06, 0.04, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", cast_t, [(0.06, 0.0, -0.10), (-0.82, 0.30, -0.22), (-1.42, -0.10, -0.16), (-0.76, 0.0, -0.14), (0.06, 0.0, -0.10)]),
                tr_rot("lowerarm_l", cast_t, [(-0.18, 0.0, 0.0), (-1.15, 0.0, 0.0), (-0.18, 0.0, 0.0), (-0.48, 0.0, 0.0), (-0.18, 0.0, 0.0)]),
                tr_rot("upperarm_r", cast_t, [(0.06, 0.0, 0.10), (-0.82, -0.30, 0.22), (-1.42, 0.10, 0.16), (-0.76, 0.0, 0.14), (0.06, 0.0, 0.10)]),
                tr_rot("lowerarm_r", cast_t, [(-0.20, 0.0, 0.0), (-1.15, 0.0, 0.0), (-0.18, 0.0, 0.0), (-0.48, 0.0, 0.0), (-0.20, 0.0, 0.0)]),
            ],
        },
        # 31. Healing / self-channel spell cast
        {
            "name": "T_HEA_CAST",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.10,
            "blend_out": 0.14,
            "tracks": [
                tr_rot("spine_02", heal_t, [(0.0, 0.0, 0.0), (0.08, 0.0, 0.0), (-0.12, 0.0, 0.0), (-0.06, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("head", heal_t, [(0.0, 0.0, 0.0), (0.14, 0.0, 0.0), (-0.18, 0.0, 0.0), (-0.08, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", heal_t, [(0.06, 0.0, -0.10), (-0.65, 0.42, -0.24), (-1.62, 0.12, -0.45), (-0.88, 0.16, -0.28), (0.06, 0.0, -0.10)]),
                tr_rot("lowerarm_l", heal_t, [(-0.18, 0.0, 0.0), (-1.28, 0.0, 0.0), (-0.62, 0.0, 0.0), (-0.48, 0.0, 0.0), (-0.18, 0.0, 0.0)]),
                tr_rot("upperarm_r", heal_t, [(0.06, 0.0, 0.10), (-0.65, -0.42, 0.24), (-1.62, -0.12, 0.45), (-0.88, -0.16, 0.28), (0.06, 0.0, 0.10)]),
                tr_rot("lowerarm_r", heal_t, [(-0.20, 0.0, 0.0), (-1.28, 0.0, 0.0), (-0.62, 0.0, 0.0), (-0.48, 0.0, 0.0), (-0.20, 0.0, 0.0)]),
            ],
        },
        # 32. Sneak crouch idle loop
        {
            "name": "S_SNEAK",
            "layer": 1,
            "loop": True,
            "move": False,
            "next": "S_SNEAK",
            "blend_in": 0.12,
            "blend_out": 0.12,
            "tracks": [
                tr_pos("pelvis", sneak_t, [(0.0, 0.68, 0.0), (0.0, 0.695, 0.0), (0.0, 0.68, 0.0)]),
                tr_rot("spine_01", sneak_t, [(0.34, 0.0, 0.0), (0.31, 0.02, 0.0), (0.34, 0.0, 0.0)]),
                tr_rot("head", sneak_t, [(-0.28, 0.0, 0.0), (-0.25, 0.06, 0.0), (-0.28, 0.0, 0.0)]),
                tr_rot("thigh_l", sneak_t, [(-0.62, 0.0, 0.0), (-0.60, 0.0, 0.0), (-0.62, 0.0, 0.0)]),
                tr_rot("calf_l", sneak_t, [(1.04, 0.0, 0.0), (1.00, 0.0, 0.0), (1.04, 0.0, 0.0)]),
                tr_rot("thigh_r", sneak_t, [(-0.56, 0.0, 0.0), (-0.54, 0.0, 0.0), (-0.56, 0.0, 0.0)]),
                tr_rot("calf_r", sneak_t, [(0.96, 0.0, 0.0), (0.92, 0.0, 0.0), (0.96, 0.0, 0.0)]),
                tr_rot("upperarm_l", sneak_t, [(-0.22, 0.0, -0.18), (-0.24, 0.0, -0.20), (-0.22, 0.0, -0.18)]),
                tr_rot("lowerarm_l", sneak_t, [(-0.72, 0.0, 0.0), (-0.74, 0.0, 0.0), (-0.72, 0.0, 0.0)]),
                tr_rot("upperarm_r", sneak_t, [(-0.22, 0.0, 0.18), (-0.24, 0.0, 0.20), (-0.22, 0.0, 0.18)]),
                tr_rot("lowerarm_r", sneak_t, [(-0.72, 0.0, 0.0), (-0.74, 0.0, 0.0), (-0.72, 0.0, 0.0)]),
            ],
        },
        # 33. Sneak crouch walk loop
        {
            "name": "S_SNEAKL",
            "layer": 1,
            "loop": True,
            "move": True,
            "next": "S_SNEAKL",
            "blend_in": 0.12,
            "blend_out": 0.12,
            "tracks": [
                tr_pos("root", sneak_walk_t, [(0.0, 0.0, 0.92 * k / 4.0) for k in range(5)]),
                tr_pos("pelvis", sneak_walk_t, [(0.0, 0.67, 0.0), (0.0, 0.70, 0.0), (0.0, 0.67, 0.0), (0.0, 0.70, 0.0), (0.0, 0.67, 0.0)]),
                tr_rot("spine_01", sneak_walk_t, [(0.36, 0.05, 0.0), (0.34, 0.0, 0.0), (0.36, -0.05, 0.0), (0.34, 0.0, 0.0), (0.36, 0.05, 0.0)]),
                tr_rot("head", sneak_walk_t, [(-0.30, 0.0, 0.0)] * 5),
                tr_rot("thigh_l", sneak_walk_t, [(-0.88, 0.0, 0.0), (-0.58, 0.0, 0.0), (-0.34, 0.0, 0.0), (-0.62, 0.0, 0.0), (-0.88, 0.0, 0.0)]),
                tr_rot("calf_l", sneak_walk_t, [(0.92, 0.0, 0.0), (1.28, 0.0, 0.0), (0.88, 0.0, 0.0), (0.96, 0.0, 0.0), (0.92, 0.0, 0.0)]),
                tr_rot("thigh_r", sneak_walk_t, [(-0.34, 0.0, 0.0), (-0.62, 0.0, 0.0), (-0.88, 0.0, 0.0), (-0.58, 0.0, 0.0), (-0.34, 0.0, 0.0)]),
                tr_rot("calf_r", sneak_walk_t, [(0.88, 0.0, 0.0), (0.96, 0.0, 0.0), (0.92, 0.0, 0.0), (1.28, 0.0, 0.0), (0.88, 0.0, 0.0)]),
                tr_rot("upperarm_l", sneak_walk_t, [(-0.12, 0.0, -0.18), (-0.24, 0.0, -0.18), (-0.34, 0.0, -0.18), (-0.24, 0.0, -0.18), (-0.12, 0.0, -0.18)]),
                tr_rot("lowerarm_l", sneak_walk_t, [(-0.74, 0.0, 0.0)] * 5),
                tr_rot("upperarm_r", sneak_walk_t, [(-0.34, 0.0, 0.18), (-0.24, 0.0, 0.18), (-0.12, 0.0, 0.18), (-0.24, 0.0, 0.18), (-0.34, 0.0, 0.18)]),
                tr_rot("lowerarm_r", sneak_walk_t, [(-0.74, 0.0, 0.0)] * 5),
            ],
        },
        # 34. Seated rest loop
        {
            "name": "S_SIT",
            "layer": 1,
            "loop": True,
            "move": False,
            "next": "S_SIT",
            "blend_in": 0.18,
            "blend_out": 0.18,
            "tracks": [
                tr_pos("pelvis", sit_t, [(0.0, 0.48, -0.06), (0.0, 0.486, -0.06), (0.0, 0.48, -0.06)]),
                tr_rot("spine_01", sit_t, [(0.06, 0.0, 0.0), (0.04, 0.02, 0.0), (0.06, 0.0, 0.0)]),
                tr_rot("thigh_l", sit_t, [(-1.42, 0.0, 0.06)] * 3),
                tr_rot("calf_l", sit_t, [(1.46, 0.0, 0.0)] * 3),
                tr_rot("thigh_r", sit_t, [(-1.42, 0.0, -0.06)] * 3),
                tr_rot("calf_r", sit_t, [(1.46, 0.0, 0.0)] * 3),
                tr_rot("upperarm_l", sit_t, [(-0.32, 0.0, -0.12), (-0.30, 0.0, -0.14), (-0.32, 0.0, -0.12)]),
                tr_rot("lowerarm_l", sit_t, [(-0.78, 0.0, 0.0)] * 3),
                tr_rot("upperarm_r", sit_t, [(-0.32, 0.0, 0.12), (-0.30, 0.0, 0.14), (-0.32, 0.0, 0.12)]),
                tr_rot("lowerarm_r", sit_t, [(-0.78, 0.0, 0.0)] * 3),
            ],
        },
        # 35. Stand up transition -> S_RUN
        {
            "name": "T_STANDUP",
            "layer": 1,
            "loop": False,
            "move": False,
            "next": "S_RUN",
            "blend_in": 0.12,
            "blend_out": 0.14,
            "tracks": [
                tr_pos("pelvis", stand_t, [(0.0, 0.48, -0.06), (0.0, 0.62, 0.04), (0.0, 0.80, 0.02), (0.0, 0.88, 0.0)]),
                tr_rot("spine_01", stand_t, [(0.08, 0.0, 0.0), (0.32, 0.0, 0.0), (0.12, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_l", stand_t, [(-1.42, 0.0, 0.06), (-0.98, 0.0, 0.04), (-0.32, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_l", stand_t, [(1.46, 0.0, 0.0), (1.18, 0.0, 0.0), (0.44, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("thigh_r", stand_t, [(-1.42, 0.0, -0.06), (-0.92, 0.0, -0.04), (-0.28, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("calf_r", stand_t, [(1.46, 0.0, 0.0), (1.10, 0.0, 0.0), (0.38, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", stand_t, [(-0.32, 0.0, -0.12), (-0.42, 0.0, -0.22), (-0.16, 0.0, -0.16), (0.06, 0.0, -0.10)]),
                tr_rot("upperarm_r", stand_t, [(-0.32, 0.0, 0.12), (-0.42, 0.0, 0.22), (-0.16, 0.0, 0.16), (0.06, 0.0, 0.10)]),
            ],
        },
        # 36. Dialog gesture 03 (layer 2 upper-body emphatic pointing gesture)
        {
            "name": "T_DIALOGGESTURE_03",
            "layer": 2,
            "loop": False,
            "move": False,
            "next": "",
            "blend_in": 0.18,
            "blend_out": 0.24,
            "tracks": [
                tr_rot("spine_02", g3_t, [(0.0, 0.0, 0.0), (0.08, -0.10, 0.0), (0.10, -0.06, 0.0), (0.04, -0.02, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("head", g3_t, [(0.0, 0.0, 0.0), (0.06, 0.08, 0.0), (-0.02, 0.06, 0.0), (0.02, 0.02, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_r", g3_t, [(0.06, 0.0, 0.10), (-0.92, 0.16, 0.18), (-1.12, 0.10, 0.14), (-0.54, 0.08, 0.12), (0.06, 0.0, 0.10)]),
                tr_rot("lowerarm_r", g3_t, [(-0.20, 0.0, 0.0), (-0.64, 0.0, 0.10), (-0.28, 0.0, 0.06), (-0.42, 0.0, 0.04), (-0.20, 0.0, 0.0)]),
                tr_rot("upperarm_l", g3_t, [(0.06, 0.0, -0.10), (-0.18, -0.08, -0.16), (-0.22, -0.06, -0.18), (-0.12, 0.0, -0.12), (0.06, 0.0, -0.10)]),
                tr_rot("lowerarm_l", g3_t, [(-0.18, 0.0, 0.0), (-0.48, 0.0, -0.06), (-0.52, 0.0, -0.08), (-0.34, 0.0, -0.04), (-0.18, 0.0, 0.0)]),
            ],
        },
        # 37. Dialog gesture 04 (layer 2 upper-body open-palms shrug)
        {
            "name": "T_DIALOGGESTURE_04",
            "layer": 2,
            "loop": False,
            "move": False,
            "next": "",
            "blend_in": 0.20,
            "blend_out": 0.26,
            "tracks": [
                tr_rot("spine_02", g4_t, [(0.0, 0.0, 0.0), (-0.04, 0.0, 0.0), (-0.06, 0.04, 0.0), (-0.02, 0.0, 0.0), (0.0, 0.0, 0.0)]),
                tr_rot("head", g4_t, [(0.0, 0.0, 0.0), (0.04, -0.06, 0.10), (0.02, 0.08, -0.08), (0.02, 0.0, 0.04), (0.0, 0.0, 0.0)]),
                tr_rot("clavicle_l", g4_t, [(0.0, 0.0, 0.0), (0.0, 0.0, 0.14), (0.0, 0.0, 0.16), (0.0, 0.0, 0.08), (0.0, 0.0, 0.0)]),
                tr_rot("clavicle_r", g4_t, [(0.0, 0.0, 0.0), (0.0, 0.0, -0.14), (0.0, 0.0, -0.16), (0.0, 0.0, -0.08), (0.0, 0.0, 0.0)]),
                tr_rot("upperarm_l", g4_t, [(0.06, 0.0, -0.10), (-0.44, -0.18, -0.42), (-0.48, -0.22, -0.46), (-0.26, -0.10, -0.26), (0.06, 0.0, -0.10)]),
                tr_rot("lowerarm_l", g4_t, [(-0.18, 0.0, 0.0), (-0.96, 0.0, -0.28), (-1.02, 0.0, -0.32), (-0.58, 0.0, -0.16), (-0.18, 0.0, 0.0)]),
                tr_rot("upperarm_r", g4_t, [(0.06, 0.0, 0.10), (-0.44, 0.18, 0.42), (-0.48, 0.22, 0.46), (-0.26, 0.10, 0.26), (0.06, 0.0, 0.10)]),
                tr_rot("lowerarm_r", g4_t, [(-0.20, 0.0, 0.0), (-0.96, 0.0, 0.28), (-1.02, 0.0, 0.32), (-0.58, 0.0, 0.16), (-0.20, 0.0, 0.0)]),
            ],
        },
    ]
    return clips


def build_humanoid_animations(out_dir: Path) -> Path:
    """Build open CC0 1.0 shared 24-bone humanoid RPG animation library (assets/engine-core/animations/humanoid_base.json)."""
    anim_dir = out_dir / "animations"
    anim_dir.mkdir(parents=True, exist_ok=True)

    # Canonical UE/MPFB 24-bone humanoid reference rig (glTF RH metres: +X Left, +Y Up, +Z Forward).
    skeleton: list[dict[str, Any]] = [
        {"name": "root",         "parent": -1, "translation": [ 0.00,  0.00,  0.00]},
        {"name": "pelvis",       "parent":  0, "translation": [ 0.00,  0.88,  0.00]},
        {"name": "spine_01",     "parent":  1, "translation": [ 0.00,  0.14,  0.00]},
        {"name": "spine_02",     "parent":  2, "translation": [ 0.00,  0.16,  0.00]},
        {"name": "spine_03",     "parent":  3, "translation": [ 0.00,  0.16,  0.00]},
        {"name": "neck_01",      "parent":  4, "translation": [ 0.00,  0.08,  0.00]},
        {"name": "head",         "parent":  5, "translation": [ 0.00,  0.12,  0.00]},
        {"name": "clavicle_l",   "parent":  4, "translation": [ 0.10,  0.00,  0.00]},
        {"name": "upperarm_l",   "parent":  7, "translation": [ 0.18, -0.04,  0.00]},
        {"name": "lowerarm_l",   "parent":  8, "translation": [ 0.04, -0.26,  0.00]},
        {"name": "hand_l",       "parent":  9, "translation": [ 0.01, -0.24,  0.02]},
        {"name": "clavicle_r",   "parent":  4, "translation": [-0.10,  0.00,  0.00]},
        {"name": "upperarm_r",   "parent": 11, "translation": [-0.18, -0.04,  0.00]},
        {"name": "lowerarm_r",   "parent": 12, "translation": [-0.04, -0.26,  0.00]},
        {"name": "hand_r",       "parent": 13, "translation": [-0.01, -0.24,  0.02]},
        {"name": "ZS_RIGHTHAND", "parent": 14, "translation": [ 0.00, -0.04,  0.04]},
        {"name": "thigh_l",      "parent":  1, "translation": [ 0.14, -0.04,  0.00]},
        {"name": "calf_l",       "parent": 16, "translation": [ 0.00, -0.40,  0.00]},
        {"name": "foot_l",       "parent": 17, "translation": [ 0.00, -0.38,  0.00]},
        {"name": "ball_l",       "parent": 18, "translation": [ 0.00, -0.06,  0.10]},
        {"name": "thigh_r",      "parent":  1, "translation": [-0.14, -0.04,  0.00]},
        {"name": "calf_r",       "parent": 20, "translation": [ 0.00, -0.40,  0.00]},
        {"name": "foot_r",       "parent": 21, "translation": [ 0.00, -0.38,  0.00]},
        {"name": "ball_r",       "parent": 22, "translation": [ 0.00, -0.06,  0.10]},
    ]

    payload = {
        "format": 1,
        "name": "engine-core-humanoid-base",
        "license": "CC0 1.0",
        "fps": 30,
        "skeleton": skeleton,
        "clips": _build_core_humanoid_clips(),
    }
    out_path = anim_dir / "humanoid_base.json"
    out_path.write_text(json.dumps(payload, separators=(",", ":"), ensure_ascii=True) + "\n", encoding="utf-8")
    return out_path


def build_humanoid_ue65_animations(out_dir: Path) -> Path:
    """Build optional CC0 1.0 65-bone UE/MPFB humanoid animation library (53 game_engine + 12 TWISTS)."""
    anim_dir = out_dir / "animations"
    anim_dir.mkdir(parents=True, exist_ok=True)

    # 23 core game_engine body bones (indices 0..22).
    skeleton: list[dict[str, Any]] = [
        {"name": "root",       "parent": -1, "translation": [ 0.00,  0.00,  0.00]},
        {"name": "pelvis",     "parent":  0, "translation": [ 0.00,  0.88,  0.00]},
        {"name": "spine_01",   "parent":  1, "translation": [ 0.00,  0.14,  0.00]},
        {"name": "spine_02",   "parent":  2, "translation": [ 0.00,  0.16,  0.00]},
        {"name": "spine_03",   "parent":  3, "translation": [ 0.00,  0.16,  0.00]},
        {"name": "neck_01",    "parent":  4, "translation": [ 0.00,  0.08,  0.00]},
        {"name": "head",       "parent":  5, "translation": [ 0.00,  0.12,  0.00]},
        {"name": "clavicle_l", "parent":  4, "translation": [ 0.10,  0.00,  0.00]},
        {"name": "upperarm_l", "parent":  7, "translation": [ 0.18, -0.04,  0.00]},
        {"name": "lowerarm_l", "parent":  8, "translation": [ 0.04, -0.26,  0.00]},
        {"name": "hand_l",     "parent":  9, "translation": [ 0.01, -0.24,  0.02]},
        {"name": "clavicle_r", "parent":  4, "translation": [-0.10,  0.00,  0.00]},
        {"name": "upperarm_r", "parent": 11, "translation": [-0.18, -0.04,  0.00]},
        {"name": "lowerarm_r", "parent": 12, "translation": [-0.04, -0.26,  0.00]},
        {"name": "hand_r",     "parent": 13, "translation": [-0.01, -0.24,  0.02]},
        {"name": "thigh_l",    "parent":  1, "translation": [ 0.14, -0.04,  0.00]},
        {"name": "calf_l",     "parent": 15, "translation": [ 0.00, -0.40,  0.00]},
        {"name": "foot_l",     "parent": 16, "translation": [ 0.00, -0.38,  0.00]},
        {"name": "ball_l",     "parent": 17, "translation": [ 0.00, -0.06,  0.10]},
        {"name": "thigh_r",    "parent":  1, "translation": [-0.14, -0.04,  0.00]},
        {"name": "calf_r",     "parent": 19, "translation": [ 0.00, -0.40,  0.00]},
        {"name": "foot_r",     "parent": 20, "translation": [ 0.00, -0.38,  0.00]},
        {"name": "ball_r",     "parent": 21, "translation": [ 0.00, -0.06,  0.10]},
    ]
    bone_idx = {b["name"]: i for i, b in enumerate(skeleton)}

    # 30 UE/MPFB finger phalanges (5 fingers x 3 phalanges x 2 hands) -> 23 + 30 = 53 game_engine bones.
    finger_layouts = [
        ("thumb",  ( 0.020, -0.032,  0.028), ( 0.006, -0.024,  0.014), ( 0.004, -0.020,  0.010)),
        ("index",  ( 0.008, -0.082,  0.024), ( 0.000, -0.032,  0.002), ( 0.000, -0.022,  0.001)),
        ("middle", ( 0.002, -0.086,  0.008), ( 0.000, -0.035,  0.001), ( 0.000, -0.024,  0.001)),
        ("ring",   (-0.004, -0.082, -0.008), ( 0.000, -0.032,  0.000), ( 0.000, -0.022,  0.000)),
        ("pinky",  (-0.010, -0.074, -0.022), ( 0.000, -0.026,  0.000), ( 0.000, -0.018,  0.000)),
    ]
    for side, sign in (("l", 1.0), ("r", -1.0)):
        hand_idx = bone_idx[f"hand_{side}"]
        for fname, p1, p2, p3 in finger_layouts:
            i1 = len(skeleton)
            skeleton.append({"name": f"{fname}_01_{side}", "parent": hand_idx, "translation": [round(sign * p1[0], 4), p1[1], p1[2]]})
            i2 = len(skeleton)
            skeleton.append({"name": f"{fname}_02_{side}", "parent": i1,       "translation": [round(sign * p2[0], 4), p2[1], p2[2]]})
            skeleton.append({"name": f"{fname}_03_{side}", "parent": i2,       "translation": [round(sign * p3[0], 4), p3[1], p3[2]]})

    # 12 analytical twist bones matching character-tool/src/character_tool/body/rig_parts.py TWISTS -> 53 + 12 = 65 bones exact.
    twist_layouts = [
        ("upperarm_twist_01", "upperarm", (0.000,  0.000, 0.000)),
        ("upperarm_twist_02", "upperarm", (0.020, -0.130, 0.000)),
        ("lowerarm_twist_02", "lowerarm", (0.005, -0.120, 0.010)),
        ("lowerarm_twist_01", "lowerarm", (0.010, -0.240, 0.020)),
        ("thigh_twist_01",    "thigh",    (0.000,  0.000, 0.000)),
        ("thigh_twist_02",    "thigh",    (0.000, -0.200, 0.000)),
    ]
    for side, sign in (("l", 1.0), ("r", -1.0)):
        for tname, pname, offset in twist_layouts:
            skeleton.append({
                "name": f"{tname}_{side}",
                "parent": bone_idx[f"{pname}_{side}"],
                "translation": [round(sign * offset[0], 4), offset[1], offset[2]],
            })

    assert len(skeleton) == 65, f"Expected 65 UE/MPFB bones, got {len(skeleton)}"

    # Compact finger pose builder: curl > 0 bends fingers inward (grip/fist), curl < 0 opens palm.
    def _q4(rx: float = 0.0, ry: float = 0.0, rz: float = 0.0) -> list[float]:
        q = _quat_euler(rx, ry, rz)
        return [round(v, 4) if abs(v) >= 5e-5 else 0 for v in q]

    def _tr_rot4(bone: str, times: list[float], eulers: list[tuple[float, float, float]]) -> dict[str, Any]:
        return {
            "bone": bone,
            "times": [0 if t == 0.0 else round(t, 3) for t in times],
            "rotation": [_q4(*e) for e in eulers],
        }

    def finger_tracks_for_hand(
        side: str,
        curl: float,
        index_curl: float | None = None,
        thumb_curl: float | None = None,
        include_distal: bool = True,
    ) -> list[dict[str, Any]]:
        sign = 1.0 if side == "l" else -1.0
        out: list[dict[str, Any]] = []
        ic = curl if index_curl is None else index_curl
        tc = (curl * 0.55) if thumb_curl is None else thumb_curl
        # Thumb curls diagonally across palm; other 4 fingers curl around local Z (side-mirrored).
        out.append(_tr_rot4(f"thumb_01_{side}", [0.0], [(round(tc * 0.45, 4), 0.0, round(-sign * tc * 0.55, 4))]))
        out.append(_tr_rot4(f"thumb_02_{side}", [0.0], [(0.0, 0.0, round(-sign * tc * 0.65, 4))]))
        if include_distal:
            out.append(_tr_rot4(f"thumb_03_{side}", [0.0], [(0.0, 0.0, round(-sign * tc * 0.50, 4))]))
        for fname, scale in (("index", 1.0), ("middle", 1.05), ("ring", 1.08), ("pinky", 1.12)):
            c = ic if fname == "index" else curl * scale
            out.append(_tr_rot4(f"{fname}_01_{side}", [0.0], [(0.0, 0.0, round(-sign * c * 0.85, 4))]))
            out.append(_tr_rot4(f"{fname}_02_{side}", [0.0], [(0.0, 0.0, round(-sign * c * 0.95, 4))]))
            if include_distal:
                out.append(_tr_rot4(f"{fname}_03_{side}", [0.0], [(0.0, 0.0, round(-sign * c * 0.70, 4))]))
        return out

    def dynamic_finger_tracks(side: str, times: list[float], curls: list[float], index_curls: list[float] | None = None) -> list[dict[str, Any]]:
        sign = 1.0 if side == "l" else -1.0
        out: list[dict[str, Any]] = []
        ics = curls if index_curls is None else index_curls
        out.append(_tr_rot4(f"thumb_01_{side}", times, [(round(c * 0.25, 4), 0.0, round(-sign * c * 0.30, 4)) for c in curls]))
        out.append(_tr_rot4(f"thumb_02_{side}", times, [(0.0, 0.0, round(-sign * c * 0.36, 4)) for c in curls]))
        out.append(_tr_rot4(f"thumb_03_{side}", times, [(0.0, 0.0, round(-sign * c * 0.28, 4)) for c in curls]))
        for fname, scale in (("index", 1.0), ("middle", 1.04), ("ring", 1.08), ("pinky", 1.12)):
            cs = ics if fname == "index" else [c * scale for c in curls]
            out.append(_tr_rot4(f"{fname}_01_{side}", times, [(0.0, 0.0, round(-sign * c * 0.85, 4)) for c in cs]))
            out.append(_tr_rot4(f"{fname}_02_{side}", times, [(0.0, 0.0, round(-sign * c * 0.95, 4)) for c in cs]))
            out.append(_tr_rot4(f"{fname}_03_{side}", times, [(0.0, 0.0, round(-sign * c * 0.70, 4)) for c in cs]))
        return out

    def arm_twist_tracks(side: str, times: list[float], upper_yaws: list[float], hand_yaws: list[float]) -> list[dict[str, Any]]:
        return [
            _tr_rot4(f"upperarm_twist_01_{side}", times, [(0.0, round(-1.0 * y, 4), 0.0) for y in upper_yaws]),
            _tr_rot4(f"upperarm_twist_02_{side}", times, [(0.0, round(-0.5 * y, 4), 0.0) for y in upper_yaws]),
            _tr_rot4(f"lowerarm_twist_02_{side}", times, [(0.0, round( 0.5 * y, 4), 0.0) for y in hand_yaws]),
            _tr_rot4(f"lowerarm_twist_01_{side}", times, [(0.0, round( 1.0 * y, 4), 0.0) for y in hand_yaws]),
        ]

    # Classify clips into hand-pose / twist profiles so all 65 bones are authored cleanly within < 150 KiB.
    grip_1h_clips = {"S_1HATTACK", "T_1HATTACKL", "T_1HATTACKR", "T_1HPARADE_0"}
    grip_2h_clips = {"S_2HATTACK", "T_2HATTACKL", "T_2HATTACKR", "T_2HPARADE_0"}
    fist_clips = {"S_FISTATTACK"}
    cast_clips = {"T_CAST", "T_HEA_CAST"}
    bow_clips = {"T_BOW_AIM", "T_BOW_SHOOT"}
    gesture_clips = {"T_DIALOGGESTURE_01", "T_DIALOGGESTURE_02", "T_DIALOGGESTURE_03", "T_DIALOGGESTURE_04"}
    full_relaxed_clips = {"S_RUN", "S_WALK", "S_WALKL", "S_RUNL", "S_SNEAK", "S_SIT", "T_DEAD", "S_DEAD"}

    clips = _build_core_humanoid_clips()
    for clip in clips:
        cname = clip["name"]
        tracks = clip["tracks"]
        dur = max(t["times"][-1] for t in tracks)
        if cname in grip_1h_clips:
            tracks.extend(finger_tracks_for_hand("r", 1.15))
            tracks.extend(finger_tracks_for_hand("l", 0.35, include_distal=False))
            tracks.extend(arm_twist_tracks("r", [0.0, round(dur * 0.5, 3), dur], [0.0, 0.38, 0.0], [0.0, 0.28, 0.0]))
        elif cname in grip_2h_clips:
            tracks.extend(finger_tracks_for_hand("r", 1.18))
            tracks.extend(finger_tracks_for_hand("l", 1.18))
            tracks.extend(arm_twist_tracks("r", [0.0, round(dur * 0.5, 3), dur], [0.0, 0.32, 0.0], [0.0, 0.24, 0.0]))
            tracks.extend(arm_twist_tracks("l", [0.0, round(dur * 0.5, 3), dur], [0.0, -0.32, 0.0], [0.0, -0.24, 0.0]))
        elif cname in fist_clips:
            tracks.extend(finger_tracks_for_hand("r", 1.28))
            tracks.extend(finger_tracks_for_hand("l", 1.20))
            tracks.extend(arm_twist_tracks("r", [0.0, round(dur * 0.5, 3), dur], [0.0, 0.14, 0.0], [0.0, 0.45, 0.0]))
        elif cname in bow_clips:
            if cname == "T_BOW_AIM":
                tracks.extend(finger_tracks_for_hand("l", 1.10))
                tracks.extend(finger_tracks_for_hand("r", 0.85, index_curl=0.95, thumb_curl=0.25))
            else:
                tracks.extend(finger_tracks_for_hand("l", 1.05))
                tracks.extend(dynamic_finger_tracks("r", [0.0, 0.10, dur], [0.88, 0.15, 0.25]))
            tracks.extend(arm_twist_tracks("r", [0.0, dur], [-0.45, -0.10], [0.22, 0.0]))
        elif cname in cast_clips:
            tracks.extend(dynamic_finger_tracks("l", [0.0, round(dur * 0.45, 3), dur], [0.35, -0.14, 0.24]))
            tracks.extend(dynamic_finger_tracks("r", [0.0, round(dur * 0.45, 3), dur], [0.35, -0.14, 0.24]))
            tracks.extend(arm_twist_tracks("l", [0.0, round(dur * 0.45, 3), dur], [0.0, -0.26, 0.0], [0.0, -0.40, 0.0]))
            tracks.extend(arm_twist_tracks("r", [0.0, round(dur * 0.45, 3), dur], [0.0,  0.26, 0.0], [0.0,  0.40, 0.0]))
        elif cname in gesture_clips:
            if cname == "T_DIALOGGESTURE_03":
                # Emphatic pointing: right index extended, other fingers curled.
                tracks.extend(dynamic_finger_tracks("r", [0.0, round(dur * 0.45, 3), dur], [0.28, 1.05, 0.28], [0.24, 0.04, 0.24]))
                tracks.extend(finger_tracks_for_hand("l", 0.26))
            elif cname == "T_DIALOGGESTURE_04":
                # Open-palms shrug on both hands.
                tracks.extend(dynamic_finger_tracks("l", [0.0, round(dur * 0.45, 3), dur], [0.26, -0.12, 0.26]))
                tracks.extend(dynamic_finger_tracks("r", [0.0, round(dur * 0.45, 3), dur], [0.26, -0.12, 0.26]))
            else:
                tracks.extend(dynamic_finger_tracks("r", [0.0, round(dur * 0.45, 3), dur], [0.26, 0.06, 0.26]))
                tracks.extend(dynamic_finger_tracks("l", [0.0, round(dur * 0.45, 3), dur], [0.26, 0.12, 0.26]))
            tracks.extend(arm_twist_tracks("r", [0.0, round(dur * 0.45, 3), dur], [0.0, 0.14, 0.0], [0.0, 0.34, 0.0]))
            tracks.extend(arm_twist_tracks("l", [0.0, round(dur * 0.45, 3), dur], [0.0, -0.14, 0.0], [0.0, -0.34, 0.0]))
        else:
            # Relaxed natural curl for idle, locomotion, sneak, sit, stumble, death.
            curl = 0.24 if cname not in {"S_DEAD", "T_DEAD"} else 0.42
            distal = cname in full_relaxed_clips
            tracks.extend(finger_tracks_for_hand("l", curl, include_distal=distal))
            tracks.extend(finger_tracks_for_hand("r", curl, include_distal=distal))
            if cname in {"S_WALKL", "S_RUNL", "S_WALKBL", "S_SNEAKL"}:
                tracks.extend([
                    _tr_rot4("thigh_twist_01_l", [0.0, round(dur * 0.5, 3), dur], [(0.0, -0.08, 0.0), (0.0, 0.08, 0.0), (0.0, -0.08, 0.0)]),
                    _tr_rot4("thigh_twist_02_l", [0.0, round(dur * 0.5, 3), dur], [(0.0, -0.04, 0.0), (0.0, 0.04, 0.0), (0.0, -0.04, 0.0)]),
                    _tr_rot4("thigh_twist_01_r", [0.0, round(dur * 0.5, 3), dur], [(0.0,  0.08, 0.0), (0.0, -0.08, 0.0), (0.0,  0.08, 0.0)]),
                    _tr_rot4("thigh_twist_02_r", [0.0, round(dur * 0.5, 3), dur], [(0.0,  0.04, 0.0), (0.0, -0.04, 0.0), (0.0,  0.04, 0.0)]),
                ])

    payload = {
        "format": 1,
        "name": "engine-core-humanoid-ue65",
        "license": "CC0 1.0",
        "fps": 30,
        "skeleton": skeleton,
        "clips": clips,
    }
    out_path = anim_dir / "humanoid_ue65.json"
    out_path.write_text(json.dumps(payload, separators=(",", ":"), ensure_ascii=True) + "\n", encoding="utf-8")
    return out_path


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build assets/engine-core open asset package.")
    parser.add_argument("--out", default="assets/engine-core", help="Output directory")
    parser.add_argument("--font", default=None, help="Path to the OFL PT_Serif-Web-Regular.ttf (see assets/engine-core/LICENSE.md)")
    parser.add_argument("--animations-only", action="store_true", help="Only regenerate animations/humanoid_base.json and humanoid_ue65.json")
    args = parser.parse_args(list(argv) if argv is not None else None)

    out_dir = Path(args.out)
    if args.animations_only:
        base_path = build_humanoid_animations(out_dir)
        ue65_path = build_humanoid_ue65_animations(out_dir)
        print(f"Built {base_path} ({base_path.stat().st_size / 1024:.1f} KiB)")
        print(f"Built {ue65_path} ({ue65_path.stat().st_size / 1024:.1f} KiB)")
        return 0

    font_path = find_font_path(args.font)
    build_font_atlas(out_dir, font_path)
    build_ui_textures(out_dir / "textures")
    build_sky_textures(out_dir / "textures")
    build_humanoid_animations(out_dir)
    build_humanoid_ue65_animations(out_dir)

    total = sum(p.stat().st_size for p in out_dir.rglob("*") if p.is_file())
    print(f"Built engine-core in {out_dir} using {font_path.name} ({total / 1024:.1f} KiB total)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
