"""Original instrument faces and panel finishes for LnxDiskInfo."""
from functools import lru_cache
import math
import random

import cairo
from gi.repository import Gtk, GLib

from telemetry import SystemMonitor

# panel, bezel, bezel shadow, dial, markings, needle, shell, surface, ink, accent
SKINS = {
    "Noce": ("713b23", "ffdfa0", "74411d", "f9e9bd", "382a22", "c2331b",
             "211c19", "302924", "f5ebd7", "f1bc72"),
    "Avio": ("263e48", "e4edef", "52636b", "10252b", "c0f5da", "ff8052",
             "101e25", "1a3039", "e2f2f3", "7ee4ce"),
    "Hi-Fi": ("b8b2a4", "ffffff", "67655e", "282724", "fff0cd", "ff6747",
              "eeeae0", "faf8f1", "282926", "9d3e1a"),
}


@lru_cache(maxsize=64)
def rgb(code):
    return tuple(value / 255 for value in bytes.fromhex(code))


def circle(c, x, y, radius):
    c.arc(x, y, radius, 0, math.tau)
    c.fill()


def metal(c, radius, light, dark):
    gradient = cairo.LinearGradient(-radius / 3, -radius, radius / 3, radius)
    for pos, color in ((0, light), (.36, dark), (.58, light), (.93, dark), (1, light)):
        gradient.add_color_stop_rgb(pos, *rgb(color))
    c.set_source(gradient)
    circle(c, 0, 0, radius)


def panel(c, width, height, skin):
    base, light, dark = SKINS[skin][:3]
    c.set_source_rgb(*rgb(base))
    c.paint()
    rng = random.Random(37)
    for y in range(height * 2):
        tone = rng.choice((0, 1))
        c.set_source_rgba(tone, tone, tone, rng.random() * (.18 if skin == "Noce" else .09))
        c.set_line_width(rng.uniform(.25, 1.5))
        c.move_to(0, y / 2)
        if skin == "Noce":
            wave = rng.uniform(-18, 18)
            c.curve_to(width * .36, y / 2 + wave, width * .65, y / 2 - wave, width, y / 2)
        else:
            c.line_to(width, y / 2)
        c.stroke()
    shade = cairo.LinearGradient(0, 0, 0, height)
    for pos, alpha in ((0, .48), (.08, .04), (.65, 0), (1, .40)):
        shade.add_color_stop_rgba(pos, 0, 0, 0, alpha)
    c.set_source(shade)
    c.paint()
    for x in (11, width - 11):
        for y in (11, height - 11):
            c.save()
            c.translate(x, y)
            c.set_source_rgba(0, 0, 0, .72)
            circle(c, 0, .5, 5)
            metal(c, 4, light, dark)
            c.rotate(rng.random() * math.pi)
            c.set_source_rgba(0, 0, 0, .8)
            c.rectangle(-3, -.65, 6, 1.3)
            c.fill()
            c.restore()


def caption(c, text, x, y, size, color, family="Sans"):
    c.select_font_face(family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    left, top, width, height = c.text_extents(text)[:4]
    c.move_to(x - left - width / 2, y - top - height / 2)
    c.set_source_rgb(*rgb(color))
    c.show_text(text)


def dial(c, skin, name, value, unit, maximum):
    _, light, dark, face, ink, needle = SKINS[skin][:6]
    c.set_source_rgba(0, 0, 0, .5)
    circle(c, 0, 3, 92)
    c.set_source_rgb(.06, .05, .04)
    circle(c, 0, 0, 91)
    metal(c, 89, light, dark)
    metal(c, 84, dark, light)
    c.set_source_rgb(.06, .05, .04)
    circle(c, 0, 0, 81)
    c.set_source_rgb(*rgb(face))
    circle(c, 0, 0, 78)
    rim = cairo.RadialGradient(0, 3, 57, 0, 0, 79)
    rim.add_color_stop_rgba(0, 0, 0, 0, 0)
    rim.add_color_stop_rgba(1, 0, 0, 0, .52)
    c.set_source(rim)
    circle(c, 0, 0, 78)
    if name == "RAM":
        # Place the bands outside the graduations to keep the scale legible.
        c.set_line_width(5)
        for start, end, color in ((60, 80, "ffd236"), (80, 100, "ff3528")):
            c.set_source_rgb(*rgb(color))
            c.arc(0, 0, 74.5, math.radians(150 + 2.4 * start), math.radians(150 + 2.4 * end))
            c.stroke()
    for i in range(51):
        angle = math.radians(150 + 4.8 * i)
        x, y = math.cos(angle), math.sin(angle)
        major = i % 10 == 0
        radius = 59 if major else 63 if i % 5 == 0 else 67
        c.set_source_rgb(*rgb(ink))
        c.set_line_width(2.4 if major else 1)
        c.move_to(72 * x, 72 * y)
        c.line_to(radius * x, radius * y)
        c.stroke()
        if major:
            caption(c, str(maximum * i // 50), 49*x, 49*y, 9 if maximum > 100 else 12, ink)
    caption(c, name, 0, 20, 10, ink)
    c.set_source_rgb(.065, .075, .068)
    c.rectangle(-42, 33, 84, 23)
    c.fill()
    caption(c, f"{value} {unit}" if value is not None else "—", 0, 44, 14,
            "acffcd" if skin == "Avio" else "ffda91", "Monospace")
    if value is not None:
        c.save()
        c.rotate(math.radians(150 + 240 * max(0, min(1, value / maximum))))
        c.move_to(-12, -2.7)
        c.line_to(69, 0)
        c.line_to(-12, 2.7)
        c.close_path()
        c.set_source_rgb(*rgb(needle))
        c.fill()
        c.restore()
    metal(c, 8, light, dark)
    c.set_source_rgb(.13, .12, .10)
    circle(c, 0, 0, 4)
    c.set_source_rgba(1, 1, 1, .075)
    c.arc(0, 0, 77, math.radians(191), math.radians(342))
    c.fill()


class Instruments(Gtk.DrawingArea):
    def __init__(self, demo):
        super().__init__(height_request=196, hexpand=True)
        self.skin = "Noce"
        self.temp = None
        self.set_draw_func(self.draw_panel)
        self.monitor = SystemMonitor()
        self.timer = None
        self.busy = False
        if demo:
            self.update_values(24, 58, [("CPU", 1470), ("SYS", 820)])
        else:
            self.update_values(None, None, [])
            self.poll()
            self.timer = GLib.timeout_add_seconds(1, self.poll)

    def poll(self):
        from threading import Thread
        if not self.busy:
            self.busy = True
            Thread(target=self.collect, daemon=True).start()
        return GLib.SOURCE_CONTINUE

    def collect(self):
        try:
            values = self.monitor.sample()
        except OSError:
            values = None, None, []
        GLib.idle_add(self.update_values, *values)

    def stop(self):
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = None

    def update_values(self, cpu, ram, fans):
        self.busy = False
        self.cpu, self.ram, self.fans = cpu, ram, fans
        self.update_display()

    def update_display(self):
        fastest = max((rpm for _, rpm in self.fans), default=None)
        scale = max(5000, math.ceil((fastest or 0) / 5000) * 5000)
        self.dials = [("DISCO", self.temp, "°C", 100), ("CPU", self.cpu, "%", 100),
                      ("RAM", self.ram, "%", 100), ("VENTOLE", fastest, "rpm", scale)]
        tips = [f"{name}   {value} {unit}" if value is not None else f"{name}   —"
                for name, value, unit, _ in self.dials[:3]]
        tips.extend([f"{name}   {rpm} rpm" for name, rpm in self.fans] or
                    ["Ventole · nessun sensore RPM disponibile"])
        self.set_tooltip_text("\n".join(tips))
        self.update_property([Gtk.AccessibleProperty.LABEL], [", ".join(tips)])
        self.queue_draw()

    def draw_panel(self, _area, c, width, height):
        panel(c, width, height, self.skin)
        pitch = min(width / 4, height * 1.35)
        scale = min((pitch - 8) / 190, height / 200)
        for i, args in enumerate(self.dials):
            c.save()
            c.translate(width / 2 + (i - 1.5) * pitch, height / 2)
            c.scale(scale, scale)
            dial(c, self.skin, *args)
            c.restore()


def skin_css(name):
    bg, surface, ink, accent = ("#" + color for color in SKINS[name][6:])
    ok, warn = ("#196248", "#a53715") if name == "Hi-Fi" else ("#92e2b4", "#ffae6b")
    root = ".disk-window.skin-" + name.lower()
    rules = {
        "": f"background: {bg}; color: {ink}",
        "headerbar.disk-header, .disk-sidebar, .usage-card, .details-card, .notice, .smart-table, .smart-table listview, .table-frame":
            f"background: {surface}; color: {ink}; border-color: alpha({ink}, .16)",
        "headerbar.disk-header button, .disk-body stackswitcher button, .disk-body dropdown > button, .smart-table header button":
            f"background: {bg}; color: {ink}; border: 1px solid alpha({ink}, .25); box-shadow: none; text-shadow: none",
        "headerbar.disk-header button label, headerbar.disk-header button image, .disk-body, .counter":
            f"color: {ink}",
        ".disk-row": f"background: {bg}; color: {ink}; border-color: alpha({ink}, .15); box-shadow: none",
        ".disk-row label:not(.lamp)": "background: transparent; text-shadow: none",
        ".disk-scroll scrollbar, .disk-scroll trough": f"background: {surface}; border: none",
        ".disk-scroll slider": f"background: alpha({ink}, .48); border: none",
        ".disk-scroll slider:hover, .disk-scroll slider:active": f"background: {accent}",
        ".secondary, .path": f"color: alpha({ink}, .78)",
        ".disk-row:selected, .disk-body stackswitcher button:checked":
            f"background: mix({surface}, {accent}, .17); border-color: {accent}; color: {ink}",
        ".disk-row:hover:not(:selected), headerbar.disk-header button:hover, .disk-body stackswitcher button:hover":
            f"background: mix({surface}, {accent}, .1)",
        ".success, .temperature-curve": f"color: {ok}",
        ".row-status.warning, .metric-value.warning": f"color: {warn}; background: transparent",
        ".section-heading, .brand": f"color: {accent}",
        ".detail-row + .detail-row": f"border-color: alpha({ink}, .12)",
        ".smart-table row, .smart-table listview row": f"background: {surface}; color: {ink}",
        ".smart-table listview row:nth-child(even)": f"background: {bg}",
    }
    return "\n".join(", ".join(root + " " + part for part in selectors.split(", ")) +
                     " { " + style + "; }" for selectors, style in rules.items())
