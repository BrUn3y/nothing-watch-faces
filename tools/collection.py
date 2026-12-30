#!/usr/bin/env python3
"""Render the four 466 px covers and artwork for Huawei Theme Studio."""

from pathlib import Path

from render import (
    Artwork, BATTERY_DOTS, BLACK, GLYPHS, NOTIFICATION_GLYPH, RED, SIZE,
    WEATHER_GLYPHS, WEATHER_TYPES, WHITE, draw_matrix, draw_solar_icon, save,
)

ROOT = Path(__file__).resolve().parents[1]
FACES = ROOT / "faces"

NAMES = {
    "paper-dot": ("PaperDotGT6Pro", "A light dial with a compact weather and activity overview."),
    "pulse-grid": ("PulseGridGT6Pro", "A high-contrast activity dial with stacked time."),
    "solar-arc": ("SolarArcGT6Pro", "An outdoor dial with sunrise, sunset, altitude and pressure."),
    "mono-stack": ("MonoStackGT6Pro", "Oversized stacked time with a compact date and weather strip."),
}
SAMPLES = {
    "steps": "6482", "distance": "4.82 km", "heart": "72", "calories": "426",
    "stress": "34", "altitude": "2240 m", "pressure": "782", "rise": "07:28", "set": "18:27",
}
LABELS = {
    "steps": "STEPS", "distance": "DISTANCE", "heart": "BPM", "calories": "KCAL",
    "stress": "STRESS", "altitude": "ALTITUDE", "pressure": "HPA", "rise": "SUNRISE",
    "set": "SUNSET",
}


class Face:
    def __init__(self, slug, *, light=False):
        self.slug = slug
        self.ink = "#191919" if light else WHITE
        self.header_ink = self.ink
        self.muted = "#494640" if light else "#A3A19C"
        self.accent = "#AF222F" if light else RED
        self.art = Artwork(SIZE, SIZE, BLACK)
        self.cover_layers = []
        self.fields = {}

    def add(self, image, xy):
        self.cover_layers.append((image, xy))

    def rim(self):
        for x, y, radius in BATTERY_DOTS:
            self.art.dot(x, y, radius, "#313033")
        self.art.box((410, 337, 424, 345), 2, outline="#A3A19C", width=1.3)
        self.art.line((426, 339, 426, 343), "#A3A19C", 1.3)
        battery = Artwork(SIZE, SIZE)
        for index, (x, y, radius) in enumerate(BATTERY_DOTS):
            battery.dot(x, y, radius, RED if index % 5 == 0 else "#A3A19C")
        self.battery = battery.image().crop((12, 12, 454, 346))
        sample = Artwork(SIZE, SIZE)
        for index, (x, y, radius) in enumerate(BATTERY_DOTS[:31]):
            sample.dot(x, y, radius, RED if index % 5 == 0 else "#A3A19C")
        self.add(sample.image(), (0, 0))

    def clock(self, positions, pitch, *, colored_minutes=False):
        self.clock_positions = positions
        self.clock_sprites = []
        for group, color in enumerate((self.ink, self.accent if colored_minutes else self.ink)):
            radius = pitch * 0.31
            pad = round(radius + 1)
            sprites = [
                matrix_sprite(glyph, pitch, radius, pad, color)
                for glyph in GLYPHS
            ]
            self.clock_sprites.append(sprites)
            for index in range(group * 2, group * 2 + 2):
                self.add(sprites[int("1008"[index])], positions[index])

    def colon(self, x, y):
        self.art.dot(x, y - 11, 3, self.accent)
        self.art.dot(x, y + 11, 3, self.accent)

    def notification(self, x, y):
        self.notification_xy = (x, y)
        self.bell = matrix_sprite(NOTIFICATION_GLYPH, 2.4, 0.95, 1.5, RED)
        self.add(self.bell, (x, y))

    def date(self, x, y):
        self.art.box((x, y + 6, x + 16, y + 19), 2, outline=self.muted, width=1.25)
        self.art.line((x, y + 10, x + 16, y + 10), self.muted, 1.25)
        for offset in (4, 12):
            self.art.line((x + offset, y + 4, x + offset, y + 7), self.muted, 1.25)
        self.date_positions = ((x + 23, y), (x + 36, y), (x + 57, y))
        self.art.text("/", x + 51, y + 12, 17, self.muted, anchor="mm")
        for (value, width), xy in zip((("3", 13), ("0", 13), ("12", 28)), self.date_positions):
            self.add(text_sprite(value, width, 24, 19, self.ink), xy)

    def weather(self, x, y):
        self.weather_xy = (x, y)
        self.weather_sprites = [
            matrix_sprite(WEATHER_GLYPHS[kind], 3.4, 1.15, 1.8, self.accent)
            for _, kind in WEATHER_TYPES
        ]
        self.add(self.weather_sprites[3], (x, y))
        self.add(text_sprite("22", 35, 26, 20, self.ink, "rm"), (x + 26, y - 1))
        self.add(text_sprite("°C", 30, 24, 18, self.ink, "lm"), (x + 63, y))

    def field(self, name, x, y, width, size, *, caption=True, color=None):
        color = color or self.ink
        height = size + 6
        self.fields[name] = (x - width // 2, y - height // 2, width, height, size, color)
        if caption:
            self.art.text(LABELS[name], x, y + (height // 2) + 10, 11, self.muted, anchor="mm")
        self.add(text_sprite(SAMPLES[name], width, height, size, color), (x - width // 2, y - height // 2))

    def solar(self, name, x, y, width, size):
        draw_solar_icon(self.art, x - 8, y - 26, name)
        self.field(name, x, y, width, size)

    def write(self):
        target = FACES / self.slug
        background = self.art.image()
        save(background.convert("RGB"), target, "background.png")
        for image, xy in self.cover_layers:
            background.alpha_composite(image, xy)
        save(background.convert("RGB"), target, "cover.png")


def matrix_sprite(glyph, pitch, radius, pad, color):
    width = round((len(glyph[0]) - 1) * pitch + pad * 2)
    height = round((len(glyph) - 1) * pitch + pad * 2)
    art = Artwork(width, height)
    draw_matrix(art, glyph, pitch, (pad, pad), radius, color)
    return art.image()


def text_sprite(text, width, height, size, color, anchor="mm"):
    art = Artwork(width, height)
    x = {"lm": 0, "mm": width / 2, "rm": width - 1}[anchor]
    art.text(text, x, height / 2, size, color, anchor=anchor)
    return art.image()


def paper_dot():
    face = Face("paper-dot", light=True)
    face.rim()
    face.notification(222, 40)
    face.art.box((108, 83, 358, 127), 22, fill="#E9E4DA")
    face.date(124, 93)
    face.weather(247, 93)
    face.art.box((30, 141, 436, 342), 76, fill="#F2EFE7")
    face.clock(((49, 151), (128, 151), (255, 151), (334, 151)), 16)
    face.colon(233, 204)
    face.art.box((89, 276, 377, 333), 24, fill="#E5DFD4")
    face.field("steps", 153, 302, 112, 30)
    face.field("distance", 306, 302, 129, 26)
    face.ink, face.muted = WHITE, "#A3A19C"
    face.field("heart", 149, 364, 58, 21, color=RED)
    face.field("calories", 233, 364, 63, 21)
    face.field("stress", 317, 364, 63, 21)
    return face


def pulse_grid():
    face = Face("pulse-grid")
    face.rim()
    face.notification(222, 36)
    face.clock(((73, 105), (150, 105), (73, 224), (150, 224)), 15, colored_minutes=True)
    face.art.dot(79, 211, 2, face.muted)
    face.art.dot(89, 211, 2, face.accent)
    face.art.box((249, 96, 368, 150), 24, fill="#171719")
    face.weather(259, 111)
    face.art.box((249, 162, 398, 244), 25, fill="#171719")
    face.field("steps", 324, 191, 129, 32)
    face.art.box((249, 256, 382, 318), 23, fill="#211418")
    face.field("heart", 316, 278, 80, 28, color=face.accent)
    face.field("distance", 155, 363, 125, 24)
    face.field("calories", 304, 363, 78, 24)
    face.date(188, 407)
    return face


def solar_arc():
    face = Face("solar-arc")
    face.rim()
    face.notification(222, 39)
    face.date(184, 71)
    face.art.arc(111, 204, 336, "#42272A", 2)
    face.art.dot(157, 153, 2.6, face.accent)
    face.art.dot(309, 153, 2.6, face.accent)
    face.weather(188, 132)
    face.clock(((49, 186), (128, 186), (255, 186), (334, 186)), 16)
    face.colon(233, 240)
    face.solar("rise", 153, 330, 110, 27)
    face.solar("set", 313, 330, 110, 27)
    face.art.dot(233, 327, 2, face.accent)
    face.field("altitude", 154, 392, 111, 19)
    face.field("pressure", 233, 392, 68, 19)
    face.field("distance", 312, 392, 95, 19)
    return face


def mono_stack():
    face = Face("mono-stack")
    face.rim()
    face.notification(222, 36)
    face.clock(((132, 77), (235, 77), (132, 225), (235, 225)), 21)
    face.art.dot(113, 199, 3, face.accent)
    face.art.dot(113, 221, 3, face.accent)
    face.art.box((99, 378, 367, 421), 21, fill="#141416")
    face.date(123, 387)
    face.weather(246, 387)
    return face


def build_collection():
    return [paper_dot(), pulse_grid(), solar_arc(), mono_stack()]


if __name__ == "__main__":
    for face in build_collection():
        face.write()
