from __future__ import annotations

import hashlib
import math
import os
import tempfile
from collections.abc import Iterable
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH = 1080
BACKGROUND_TOP = (6, 9, 24)
BACKGROUND_BOTTOM = (10, 17, 38)
WHITE = (244, 248, 255)
MUTED = (149, 168, 201)
CYAN = (55, 213, 255)
BLUE = (84, 127, 255)
PURPLE = (161, 93, 255)
GREEN = (64, 228, 144)
RED = (255, 84, 113)
AMBER = (255, 194, 76)
CARD = (10, 18, 41, 228)
CARD_ALT = (16, 25, 53, 234)
DARK_GLASS = (6, 11, 28, 196)


@dataclass(frozen=True, slots=True)
class InstrumentVisual:
    display: str
    primary: str
    secondary: str | None
    category: str


@dataclass(frozen=True, slots=True)
class Layout:
    height: int
    hero_box: tuple[int, int, int, int]
    brand_box: tuple[int, int, int, int]
    type_box: tuple[int, int, int, int]
    symbol_box: tuple[int, int, int, int]
    entry_box: tuple[int, int, int, int]
    stop_box: tuple[int, int, int, int]
    target_strip_box: tuple[int, int, int, int]
    target_start_y: int
    risk_box: tuple[int, int, int, int]
    footer_box: tuple[int, int, int, int]


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates: list[str] = []
    if os.name == "nt":
        win = os.environ.get("WINDIR", "C:/Windows")
        candidates.extend(
            [
                os.path.join(win, "Fonts", "segoeuib.ttf" if bold else "segoeui.ttf"),
                os.path.join(win, "Fonts", "arialbd.ttf" if bold else "arial.ttf"),
            ]
        )
    else:
        candidates.extend(
            [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
                if bold
                else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
                if bold
                else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
            ]
        )
    for path in candidates:
        if not os.path.exists(path):
            continue
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: int,
    start_size: int,
    min_size: int = 20,
    *,
    bold: bool = True,
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for size in range(start_size, min_size - 1, -2):
        font = _load_font(size, bold=bold)
        box = draw.textbbox((0, 0), text, font=font)
        if box[2] - box[0] <= max_width:
            return font
    return _load_font(min_size, bold=bold)


def _fit_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: int,
    start_size: int,
    min_size: int = 16,
    *,
    bold: bool = True,
) -> tuple[str, ImageFont.FreeTypeFont | ImageFont.ImageFont]:
    clean = str(text)
    font = _fit_font(draw, clean, max_width, start_size, min_size, bold=bold)
    box = draw.textbbox((0, 0), clean, font=font)
    if box[2] - box[0] <= max_width:
        return clean, font
    suffix = "…"
    while clean:
        candidate = clean[:-1] + suffix
        box = draw.textbbox((0, 0), candidate, font=font)
        if box[2] - box[0] <= max_width:
            return candidate, font
        clean = clean[:-1]
    return suffix, font


def _exact_symbol_layout(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: int,
) -> tuple[list[str], ImageFont.FreeTypeFont | ImageFont.ImageFont]:
    clean = str(text)
    for size in range(64, 17, -2):
        font = _load_font(size, bold=True)
        box = draw.textbbox((0, 0), clean, font=font)
        if box[2] - box[0] <= max_width:
            return [clean], font

    midpoint = len(clean) // 2
    candidates = [index + 1 for index, char in enumerate(clean) if char in "/-_:."]
    candidates.extend(range(1, len(clean)))
    for split_at in sorted(set(candidates), key=lambda idx: abs(idx - midpoint)):
        lines = [clean[:split_at], clean[split_at:]]
        if not all(lines):
            continue
        for size in range(40, 11, -2):
            font = _load_font(size, bold=True)
            widths = [draw.textbbox((0, 0), line, font=font)[2] for line in lines]
            if max(widths) <= max_width:
                return lines, font
    raise ValueError("symbol is too wide to render safely")


def _draw_symbol_exact(draw: ImageDraw.ImageDraw, text: str, box: tuple[int, int, int, int]) -> None:
    lines, font = _exact_symbol_layout(draw, text, box[2] - box[0])
    line_boxes = [draw.textbbox((0, 0), line, font=font) for line in lines]
    heights = [bounds[3] - bounds[1] for bounds in line_boxes]
    gap = 4 if len(lines) > 1 else 0
    total_height = sum(heights) + gap * (len(lines) - 1)
    y = box[1] + (box[3] - box[1] - total_height) / 2
    for line, bounds, height in zip(lines, line_boxes, heights, strict=True):
        width = bounds[2] - bounds[0]
        x = box[0] + (box[2] - box[0] - width) / 2
        draw.text((x, y - bounds[1]), line, font=font, fill=WHITE)
        y += height + gap


def _clean_symbol(symbol: str) -> str:
    value = (symbol or "").strip()
    if not value:
        raise ValueError("symbol is required")
    return value


def _compact_symbol(symbol: str) -> str:
    return "".join(ch for ch in symbol.upper() if ch.isalnum())


def _instrument_visual(symbol: str) -> InstrumentVisual:
    display = _clean_symbol(symbol)
    analysis_symbol = display.split(".", 1)[0]
    compact = _compact_symbol(analysis_symbol)
    known_pairs = (
        "USDT",
        "USDC",
        "USD",
        "EUR",
        "GBP",
        "JPY",
        "AUD",
        "CAD",
        "CHF",
        "NZD",
        "BTC",
        "ETH",
        "XAU",
        "XAG",
    )
    secondary: str | None = None
    primary = compact[:6] or display[:6]

    for separator in ("/", "-", ":", "_"):
        if separator in display:
            parts = [part.strip().upper() for part in display.split(separator) if part.strip()]
            if len(parts) >= 2:
                primary, secondary = parts[0][:6], parts[1][:6]
                break

    if secondary is None:
        for quote in known_pairs:
            quote_at = compact.rfind(quote)
            suffix_length = len(compact) - (quote_at + len(quote)) if quote_at >= 0 else 999
            if quote_at > 0 and suffix_length <= 4:
                primary = compact[:quote_at][:6]
                secondary = quote
                break

    if compact.startswith(("XAU", "XAG")):
        category = "METAL"
    elif compact.startswith(("BTC", "ETH", "SOL", "XRP", "DOGE", "ADA")):
        category = "CRYPTO"
    elif any(key in compact for key in ("US100", "NAS100", "USTEC", "US30", "SPX", "GER40", "DAX", "UK100")):
        category = "INDEX"
    elif any(key in compact for key in ("OIL", "WTI", "BRENT", "BRN", "NGAS")):
        category = "ENERGY"
    elif secondary and primary in known_pairs and secondary in known_pairs:
        category = "FOREX"
    else:
        category = "MARKET"

    return InstrumentVisual(display=display, primary=primary or "MARKET", secondary=secondary, category=category)


def _hex_seed(*values: str) -> int:
    digest = hashlib.sha256("|".join(values).encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def _rounded_card(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    *,
    fill: tuple[int, int, int, int] = CARD,
    outline: tuple[int, int, int] = BLUE,
    radius: int = 28,
    width: int = 2,
    glow: bool = False,
) -> None:
    if glow:
        x1, y1, x2, y2 = box
        for step, alpha in ((12, 14), (8, 22), (4, 34)):
            draw.rounded_rectangle(
                (x1 - step, y1 - step, x2 + step, y2 + step),
                radius=radius + step,
                outline=outline + (alpha,),
                width=2,
            )
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline + (220,), width=width)


def _center_text(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    fill: tuple[int, int, int],
    *,
    y_offset: int = 0,
) -> None:
    bounds = draw.textbbox((0, 0), text, font=font)
    width = bounds[2] - bounds[0]
    height = bounds[3] - bounds[1]
    x = box[0] + (box[2] - box[0] - width) / 2
    y = box[1] + (box[3] - box[1] - height) / 2 - bounds[1] + y_offset
    draw.text((x, y), text, font=font, fill=fill)


def _badge(draw: ImageDraw.ImageDraw, center: tuple[int, int], text: str, color: tuple[int, int, int], *, radius: int = 42) -> None:
    cx, cy = center
    draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(10, 18, 38, 246), outline=color + (235,), width=3)
    font = _load_font(28, bold=True)
    max_width = int(radius * 1.45)
    for size in range(28, 7, -1):
        candidate = _load_font(size, bold=True)
        bounds = draw.textbbox((0, 0), text, font=candidate)
        if bounds[2] - bounds[0] <= max_width:
            font = candidate
            break
    _center_text(draw, (cx - radius, cy - radius, cx + radius, cy + radius), text, font, WHITE)


def _build_layout(target_count: int) -> Layout:
    extra = max(0, target_count - 3) * 82
    height = 1460 + extra
    brand_box = (420, 84, 1018, 214)
    type_box = (420, 236, 1018, 388)
    symbol_box = (420, 408, 1018, 560)
    entry_box = (420, 580, 1018, 660)
    stop_box = (420, 676, 1018, 756)
    targets_top = 776
    strip_h = target_count * 74 + 14
    target_strip_box = (420, targets_top, 498, targets_top + strip_h)
    risk_top = targets_top + strip_h + 20
    risk_box = (516, risk_top, 1018, risk_top + 78)
    footer_top = risk_top + 106
    footer_box = (34, footer_top, 1018, footer_top + 122)
    hero_box = (34, 84, 392, footer_top - 26)
    return Layout(
        height=height,
        hero_box=hero_box,
        brand_box=brand_box,
        type_box=type_box,
        symbol_box=symbol_box,
        entry_box=entry_box,
        stop_box=stop_box,
        target_strip_box=target_strip_box,
        target_start_y=targets_top,
        risk_box=risk_box,
        footer_box=footer_box,
    )


def _gradient_background(img: Image.Image) -> None:
    width, height = img.size
    draw = ImageDraw.Draw(img, "RGBA")
    for y in range(height):
        t = y / max(1, height - 1)
        color = tuple(int(BACKGROUND_TOP[i] * (1 - t) + BACKGROUND_BOTTOM[i] * t) for i in range(3))
        draw.line((0, y, width, y), fill=color + (255,))

    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow, "RGBA")
    gd.ellipse((-220, -140, 420, 420), fill=PURPLE + (72,))
    gd.ellipse((560, -160, width + 180, 430), fill=CYAN + (40,))
    gd.ellipse((130, height - 520, 860, height + 180), fill=BLUE + (38,))
    gd.ellipse((650, height - 520, width + 160, height - 60), fill=PURPLE + (24,))
    glow = glow.filter(ImageFilter.GaussianBlur(100))
    img.alpha_composite(glow)


def _draw_grid(img: Image.Image) -> None:
    width, height = img.size
    draw = ImageDraw.Draw(img, "RGBA")
    for x in range(0, width, 56):
        draw.line((x, 0, x, height), fill=(16, 34, 63, 80), width=1)
    for y in range(0, height, 56):
        draw.line((0, y, width, y), fill=(16, 34, 63, 74), width=1)
    for x in range(52, width, 104):
        draw.line((x, 0, x - 44, height), fill=(255, 255, 255, 13), width=1)


def _draw_vortex(img: Image.Image, center: tuple[int, int], max_radius: int, palette: list[tuple[int, int, int]], alpha: int) -> None:
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    cx, cy = center
    for layer in range(22):
        color = palette[layer % len(palette)]
        points: list[tuple[int, int]] = []
        start_angle = layer * 0.28
        for step in range(120):
            t = step / 119
            angle = start_angle + t * 6.1
            radius = max_radius * (1 - t * 0.9)
            x = int(cx + radius * math.cos(angle) * (1.18 + t * 0.22))
            y = int(cy + radius * math.sin(angle) * (0.58 + t * 0.18))
            points.append((x, y))
        draw.line(points, fill=color + (max(16, alpha - layer * 4),), width=max(2, 11 - layer // 2))
    img.alpha_composite(overlay.filter(ImageFilter.GaussianBlur(4)))


def _draw_tornado(img: Image.Image, box: tuple[int, int, int, int]) -> None:
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    x1, y1, x2, y2 = box
    mid = (x1 + x2) // 2
    height = y2 - y1
    palette = [PURPLE, BLUE, CYAN]
    for idx in range(14):
        t = idx / 13
        width = int((x2 - x1) * (1.0 - t * 0.82))
        ring_h = int(40 + t * 18)
        cy = y1 + int(t * height)
        left = mid - width // 2
        right = mid + width // 2
        color = palette[idx % len(palette)]
        draw.arc((left, cy - ring_h // 2, right, cy + ring_h // 2), 192, 350, fill=color + (105,), width=max(3, 9 - idx // 2))
    funnel = [
        (mid - 156, y1 + 16),
        (mid + 142, y1 + 16),
        (mid + 72, y1 + 166),
        (mid + 18, y2 - 14),
        (mid - 20, y2 - 14),
        (mid - 74, y1 + 166),
    ]
    draw.polygon(funnel, fill=(110, 87, 255, 36))
    for idx in range(34):
        px = x1 + (idx * 53) % max(1, x2 - x1)
        py = y2 - 28 - (idx * 19) % 108
        color = palette[idx % len(palette)]
        draw.ellipse((px, py, px + 7, py + 7), fill=color + (120,))
        draw.line((px, py, px + 20, py - 7), fill=color + (70,), width=2)
    img.alpha_composite(overlay.filter(ImageFilter.GaussianBlur(1)))


def _draw_energy_streaks(img: Image.Image, seed: int) -> None:
    width, height = img.size
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    palette = [PURPLE, BLUE, CYAN]
    for idx in range(44):
        x = (seed * (idx + 5) + idx * 83) % (width + 320) - 160
        y = (seed // (idx + 7) + idx * 61) % (height + 240) - 120
        length = 140 + (idx % 7) * 28
        color = palette[idx % len(palette)]
        draw.line((x, y, x + length, y + length // 2), fill=color + (26,), width=2)
    img.alpha_composite(overlay.filter(ImageFilter.GaussianBlur(1)))


def _draw_background_scene(img: Image.Image, seed: int) -> None:
    _gradient_background(img)
    _draw_grid(img)
    _draw_vortex(img, (244, 258), 250, [PURPLE, BLUE, CYAN], alpha=128)
    _draw_vortex(img, (236, 790), 310, [BLUE, PURPLE, CYAN], alpha=110)
    _draw_tornado(img, (40, 170, 415, img.height - 240))
    _draw_energy_streaks(img, seed)


def _draw_hero_scene(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], side: str, seed: int, instrument: InstrumentVisual) -> None:
    _rounded_card(draw, box, fill=DARK_GLASS, outline=PURPLE, radius=34, glow=True)
    x1, y1, x2, y2 = box
    draw.text((x1 + 26, y1 + 24), "STORM PRESSURE", font=_load_font(20, bold=True), fill=WHITE)
    draw.text((x1 + 26, y1 + 54), "Cinematic signal scene", font=_load_font(15, bold=False), fill=MUTED)
    _badge(draw, (x1 + 74, y1 + 124), instrument.primary, CYAN)
    if instrument.secondary:
        _badge(draw, (x1 + 168, y1 + 124), instrument.secondary, PURPLE, radius=38)
    draw.text((x1 + 210, y1 + 92), instrument.category, font=_load_font(18, bold=True), fill=CYAN)
    draw.text((x1 + 210, y1 + 124), "MARKET", font=_load_font(14, bold=True), fill=MUTED)

    chart_box = (x1 + 20, y1 + 190, x2 - 20, y1 + 480)
    _rounded_card(draw, chart_box, fill=(6, 14, 31, 176), outline=CYAN if side == "BUY" else RED, radius=28)
    draw.text((chart_box[0] + 18, chart_box[1] + 16), "TREND WAVE", font=_load_font(16, bold=True), fill=WHITE)
    _draw_trend_chart(draw, (chart_box[0] + 18, chart_box[1] + 46, chart_box[2] - 18, chart_box[3] - 18), side, seed)

    phrase_box = (x1 + 20, y2 - 180, x2 - 20, y2 - 20)
    _rounded_card(draw, phrase_box, fill=(7, 14, 31, 210), outline=PURPLE, radius=28)
    draw.text((phrase_box[0] + 20, phrase_box[1] + 20), "TRADE THE STORM", font=_load_font(18, bold=True), fill=WHITE)
    draw.text((phrase_box[0] + 20, phrase_box[1] + 48), "Ride chaos with discipline and precision.", font=_load_font(14, bold=False), fill=MUTED)
    chip = "BULLISH" if side == "BUY" else "BEARISH"
    chip_color = CYAN if side == "BUY" else RED
    chip_box = (phrase_box[0] + 20, phrase_box[1] + 88, phrase_box[0] + 166, phrase_box[1] + 128)
    _rounded_card(draw, chip_box, fill=(8, 19, 40, 236), outline=chip_color, radius=18)
    _center_text(draw, chip_box, chip, _load_font(18, bold=True), chip_color)


def _draw_trend_chart(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], side: str, seed: int) -> None:
    x1, y1, x2, y2 = box
    for frac in (0.25, 0.5, 0.75):
        y = y1 + int((y2 - y1) * frac)
        draw.line((x1, y, x2, y), fill=(255, 255, 255, 26), width=1)
    for frac in (0.2, 0.4, 0.6, 0.8):
        x = x1 + int((x2 - x1) * frac)
        draw.line((x, y1, x, y2), fill=(255, 255, 255, 18), width=1)

    points: list[tuple[int, int]] = []
    span = x2 - x1
    steps = 8
    for idx in range(steps + 1):
        t = idx / steps
        base_y = y2 - int((y2 - y1) * (0.18 + t * 0.54)) if side == "BUY" else y1 + int((y2 - y1) * (0.18 + t * 0.54))
        jitter = ((seed >> (idx * 4)) & 15) - 7
        curve = math.sin(t * math.pi * 2.4) * 16
        points.append((x1 + int(span * t), int(base_y + jitter * 2 + curve)))

    color = GREEN if side == "BUY" else RED
    shadow_points = [(x, y + 10) for x, y in points]
    draw.line(shadow_points, fill=color + (70,), width=18)
    draw.line(points, fill=color + (235,), width=6)
    for px, py in points:
        draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill=WHITE, outline=color + (255,), width=2)

    last_x, last_y = points[-1]
    if side == "BUY":
        arrow = [(last_x - 26, last_y + 16), (last_x, last_y - 14), (last_x + 12, last_y + 2)]
    else:
        arrow = [(last_x - 26, last_y - 16), (last_x, last_y + 14), (last_x + 12, last_y - 2)]
    draw.line(arrow[:2], fill=color + (255,), width=6)
    draw.line(arrow[1:], fill=color + (255,), width=6)


def _draw_brand_panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], brand: str, side: str) -> None:
    _rounded_card(draw, box, fill=DARK_GLASS, outline=PURPLE, radius=30, glow=True)
    brand_text, brand_font = _fit_text(draw, brand, box[2] - box[0] - 44, 60, 20)
    draw.text((box[0] + 22, box[1] + 18), brand_text, font=brand_font, fill=WHITE)
    tagline = "TRADE THE STORM • RIDE THE TREND"
    draw.text((box[0] + 26, box[1] + 88), tagline, font=_load_font(16, bold=True), fill=MUTED)
    pill = (box[2] - 180, box[1] + 22, box[2] - 26, box[1] + 78)
    color = GREEN if side == "BUY" else RED
    _rounded_card(draw, pill, fill=(9, 18, 39, 236), outline=color, radius=22)
    _center_text(draw, pill, side, _load_font(26, bold=True), color)


def _draw_type_panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], side: str) -> None:
    color = GREEN if side == "BUY" else RED
    _rounded_card(draw, box, fill=CARD, outline=PURPLE, radius=28, glow=True)
    draw.text((box[0] + 24, box[1] + 18), "SIGNAL TYPE", font=_load_font(18, bold=True), fill=WHITE)
    inner = (box[0] + 20, box[1] + 48, box[2] - 20, box[3] - 18)
    _rounded_card(draw, inner, fill=(9, 17, 35, 210), outline=color, radius=24)
    _center_text(draw, inner, side, _fit_font(draw, side, inner[2] - inner[0] - 100, 78, 28), color, y_offset=-4)
    _draw_direction_chevrons(draw, (inner[0] + 18, inner[1] + 20, inner[0] + 92, inner[3] - 20), side, color)
    _draw_direction_chevrons(draw, (inner[2] - 92, inner[1] + 20, inner[2] - 18, inner[3] - 20), side, color)


def _draw_direction_chevrons(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], side: str, color: tuple[int, int, int]) -> None:
    x1, y1, x2, y2 = box
    step_h = (y2 - y1 - 18) // 3
    for idx in range(3):
        top = y1 + idx * step_h
        if side == "BUY":
            points = [(x1 + 6, top + step_h - 8), (x1 + 26, top + 8), (x1 + 46, top + step_h - 8)]
        else:
            points = [(x1 + 6, top + 8), (x1 + 26, top + step_h - 8), (x1 + 46, top + 8)]
        draw.line(points, fill=color + (255,), width=5, joint="curve")


def _draw_symbol_panel(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], instrument: InstrumentVisual) -> None:
    _rounded_card(draw, box, fill=CARD_ALT, outline=PURPLE, radius=28, glow=True)
    draw.text((box[0] + 24, box[1] + 18), "SYMBOL", font=_load_font(18, bold=True), fill=WHITE)
    _draw_symbol_exact(draw, instrument.display, (box[0] + 24, box[1] + 42, box[2] - 24, box[3] - 16))
    if instrument.secondary:
        _badge(draw, (box[2] - 124, box[1] + 74), instrument.secondary, CYAN, radius=30)


def _draw_value_row(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    label: str,
    value: str,
    accent: tuple[int, int, int],
    icon_label: str,
    *,
    fill: tuple[int, int, int, int],
) -> None:
    _rounded_card(draw, box, fill=fill, outline=accent, radius=22)
    icon_box = (box[0] + 16, box[1] + 12, box[0] + 72, box[3] - 12)
    _rounded_card(draw, icon_box, fill=(8, 17, 36, 236), outline=accent, radius=18)
    _center_text(draw, icon_box, icon_label, _load_font(18, bold=True), WHITE)
    draw.text((box[0] + 92, box[1] + 15), label, font=_load_font(20, bold=True), fill=WHITE)
    value_font = _fit_font(draw, value, box[2] - box[0] - 220, 42, 14)
    bounds = draw.textbbox((0, 0), value, font=value_font)
    draw.text((box[2] - 22 - (bounds[2] - bounds[0]), box[1] + (box[3] - box[1] - (bounds[3] - bounds[1])) / 2 - bounds[1]), value, font=value_font, fill=WHITE)


def _draw_targets(
    draw: ImageDraw.ImageDraw,
    img: Image.Image,
    strip_box: tuple[int, int, int, int],
    target_start_y: int,
    targets: list[str],
    side: str,
) -> None:
    accent = GREEN if side == "BUY" else RED
    _rounded_card(draw, strip_box, fill=(24, 16, 52, 238), outline=PURPLE, radius=24)
    label = f"{len(targets)} TARGET{'S' if len(targets) != 1 else ''}"
    temp = Image.new("RGBA", (strip_box[3] - strip_box[1], strip_box[2] - strip_box[0]), (0, 0, 0, 0))
    td = ImageDraw.Draw(temp)
    _center_text(td, (0, 0, temp.width, temp.height), label, _fit_font(td, label, temp.width - 12, 28, 12), WHITE)
    rotated = temp.rotate(90, expand=True)
    img.alpha_composite(rotated, (strip_box[0] + (strip_box[2] - strip_box[0] - rotated.width) // 2, strip_box[1] + (strip_box[3] - strip_box[1] - rotated.height) // 2))

    current_y = target_start_y
    for idx, value in enumerate(targets, start=1):
        row = (516, current_y, 1018, current_y + 64)
        _rounded_card(draw, row, fill=(10, 20, 34, 232), outline=accent, radius=20)
        bubble = (row[0] + 16, row[1] + 11, row[0] + 58, row[1] + 53)
        draw.ellipse(bubble, fill=(8, 19, 38, 240), outline=accent + (255,), width=2)
        _center_text(draw, bubble, str(idx), _load_font(20, bold=True), WHITE)
        draw.text((row[0] + 74, row[1] + 13), f"TAKE PROFIT {idx}", font=_load_font(18, bold=True), fill=accent)
        value_font = _fit_font(draw, value, 190, 38, 14)
        bounds = draw.textbbox((0, 0), value, font=value_font)
        draw.text((row[2] - 22 - (bounds[2] - bounds[0]), row[1] + (row[3] - row[1] - (bounds[3] - bounds[1])) / 2 - bounds[1]), value, font=value_font, fill=WHITE)
        current_y += 74


def _draw_footer(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], handle: str) -> None:
    _rounded_card(draw, box, fill=(7, 13, 30, 236), outline=PURPLE, radius=30, glow=True)
    sections = [("DISCIPLINE", "OVER EMOTION"), ("STRATEGY", "OVER NOISE"), ("PRECISION", "OVER CHAOS")]
    x = box[0] + 24
    for idx, (title, subtitle) in enumerate(sections):
        draw.text((x, box[1] + 21), title, font=_load_font(17, bold=True), fill=WHITE)
        draw.text((x, box[1] + 48), subtitle, font=_load_font(12, bold=True), fill=MUTED)
        if idx < len(sections) - 1:
            draw.line((x + 126, box[1] + 20, x + 126, box[3] - 24), fill=(255, 255, 255, 52), width=1)
        x += 156
    slogan = "RIDE THE VORTEX. OWN THE TREND."
    draw.text((502, box[1] + 28), slogan, font=_fit_font(draw, slogan, 290, 24, 14), fill=WHITE)
    handle_box = (822, box[1] + 20, 986, box[1] + 92)
    _rounded_card(draw, handle_box, fill=(20, 16, 54, 238), outline=PURPLE, radius=20)
    handle_text, handle_font = _fit_text(draw, handle, 130, 22, 10)
    _center_text(draw, handle_box, handle_text, handle_font, WHITE)


def create_signal_image(
    symbol: str,
    entry: str,
    tp_values: Iterable[str],
    sl: str,
    signal_type: str = "BUY",
    risk: str = "1",
    channel_id: str = "@VordexFX",
    brand_name: str = "VORDEXFX",
) -> str:
    instrument = _instrument_visual(symbol)
    side = (signal_type or "").strip().upper()
    if side not in {"BUY", "SELL"}:
        raise ValueError("signal_type must be BUY or SELL")

    targets = [str(value).strip() for value in (tp_values or []) if str(value).strip()]
    if not targets:
        raise ValueError("at least one take-profit value is required")
    if len(targets) > 10:
        raise ValueError("at most ten take-profit values are supported")

    entry_text = str(entry).strip()
    stop_text = str(sl).strip()
    risk_text = str(risk).strip().rstrip("%") + "%"
    handle = (channel_id or "@VordexFX").strip()[:33]
    if handle and not handle.startswith("@") and " " not in handle:
        handle = "@" + handle
    brand = (brand_name or "VORDEXFX").strip()[:24]

    layout = _build_layout(len(targets))
    seed = _hex_seed(instrument.display, side, entry_text, stop_text, *targets, brand, handle)

    img = Image.new("RGBA", (WIDTH, layout.height), BACKGROUND_TOP + (255,))
    _draw_background_scene(img, seed)
    draw = ImageDraw.Draw(img, "RGBA")

    _draw_hero_scene(draw, layout.hero_box, side, seed, instrument)
    _draw_brand_panel(draw, layout.brand_box, brand, side)
    _draw_type_panel(draw, layout.type_box, side)
    _draw_symbol_panel(draw, layout.symbol_box, instrument)
    _draw_value_row(draw, layout.entry_box, "ENTRY", entry_text, CYAN, "EN", fill=CARD)
    _draw_value_row(draw, layout.stop_box, "STOP LOSS", stop_text, RED, "SL", fill=(32, 9, 19, 238))
    _draw_targets(draw, img, layout.target_strip_box, layout.target_start_y, targets, side)
    _draw_value_row(draw, layout.risk_box, "RISK", risk_text, PURPLE, "RK", fill=(26, 13, 44, 238))
    _draw_footer(draw, layout.footer_box, handle)

    fd, path = tempfile.mkstemp(prefix="vordex_signal_", suffix=".png")
    os.close(fd)
    img.convert("RGB").save(path, format="PNG", optimize=True)
    return path
