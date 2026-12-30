#!/usr/bin/env python3
"""Generate the original artwork and reference renders for Dot Dial."""

from datetime import date
from json import dumps
from math import cos, radians, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SIZE = 466
CENTER = SIZE / 2
SCALE = 4
BLACK = "#000000"
WHITE = "#F3F0EA"
GRAY = "#A8A5A1"
RED = "#FF494F"
FONT = Path("/System/Library/Fonts/Menlo.ttc")

GLYPHS = (
    ("01110", "11011", "10001", "10001", "10001", "11011", "01110"),
    ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    ("11111", "10000", "10000", "11110", "00001", "10001", "01110"),
    ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
)
WEEKDAYS = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")
MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
CLOCK = {
    "normal": {"x": (48, 136, 256, 344), "y": 153, "pitch": 16, "dot": 4.7, "color": WHITE},
    "overview": {"x": (59, 129, 218, 288), "y": 166, "pitch": 13, "dot": 4, "color": WHITE},
    "aod": {"x": (102, 164, 248, 310), "y": 195, "pitch": 12, "dot": 3, "color": "#97948E"},
}
DATE_Y = 98
DATE_X = (102, 155, 205, 219)
WEATHER_XY = (273, 98)
PANEL_XY = (93, 281)
PANEL_SIZE = (280, 104)
GOAL_RADIUS = 218
GOAL_WIDTH = 3
GOAL_BAR = (154, 82, 102, 4)
SAMPLE_STEPS = 6482
SAMPLE_GOAL = 10000
SAMPLE_BATTERY = 78

PANELS = {
    "activity": (
        {"label": "Heart rate", "value": "72 bpm", "x": 16, "y": 33},
        {"label": "Distance", "value": "4.82 km", "x": 154, "y": 33},
        {"label": "Calories", "value": "426 kcal", "x": 16, "y": 84},
    ),
    "outdoors": (
        {"label": "Altitude", "value": "2240 m", "x": 16, "y": 33},
        {"label": "Pressure", "value": "782 hPa", "x": 154, "y": 33},
        {"label": "Sunrise", "value": "07:28", "x": 16, "y": 84, "sun": "rise"},
        {"label": "Sunset", "value": "18:27", "x": 154, "y": 84, "sun": "set"},
    ),
    "recovery": (
        {"label": "Sleep", "value": "7h 32m", "x": 16, "y": 64},
        {"label": "Stress", "value": "34", "x": 154, "y": 64},
    ),
}

OVERVIEW_DATE_X = (147, 161, 190)
OVERVIEW_DATE_Y = 68
OVERVIEW_WEATHER_XY = (266, 68)
OVERVIEW_TEMPERATURE_XY = (297, 80)
OVERVIEW_DATE_WEATHER_SIZE = 20
OVERVIEW_NOTIFICATION_XY = (222, 26)
NOTIFICATION_GLYPH = (
    "000010000", "000111000", "001000100", "001000100", "001000100",
    "010000010", "011111110", "000000000", "000111000",
)
SECONDS_X = (366, 391)
SECONDS_Y = 208
SOLAR_TIMES = (("Sunrise", 139, 162), ("Sunset", 255, 278))
SOLAR_Y = 125
OVERVIEW_GOAL = {"start": 135, "sweep": -90, "radius": 218, "width": 2}
BATTERY_RIM_RADIUS = 216
BATTERY_RIM_COLOR = "#A9A7A3"
BATTERY_DOTS = [
    (round(CENTER + BATTERY_RIM_RADIUS * cos(radians(angle)), 2),
     round(CENTER + BATTERY_RIM_RADIUS * sin(radians(angle)), 2),
     2.15 if index % 5 == 0 else 1.55)
    for index, angle in enumerate(range(150, 390, 6))
]
METRIC_SAMPLES = {field["label"]: field["value"] for fields in PANELS.values() for field in fields}
OVERVIEW_ROWS = (
    ((156, 309), 301, 25, ("Steps", "Distance")),
    ((123, 233, 343), 344, 18, ("Heart rate", "Calories", "Sleep")),
    ((146, 233, 320), 387, 16, ("Altitude", "Pressure", "Stress")),
)
OVERVIEW_FIELDS = [
    {"label": label, "x": x, "y": y, "size": size,
     "value": METRIC_SAMPLES.get(label, str(SAMPLE_STEPS))}
    for centers, y, size, labels in OVERVIEW_ROWS for x, label in zip(centers, labels)
]
OVERVIEW_METRIC_ICONS = {
    "Heart rate": ("0110110", "1111111", "1111111", "1111111", "0111110", "0011100", "0001000"),
    "Calories": ("0001000", "0001100", "0011100", "0111100", "1110110", "1101011", "0111110"),
    "Sleep": ("0011000", "0110000", "1110000", "1110000", "1111001", "0111110", "0011100"),
}

WEATHER_GLYPHS = {
    "unknown": ("0000000", "0000000", "0000000", "0011100", "0000000", "0000000", "0000000"),
    "sun": ("0001000", "0100010", "0011100", "1011101", "0011100", "0100010", "0001000"),
    "moon": ("0011000", "0100000", "1000000", "1000001", "1000011", "0100110", "0011100"),
    "partly": ("0010100", "0101000", "0110110", "1001001", "1100001", "0111110", "0000000"),
    "partly-night": ("0110000", "1100000", "1000110", "0101001", "1100001", "0111110", "0000000"),
    "cloud": ("0000000", "0001100", "0010010", "1100001", "1000001", "0111110", "0000000"),
    "cold": ("0011100", "0001000", "0001000", "0101010", "0011100", "0011100", "0001000"),
    "hot": ("0000000", "0010100", "0101000", "0010100", "0101000", "0010100", "0000000"),
    "rain": ("0001100", "0010010", "1100001", "0111110", "0000000", "0010100", "0101000"),
    "heavy-rain": ("0001100", "0010010", "1100001", "0111110", "1010100", "0101010", "1010100"),
    "thunder": ("0001100", "0010010", "1100001", "0111110", "0001000", "0011000", "0010000"),
    "sleet": ("0001100", "0010010", "1100001", "0111110", "0010100", "0000000", "0100010"),
    "snow": ("0001000", "0101010", "0011100", "1111111", "0011100", "0101010", "0001000"),
    "wind": ("0000010", "0000001", "1111110", "0000000", "0111100", "0000010", "0000100"),
    "fog": ("0000000", "0011110", "0000000", "1111111", "0000000", "0111100", "0000000"),
}

WEATHER_TYPES = (
    ("unknown", "unknown"), ("sunny", "sun"), ("clear-night", "moon"),
    ("mostly-sunny", "partly"), ("mostly-clear-night", "partly-night"), ("overcast", "cloud"),
    ("cold", "cold"), ("hot", "hot"), ("rain", "rain"), ("light-rain", "rain"),
    ("moderate-rain", "rain"), ("moderate-to-heavy-rain", "heavy-rain"),
    ("heavy-rain", "heavy-rain"), ("severe-storm", "thunder"), ("shower", "rain"),
    ("thundershower", "thunder"), ("thundershower-with-hail", "thunder"), ("sleet", "sleet"),
    ("snow", "snow"), ("light-snow", "snow"), ("moderate-snow", "snow"), ("heavy-snow", "snow"),
    ("snowstorm", "snow"), ("dust-storm", "wind"), ("dust", "fog"), ("wind", "wind"),
    ("fog", "fog"), ("haze", "fog"),
)


class Artwork:
    def __init__(self, width, height, fill=(0, 0, 0, 0)):
        self.size = (width, height)
        self.canvas = Image.new("RGBA", (width * SCALE, height * SCALE), fill)
        self.draw = ImageDraw.Draw(self.canvas)

    def dot(self, x, y, radius, color):
        self.draw.ellipse(self._scale((x - radius, y - radius, x + radius, y + radius)), fill=color)

    def line(self, points, color, width=1):
        self.draw.line(self._scale(points), fill=color, width=round(width * SCALE))

    def box(self, bounds, radius, fill=None, outline=None, width=1):
        self.draw.rounded_rectangle(self._scale(bounds), radius=radius * SCALE, fill=fill,
                                    outline=outline, width=round(width * SCALE))

    def text(self, text, x, y, size, color, anchor="lm"):
        font = ImageFont.truetype(str(FONT), size * SCALE)
        self.draw.text(self._scale((x, y)), text, font=font, fill=color, anchor=anchor)

    def arc(self, radius, start, end, color, width=1):
        bounds = (CENTER - radius, CENTER - radius, CENTER + radius, CENTER + radius)
        self.draw.arc(self._scale(bounds), start, end, fill=color, width=round(width * SCALE))

    def image(self):
        return self.canvas.resize(self.size, Image.Resampling.LANCZOS)

    @staticmethod
    def _scale(points):
        return tuple(round(point * SCALE) for point in points)


def draw_background(mode):
    art = Artwork(SIZE, SIZE, BLACK)
    clock = CLOCK[mode]
    mid_y = clock["y"] + 4 + 3 * clock["pitch"]
    for dy in (-12, 12):
        art.dot(204 if mode == "overview" else CENTER, mid_y + dy, 3 if mode == "aod" else 4.5,
                clock["color"] if mode == "aod" else RED)
    if mode == "aod":
        return art.image()

    if mode == "overview":
        draw_overview_layout(art)
        return art.image()

    art.arc(GOAL_RADIUS, -90, 270, "#27282B", GOAL_WIDTH)

    for index in range(60):
        angle = radians(index * 6 - 90)
        x = CENTER + 207 * cos(angle)
        y = CENTER + 207 * sin(angle)
        if index == 0:
            art.box((x - 2, y - 5, x + 2, y + 5), 2, fill=RED)
        else:
            art.dot(x, y, 2.2 if index % 5 == 0 else 1.05,
                    "#666668" if index % 5 == 0 else "#343438")

    art.box((90, 87, 250, 133), 23, fill="#111113", outline="#303033")
    art.box((260, 87, 376, 133), 23, fill="#111113", outline="#303033")
    art.dot(148, 110, 2, RED)

    art.box((137, 50, 154, 59), 2, outline=RED, width=1.3)
    art.line((156, 52, 156, 57), RED, 1.4)
    art.line((141, 54.5, 148, 54.5), RED, 1.6)
    art.dot(224, 55, 1.4, "#666668")
    art.text("STEPS", 244, 55, 12, GRAY)
    return art.image()


def draw_solar_icon(art, x, y, event):
    art.line((x, y + 5, x + 16, y + 5), RED, 1.25)
    art.line((x + 4, y + 4, x + 4, y + 2, x + 6, y,
              x + 10, y, x + 12, y + 2, x + 12, y + 4), RED, 1.25)
    tip, tail = (y - 9, y - 4) if event == "rise" else (y - 4, y - 9)
    wing_y = (tip + tail) / 2
    art.line((x + 8, tail, x + 8, tip), RED, 1.25)
    art.line((x + 5, wing_y, x + 8, tip, x + 11, wing_y), RED, 1.25)


def draw_overview_layout(art):
    for x, y, radius in BATTERY_DOTS:
        art.dot(x, y, radius, "#303033")
    art.box((410, 337, 424, 345), 2, outline=GRAY, width=1.2)
    art.line((426, 339, 426, 343), GRAY, 1.2)

    art.box((119, 74, 135, 87), 2, outline=GRAY, width=1.2)
    art.line((119, 78, 135, 78), GRAY, 1.2)
    for x in (123, 131):
        art.line((x, 72, x, 76), GRAY, 1.2)
        art.dot(x, 82, 0.9, GRAY)
    art.text("/", 182, 80, OVERVIEW_DATE_WEATHER_SIZE, GRAY, anchor="mm")

    for label, icon_x, _ in SOLAR_TIMES:
        draw_solar_icon(art, icon_x, SOLAR_Y, "rise" if label == "Sunrise" else "set")

    for field in OVERVIEW_FIELDS:
        label = field["label"]
        if glyph := OVERVIEW_METRIC_ICONS.get(label):
            pitch = 2.25
            origin = (field["x"] - 3 * pitch, field["y"] - 19 - 3 * pitch)
            draw_matrix(art, glyph, pitch, origin, 0.85, GRAY)
        else:
            offset = max(16, field["size"] - 2)
            art.text(label.upper(), field["x"], field["y"] - offset, 11, GRAY, anchor="mm")

    arc = OVERVIEW_GOAL
    art.arc(arc["radius"], arc["start"] + arc["sweep"], arc["start"], "#29292B", arc["width"])


def draw_panel(name, *, preview=False):
    art = Artwork(*PANEL_SIZE)
    art.box((0, 0, PANEL_SIZE[0] - 1, PANEL_SIZE[1] - 1), 20, fill="#101012", outline="#333337")
    art.line((140, 12, 140, 91), "#2C2C30")
    if name != "recovery":
        art.line((12, 52, 268, 52), "#2C2C30")

    for field in PANELS[name]:
        label_x = field["x"]
        label_y = field["y"] - 19
        if event := field.get("sun"):
            draw_solar_icon(art, label_x, label_y, event)
            label_x += 22
        art.text(field["label"].upper(), label_x, label_y, 12, GRAY)
        if preview:
            art.text(field["value"], field["x"], field["y"], 20, WHITE)
    if name == "activity":
        x, y, width, height = GOAL_BAR
        art.text("STEP GOAL", x, 65, 12, GRAY)
        art.box((x, y, x + width, y + height), 2, fill="#333337")
        if preview:
            art.box((x, y, x + width * SAMPLE_STEPS / SAMPLE_GOAL, y + height), 2, fill=RED)
    return art


def draw_progress(fraction, arc=None):
    art = Artwork(SIZE, SIZE)
    if arc is None:
        art.arc(GOAL_RADIUS, -90, -90 + fraction * 360, RED, GOAL_WIDTH)
    else:
        art.arc(arc["radius"], arc["start"] + fraction * arc["sweep"], arc["start"], RED, arc["width"])
    return art.image()


def draw_battery_rim(charge):
    art = Artwork(SIZE, SIZE)
    lit_dots = round(len(BATTERY_DOTS) * charge / 100)
    for x, y, radius in BATTERY_DOTS[:lit_dots]:
        art.dot(x, y, radius, BATTERY_RIM_COLOR)
    return art.image()


def save_panels(directory):
    panels = directory / "panels"
    border = Artwork(*PANEL_SIZE)
    border.box((0, 0, PANEL_SIZE[0] - 1, PANEL_SIZE[1] - 1), 20, outline=RED, width=2)
    save(border.image(), panels, "border.png")

    mask = Artwork(SIZE, SIZE, (0, 0, 0, 153))
    x, y = PANEL_XY
    width, height = PANEL_SIZE
    mask.box((x, y, x + width - 1, y + height - 1), 20, fill=(0, 0, 0, 0))
    save(mask.image(), panels, "mask.png")

    for name in PANELS:
        save(draw_panel(name).image(), panels / name, "labels.png")
        save(draw_panel(name, preview=True).image(), panels / name, "option.png")

    _, _, width, height = GOAL_BAR
    bar = Artwork(width, height)
    bar.box((0, 0, width, height), 2, fill=RED)
    save(bar.image(), panels / "activity", "step-goal-bar.png")

    data = {"position": PANEL_XY, "panels": PANELS, "goal": SAMPLE_GOAL,
            "goalRadius": GOAL_RADIUS, "goalWidth": GOAL_WIDTH, "goalBar": GOAL_BAR,
            "overview": {"clock": {"x": CLOCK["overview"]["x"], "y": CLOCK["overview"]["y"]},
                         "dateX": OVERVIEW_DATE_X, "dateY": OVERVIEW_DATE_Y,
                         "weather": OVERVIEW_WEATHER_XY, "temperature": OVERVIEW_TEMPERATURE_XY,
                         "dateWeatherSize": OVERVIEW_DATE_WEATHER_SIZE, "notification": OVERVIEW_NOTIFICATION_XY,
                         "secondsX": SECONDS_X, "secondsY": SECONDS_Y,
                         "solar": [{"label": label, "x": x, "y": SOLAR_Y,
                                    "value": METRIC_SAMPLES[label]} for label, _, x in SOLAR_TIMES],
                         "goalArc": OVERVIEW_GOAL,
                         "battery": {"dots": BATTERY_DOTS, "color": BATTERY_RIM_COLOR},
                         "fields": OVERVIEW_FIELDS}}
    (ROOT / "preview" / "metrics.js").write_text(
        f"// Generated by tools/render.py.\nconst metrics = {dumps(data, indent=2)};\n", encoding="utf-8"
    )


def draw_matrix(art, glyph, pitch, origin, dot_radius, color):
    x, y = origin
    for row, line in enumerate(glyph):
        for col, dot in enumerate(line):
            if dot == "1":
                art.dot(x + col * pitch, y + row * pitch, dot_radius, color)


def draw_digit(number, clock):
    pitch = clock["pitch"]
    art = Artwork(pitch * 4 + 10, pitch * 6 + 10)
    draw_matrix(art, GLYPHS[number], pitch, (5, 5), clock["dot"], clock["color"])
    return art.image()


def draw_second(number):
    art = Artwork(23, 34)
    draw_matrix(art, GLYPHS[number], 4.5, (2.5, 2.5), 1.35, RED)
    return art.image()


def draw_weather(kind):
    art = Artwork(24, 24)
    draw_matrix(art, WEATHER_GLYPHS[kind], 3.4, (1.8, 1.8), 1.15, RED)
    return art.image()


def draw_notification():
    art = Artwork(22, 22)
    draw_matrix(art, NOTIFICATION_GLYPH, 2.4, (1.4, 1.4), 0.95, RED)
    return art.image()


def date_sprite(value, width, size=19):
    art = Artwork(width, 24)
    art.text(value, width / 2, 12, size, WHITE, anchor="mm")
    return art.image()


def save(image, directory, filename):
    directory.mkdir(parents=True, exist_ok=True)
    image.save(directory / filename, optimize=True)


def render_overview(reference, sample_date):
    directory = ASSETS / "overview"
    for number in range(10):
        save(draw_second(number), directory / "seconds", f"{number}.png")
        save(date_sprite(str(number), 14, OVERVIEW_DATE_WEATHER_SIZE), directory / "day", f"{number:02d}.png")
    for x, number in zip(SECONDS_X, (1, 2)):
        reference.alpha_composite(draw_second(number), (x, SECONDS_Y))

    for month in range(1, 13):
        save(date_sprite(f"{month:02d}", 28, OVERVIEW_DATE_WEATHER_SIZE), directory / "month", f"{month:02d}.png")
    day_values = (*f"{sample_date.day:02d}", f"{sample_date.month:02d}")
    for value, width, x in zip(day_values, (14, 14, 28), OVERVIEW_DATE_X):
        reference.alpha_composite(date_sprite(value, width, OVERVIEW_DATE_WEATHER_SIZE), (x, OVERVIEW_DATE_Y))
    reference.alpha_composite(draw_weather("partly"), OVERVIEW_WEATHER_XY)
    reference.alpha_composite(draw_progress(SAMPLE_STEPS / SAMPLE_GOAL, OVERVIEW_GOAL))
    reference.alpha_composite(draw_battery_rim(SAMPLE_BATTERY))
    save(draw_progress(1, OVERVIEW_GOAL), directory, "step-goal.png")
    save(draw_battery_rim(100), directory, "battery-rim.png")

    values = Artwork(SIZE, SIZE)
    values.text("22°C", *OVERVIEW_TEMPERATURE_XY, OVERVIEW_DATE_WEATHER_SIZE, WHITE)
    for label, _, x in SOLAR_TIMES:
        values.text(METRIC_SAMPLES[label], x, SOLAR_Y, 17, WHITE)
    for field in OVERVIEW_FIELDS:
        values.text(field["value"], field["x"], field["y"], field["size"], WHITE, anchor="mm")
    reference.alpha_composite(values.image())
    save(reference.convert("RGB"), ROOT / "preview", "overview.png")
    notification = draw_notification()
    save(notification, ROOT / "preview", "notification.png")
    reference.alpha_composite(notification, OVERVIEW_NOTIFICATION_XY)
    save(reference.convert("RGB"), ROOT / "preview", "overview-notification.png")


def render():
    sample_date = date(2026, 12, 30)
    labels = Artwork(SIZE, SIZE)
    labels.text(f"{SAMPLE_BATTERY}%", 165, 55, 16, WHITE)
    labels.text(str(SAMPLE_STEPS), 287, 55, 16, WHITE)
    labels.text("22°C", 364, 110, 18, WHITE, anchor="rm")

    for mode, clock in CLOCK.items():
        directory = ASSETS / mode
        background = draw_background(mode)
        save(background.convert("RGB"), directory, "background.png")
        digits = [draw_digit(number, clock) for number in range(10)]
        reference = background.copy()
        for number, digit in enumerate(digits):
            save(digit, directory / "time", f"{number}.png")
        for x, number in zip(clock["x"], (1, 0, 0, 8)):
            reference.alpha_composite(digits[number], (x, clock["y"]))

        if mode == "normal":
            for group, values, width in (
                ("weekday", WEEKDAYS, 39), ("month", MONTHS, 45), ("day", "0123456789", 14)
            ):
                for index, value in enumerate(values):
                    save(date_sprite(value, width), directory / group, f"{index:02d}.png")

            day_high, day_low = f"{sample_date.day:02d}"
            date_values = (WEEKDAYS[sample_date.weekday()], MONTHS[sample_date.month - 1], day_high, day_low)
            for value, width, x in zip(date_values, (39, 45, 14, 14), DATE_X):
                reference.alpha_composite(date_sprite(value, width), (x, DATE_Y))
            for index, (weather_type, glyph) in enumerate(WEATHER_TYPES):
                save(draw_weather(glyph), directory / "weather", f"{index:02d}-{weather_type}.png")
            reference.alpha_composite(draw_weather("partly"), WEATHER_XY)
            reference.alpha_composite(labels.image())
            reference.alpha_composite(draw_progress(SAMPLE_STEPS / SAMPLE_GOAL))
            save(draw_progress(1), directory, "step-goal.png")
            save_panels(directory)

            for name in PANELS:
                panel_reference = reference.copy()
                panel_reference.alpha_composite(draw_panel(name, preview=True).image(), PANEL_XY)
                filename = "normal.png" if name == "activity" else f"{name}.png"
                save(panel_reference.convert("RGB"), ROOT / "preview", filename)
        elif mode == "overview":
            render_overview(reference, sample_date)
        else:
            save(reference.convert("RGB"), ROOT / "preview", "aod.png")


if __name__ == "__main__":
    render()
