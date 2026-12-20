import json
import math
import os
import random
from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Mesh, RoundedRectangle
from kivy.metrics import dp
from kivy.properties import NumericProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.screenmanager import Screen, ScreenManager, SlideTransition
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import platform

if platform not in ("android", "ios"):
    Window.size = (390, 820)

M3_ACCENTS = {
    "indigo": {"name": "Индиго", "light": (0.31, 0.27, 0.72, 1), "dark": (0.76, 0.73, 1.0, 1)},
    "emerald": {"name": "Изумруд", "light": (0.08, 0.45, 0.36, 1), "dark": (0.48, 0.88, 0.76, 1)},
    "sakura": {"name": "Сакура", "light": (0.68, 0.18, 0.42, 1), "dark": (1.0, 0.70, 0.84, 1)},
    "amber": {"name": "Янтарь", "light": (0.58, 0.36, 0.04, 1), "dark": (0.98, 0.78, 0.42, 1)},
    "ocean": {"name": "Океан", "light": (0.08, 0.40, 0.68, 1), "dark": (0.58, 0.82, 1.0, 1)},
}

CARD_PALETTES = [
    ("Индиго", (0.25, 0.22, 0.62, 1)),
    ("Графит", (0.14, 0.15, 0.19, 1)),
    ("Изумруд", (0.09, 0.42, 0.34, 1)),
    ("Бордо", (0.54, 0.15, 0.32, 1)),
    ("Океан", (0.10, 0.36, 0.62, 1)),
]


def build_m3_theme(mode="light", accent_key="indigo"):
    acc = M3_ACCENTS.get(accent_key, M3_ACCENTS["indigo"])
    p = acc["dark"] if mode == "amoled" else acc["light"]
    if mode == "amoled":
        return {
            "mode": "amoled",
            "accent_key": accent_key,
            "bg": (0.0, 0.0, 0.0, 1),
            "card": (0.075, 0.075, 0.095, 1),
            "container": (0.135, 0.135, 0.175, 1),
            "primary": p,
            "on_primary": (0.08, 0.08, 0.12, 1),
            "sec_cont": (p[0] * 0.26, p[1] * 0.26, p[2] * 0.28, 1),
            "on_sec_cont": (0.94, 0.94, 0.98, 1),
            "tert_cont": (0.26, 0.11, 0.18, 1),
            "on_tert_cont": (1.0, 0.82, 0.88, 1),
            "text": (0.96, 0.96, 0.99, 1),
            "subtext": (0.62, 0.62, 0.69, 1),
            "outline": (0.20, 0.20, 0.25, 1),
            "snackbar": (0.92, 0.92, 0.96, 1),
            "on_snackbar": (0.08, 0.08, 0.12, 1),
        }
    return {
        "mode": "light",
        "accent_key": accent_key,
        "bg": (0.965, 0.965, 0.99, 1),
        "card": (1.0, 1.0, 1.0, 1),
        "container": (0.925, 0.925, 0.965, 1),
        "primary": p,
        "on_primary": (1.0, 1.0, 1.0, 1),
        "sec_cont": (0.87 + p[0] * 0.1, 0.87 + p[1] * 0.1, 0.94 + p[2] * 0.05, 1),
        "on_sec_cont": (0.11, 0.11, 0.22, 1),
        "tert_cont": (1.0, 0.86, 0.90, 1),
        "on_tert_cont": (0.26, 0.03, 0.12, 1),
        "text": (0.11, 0.11, 0.15, 1),
        "subtext": (0.44, 0.44, 0.51, 1),
        "outline": (0.81, 0.81, 0.87, 1),
        "snackbar": (0.14, 0.14, 0.18, 1),
        "on_snackbar": (0.98, 0.98, 1.0, 1),
    }


def parse_digits(text):
    digits = "".join(ch for ch in text if ch.isdigit())
    return int(digits) if digits else 0


class AnimatedNumberLabel(Label):
    display_val = NumericProperty(0)

    def __init__(self, template="{} ₽", **kwargs):
        super().__init__(**kwargs)
        self.template = template
        self.target_val = 0
        self.bind(display_val=self._update_text)

    def animate_to(self, new_val, duration=0.45):
        new_val = int(new_val)
        if new_val == self.target_val and self.text:
            self._update_text(self, new_val)
            return
        self.target_val = new_val
        Animation.cancel_all(self, "display_val")
        Animation(display_val=new_val, duration=duration, t="out_expo").start(self)

    def _update_text(self, instance, value):
        num_str = f"{int(round(value)):,}".replace(",", " ")
        self.text = self.template.format(num_str)


class M3ShapeIcon(Widget):
    def __init__(self, shape="scallop", icon="vault", accent=(0.31, 0.27, 0.72, 1), **kwargs):
        super().__init__(**kwargs)
        self.shape = shape
        self.icon = icon
        self.accent = accent
        self.size_hint = (None, None)
        self.size = (dp(42), dp(42))
        self.bind(pos=self.redraw, size=self.redraw)

    def _fill_poly(self, pts):
        cx, cy = self.center_x, self.center_y
        verts = [cx, cy, 0, 0]
        inds = []
        n = len(pts) // 2
        for i in range(n):
            verts.extend([pts[2 * i], pts[2 * i + 1], 0, 0])
            inds.extend([0, i + 1, (i + 1) % n + 1])
        Mesh(vertices=verts, indices=inds, mode="triangles")

    def redraw(self, *args):
        self.canvas.clear()
        cx, cy = self.center_x, self.center_y
        s = dp(1)
        with self.canvas:
            Color(self.accent[0], self.accent[1], self.accent[2], 0.18)
            if self.shape == "scallop":
                pts = []
                for i in range(48):
                    a = (2 * math.pi * i) / 48
                    r = 17.0 * s + 2.1 * s * math.cos(8 * a)
                    pts.extend([cx + r * math.cos(a), cy + r * math.sin(a)])
                self._fill_poly(pts)
            elif self.shape == "diamond":
                pts = []
                for i in range(48):
                    a = (2 * math.pi * i) / 48
                    r = (18.0 * s) / (abs(math.cos(a)) ** 1.4 + abs(math.sin(a)) ** 1.4) ** (1 / 1.4)
                    pts.extend([cx + r * math.cos(a), cy + r * math.sin(a)])
                self._fill_poly(pts)
            else:
                RoundedRectangle(pos=(cx - 19 * s, cy - 19 * s), size=(38 * s, 38 * s), radius=[14 * s])

            Color(*self.accent)
            if self.icon == "vault":
                Line(points=[cx, cy + 9 * s, cx + 9 * s, cy, cx, cy - 9 * s, cx - 9 * s, cy], close=True, width=dp(1.7))
                Ellipse(pos=(cx - 3 * s, cy - 3 * s), size=(6 * s, 6 * s))
            elif self.icon == "food":
                Line(ellipse=(cx - 9 * s, cy - 7 * s, 18 * s, 12 * s, 180, 360), width=dp(1.7))
                Line(points=[cx - 9 * s, cy - 1 * s, cx + 9 * s, cy - 1 * s], width=dp(1.7))
                Line(points=[cx - 3 * s, cy + 3 * s, cx - 3 * s, cy + 8 * s], width=dp(1.5))
                Line(points=[cx + 3 * s, cy + 3 * s, cx + 3 * s, cy + 8 * s], width=dp(1.5))
            elif self.icon == "transport":
                Line(circle=(cx - 5 * s, cy - 5 * s, 2.8 * s), width=dp(1.6))
                Line(circle=(cx + 5 * s, cy + 5 * s, 2.8 * s), width=dp(1.6))
                Line(points=[cx - 2 * s, cy - 5 * s, cx + 4 * s, cy - 5 * s, cx - 3 * s, cy + 5 * s, cx + 3 * s, cy + 5 * s], width=dp(1.6))
            elif self.icon == "fun":
                Ellipse(pos=(cx - 3.5 * s, cy - 3.5 * s), size=(7 * s, 7 * s))
                Line(ellipse=(cx - 10 * s, cy - 4.5 * s, 20 * s, 9 * s), width=dp(1.5))


class CardChipAndNfc(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size = (dp(64), dp(24))
        self.bind(pos=self.redraw, size=self.redraw)

    def redraw(self, *args):
        self.canvas.clear()
        x, y = self.x, self.y
        s = dp(1)
        with self.canvas:
            Color(1, 1, 1, 0.35)
            RoundedRectangle(pos=(x, y + 2 * s), size=(28 * s, 20 * s), radius=[5 * s])
            Color(1, 1, 1, 0.55)
            Line(points=[x + 9 * s, y + 2 * s, x + 9 * s, y + 22 * s], width=dp(1.0))
            Line(points=[x + 19 * s, y + 2 * s, x + 19 * s, y + 22 * s], width=dp(1.0))
            Line(points=[x, y + 12 * s, x + 28 * s, y + 12 * s], width=dp(1.0))
            cx, cy = x + 40 * s, y + 12 * s
            Color(1, 1, 1, 0.75)
            Line(ellipse=(cx - 4 * s, cy - 5 * s, 8 * s, 10 * s, -55, 55), width=dp(1.3))
            Line(ellipse=(cx - 7 * s, cy - 8 * s, 14 * s, 16 * s, -55, 55), width=dp(1.3))
            Line(ellipse=(cx - 10 * s, cy - 11 * s, 20 * s, 22 * s, -55, 55), width=dp(1.3))


class ColorSwatchButton(Button):
    def __init__(self, swatch_color, checked=False, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.swatch_color = swatch_color
        self.checked = checked
        self.bind(pos=self.redraw, size=self.redraw)

    def set_checked(self, state):
        self.checked = state
        self.redraw()

    def redraw(self, *args):
        self.canvas.clear()
        cx, cy = self.center_x, self.center_y
        r = min(self.width, self.height) / 2.0
        s = dp(1)
        with self.canvas:
            Color(*self.swatch_color)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[r])
            if self.checked:
                Color(1, 1, 1, 0.9)
                Line(rounded_rectangle=(self.x + 2 * s, self.y + 2 * s, self.width - 4 * s, self.height - 4 * s, max(r - 2 * s, 2 * s)), width=dp(1.6))
                Color(1, 1, 1, 1)
                Line(points=[cx - 6 * s, cy, cx - 1.5 * s, cy - 5 * s, cx + 7 * s, cy + 5 * s], width=dp(2.2), cap="round", joint="round")


class M3Card(BoxLayout):
    def __init__(self, bg_key="card", border_key="outline", radius=24, custom_bg=None, **kwargs):
        super().__init__(**kwargs)
        self.bg_key = bg_key
        self.border_key = border_key
        self.radius = dp(radius)
        self.custom_bg = custom_bg
        with self.canvas.before:
            self.bg_col = Color(1, 1, 1, 1)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])
            self.bd_col = Color(0.8, 0.8, 0.8, 1)
            self.line = Line(rounded_rectangle=(self.x, self.y, self.width, self.height, self.radius), width=dp(1.05))
        self.bind(pos=self.update_gfx, size=self.update_gfx)

    def apply_theme(self, theme):
        if self.custom_bg:
            self.bg_col.rgba = self.custom_bg
            self.bd_col.rgba = (1, 1, 1, 0.25)
        else:
            self.bg_col.rgba = theme[self.bg_key]
            self.bd_col.rgba = theme[self.border_key]
        self.update_gfx()

    def update_gfx(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size
        self.line.rounded_rectangle = (self.x, self.y, self.width, self.height, self.radius)

    def pulse(self):
        Animation.cancel_all(self, "opacity")
        anim = Animation(opacity=0.82, duration=0.09, t="out_quad") + Animation(opacity=1.0, duration=0.20, t="out_cubic")
        anim.start(self)


class ClickableCategoryCard(M3Card):
    def __init__(self, category, on_select_cb, **kwargs):
        super().__init__(**kwargs)
        self.category = category
        self.on_select_cb = on_select_cb
        self.selected = False

    def set_selected(self, is_selected, theme):
        self.selected = is_selected
        self.bg_key = "sec_cont" if is_selected else "card"
        self.border_key = "primary" if is_selected else "outline"
        self.line.width = dp(1.7) if is_selected else dp(1.05)
        self.apply_theme(theme)

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.pulse()
            self.on_select_cb(self.category)
            return True
        return super().on_touch_down(touch)


class M3Button(Button):
    def __init__(self, bg_key="primary", text_key="on_primary", custom_bg=None, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.bold = True
        self.bg_key = bg_key
        self.text_key = text_key
        self.custom_bg = custom_bg
        self.base_bg = (0.31, 0.27, 0.72, 1)
        self._inset = 0.0
        with self.canvas.before:
            self.col_instr = Color(*self.base_bg)
            self.rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(22)])
        self.bind(pos=self.update_rect, size=self.update_rect, state=self.update_state)

    def apply_theme(self, theme):
        self.base_bg = self.custom_bg if self.custom_bg else theme[self.bg_key]
        self.col_instr.rgba = self.base_bg
        self.color = (1, 1, 1, 1) if self.custom_bg else theme[self.text_key]
        self.update_rect()

    def update_rect(self, *args):
        ins = self._inset
        self.rect.pos = (self.x + ins, self.y + ins * 0.6)
        self.rect.size = (max(self.width - ins * 2, dp(4)), max(self.height - ins * 1.2, dp(4)))
        self.rect.radius = [self.rect.size[1] / 2]

    def update_state(self, instance, value):
        if value == "down":
            self.col_instr.rgba = [max(0, c - 0.1) for c in self.base_bg[:3]] + [self.base_bg[3]]
            self._inset = dp(3)
            self.update_rect()
        else:
            self.col_instr.rgba = self.base_bg
            self._inset = 0.0
            self.update_rect()


class M3ProgressBar(Widget):
    anim_value = NumericProperty(0)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = None
        self.height = dp(14)
        with self.canvas:
            self.bg_col = Color(0.88, 0.87, 0.98, 1)
            self.bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(7)])
            self.fg_col = Color(0.31, 0.27, 0.72, 1)
            self.fg_rect = RoundedRectangle(pos=self.pos, size=(0, 0), radius=[0])
        self.bind(pos=self.update_bar, size=self.update_bar, anim_value=self.update_bar)

    def apply_theme(self, theme):
        self.bg_col.rgba = theme["sec_cont"]
        self.fg_col.rgba = theme["primary"]
        self.update_bar()

    def set_value(self, percent):
        target = max(0, min(100, percent))
        Animation.cancel_all(self, "anim_value")
        Animation(anim_value=target, duration=0.42, t="out_cubic").start(self)

    def update_bar(self, *args):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size
        if self.anim_value <= 0.2:
            self.fg_rect.pos = self.pos
            self.fg_rect.size = (0, 0)
            self.fg_rect.radius = [0]
        else:
            fill_w = max((self.width * self.anim_value) / 100.0, self.height)
            self.fg_rect.pos = self.pos
            self.fg_rect.size = (min(fill_w, self.width), self.height)
            self.fg_rect.radius = [self.height / 2]


class M3TextInput(TextInput):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_active = ""
        self.background_color = (0.92, 0.92, 0.97, 1)
        self.foreground_color = (0.11, 0.11, 0.15, 1)
        self.hint_text_color = (0.45, 0.45, 0.52, 1)
        self.cursor_color = (0.31, 0.27, 0.72, 1)
        self.padding = [dp(14), dp(11), dp(14), dp(11)]
        self.write_tab = False

    def apply_theme(self, theme):
        self.background_color = theme["container"]
        self.foreground_color = theme["text"]
        self.hint_text_color = theme["subtext"]
        self.cursor_color = theme["primary"]


class M3Snackbar(M3Card):
    def __init__(self, **kwargs):
        super().__init__(bg_key="snackbar", border_key="snackbar", radius=16, padding=[dp(16), dp(10)], **kwargs)
        self.size_hint = (None, None)
        self.height = dp(44)
        self.width = max(Window.width - dp(36), dp(240))
        self.opacity = 0
        self.lbl = Label(text="", font_size="13sp", bold=True, halign="center", valign="middle")
        self.lbl.bind(size=self.lbl.setter("text_size"))
        self.add_widget(self.lbl)
        self._hide_ev = None
        Window.bind(width=self._on_win_resize)

    def _on_win_resize(self, instance, width):
        self.width = max(width - dp(36), dp(240))
        self.x = dp(18)

    def show_message(self, text, theme):
        self.apply_theme(theme)
        self.lbl.color = theme["on_snackbar"]
        self.lbl.text = text
        if self._hide_ev:
            self._hide_ev.cancel()
        Animation.cancel_all(self)
        self.pos = (dp(18), dp(12))
        Animation(y=dp(22), opacity=1, duration=0.22, t="out_cubic").start(self)
        self._hide_ev = Clock.schedule_once(self._hide, 1.9)

    def _hide(self, dt):
        Animation(y=dp(10), opacity=0, duration=0.22, t="in_quad").start(self)
class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=[dp(18), dp(16), dp(18), dp(18)], spacing=dp(12))

        top_bar = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(46), spacing=dp(8))
        self.vault_icon = M3ShapeIcon(shape="scallop", icon="vault")
        self.title_lbl = Label(text="СейфМечты", font_size="20sp", bold=True, halign="left", valign="middle")
        self.title_lbl.bind(size=self.title_lbl.setter("text_size"))

        self.btn_profile = M3Button(
            text="Профиль",
            bg_key="sec_cont",
            text_key="on_sec_cont",
            font_size="12sp",
            size_hint=(None, None),
            size=(dp(104), dp(36))
        )
        self.btn_profile.bind(on_release=self.open_profile_modal)

        self.btn_reset = M3Button(
            text="Сброс",
            bg_key="container",
            text_key="text",
            font_size="12sp",
            size_hint=(None, None),
            size=(dp(68), dp(36))
        )
        self.btn_reset.bind(on_release=self.open_reset_confirm)

        top_bar.add_widget(self.vault_icon)
        top_bar.add_widget(self.title_lbl)
        top_bar.add_widget(self.btn_profile)
        top_bar.add_widget(self.btn_reset)
        root.add_widget(top_bar)

        self.hero_card = M3Card(orientation="vertical", padding=dp(18), spacing=dp(8), size_hint_y=None, height=dp(206))
        hero_top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(52))
        self.percent_label = AnimatedNumberLabel(template="{}%", font_size="42sp", bold=True, halign="left")
        self.percent_label.bind(size=self.percent_label.setter("text_size"))
        self.remain_badge = AnimatedNumberLabel(template="осталось {} ₽", font_size="13sp", bold=True, halign="right")
        self.remain_badge.bind(size=self.remain_badge.setter("text_size"))
        hero_top.add_widget(self.percent_label)
        hero_top.add_widget(self.remain_badge)
        self.hero_card.add_widget(hero_top)

        self.saved_label = Label(text="0 ₽ из 16 000 ₽", font_size="16sp", bold=True, halign="left", size_hint_y=None, height=dp(24))
        self.saved_label.bind(size=self.saved_label.setter("text_size"))
        self.hero_card.add_widget(self.saved_label)

        self.progress_bar = M3ProgressBar()
        self.hero_card.add_widget(self.progress_bar)

        self.daily_limit_label = Label(text="лимит на день: 350 ₽ • остаток: 350 ₽", font_size="12sp", halign="left", size_hint_y=None, height=dp(24))
        self.daily_limit_label.bind(size=self.daily_limit_label.setter("text_size"))
        self.hero_card.add_widget(self.daily_limit_label)

        self.banner = M3Card(bg_key="tert_cont", border_key="tert_cont", radius=14, padding=[dp(12), dp(6)], size_hint_y=None, height=dp(36))
        self.hint_label = Label(text="развлечения съели 0% твоей мечты", font_size="12sp", bold=True, halign="center")
        self.hint_label.bind(size=self.hint_label.setter("text_size"))
        self.banner.add_widget(self.hint_label)
        self.hero_card.add_widget(self.banner)
        root.add_widget(self.hero_card)

        self.topup_card = M3Card(orientation="vertical", padding=dp(16), spacing=dp(10), size_hint_y=None, height=dp(212))
        self.lbl_section = Label(text="Пополнить копилку", font_size="15sp", bold=True, halign="left", size_hint_y=None, height=dp(22))
        self.lbl_section.bind(size=self.lbl_section.setter("text_size"))
        self.topup_card.add_widget(self.lbl_section)

        inputs_row = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(44))
        self.input_amount = M3TextInput(hint_text="Сумма ₽", multiline=False, font_size="14sp", size_hint_x=0.45)
        self.input_amount.bind(on_text_validate=self.manual_topup)
        self.input_note = M3TextInput(hint_text="Откуда (напр. стипендия)", multiline=False, font_size="13sp", size_hint_x=0.55)
        self.input_note.bind(on_text_validate=self.manual_topup)
        inputs_row.add_widget(self.input_amount)
        inputs_row.add_widget(self.input_note)
        self.topup_card.add_widget(inputs_row)

        self.btn_manual = M3Button(text="+ Внести в сейф", bg_key="primary", text_key="on_primary", font_size="15sp", size_hint_y=None, height=dp(46))
        self.btn_manual.bind(on_release=self.manual_topup)
        self.topup_card.add_widget(self.btn_manual)

        self.btn_auto = M3Button(text="+ Автосейф (+500 ₽)", bg_key="sec_cont", text_key="on_sec_cont", font_size="14sp", size_hint_y=None, height=dp(44))
        self.btn_auto.bind(on_release=self.auto_topup)
        self.topup_card.add_widget(self.btn_auto)
        root.add_widget(self.topup_card)

        nav_box = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(48))
        self.btn_expenses = M3Button(text="Расходы", bg_key="container", text_key="text", font_size="13sp")
        self.btn_expenses.bind(on_release=lambda x: self.switch_screen("expenses", "left"))

        self.btn_cards = M3Button(text="Карты", bg_key="container", text_key="text", font_size="13sp")
        self.btn_cards.bind(on_release=lambda x: self.switch_screen("cards", "left"))

        self.btn_goal = M3Button(text="Цель и лимит", bg_key="container", text_key="text", font_size="13sp")
        self.btn_goal.bind(on_release=self.open_goal_modal)

        nav_box.add_widget(self.btn_expenses)
        nav_box.add_widget(self.btn_cards)
        nav_box.add_widget(self.btn_goal)
        root.add_widget(nav_box)

        self.anim_blocks = [self.hero_card, self.topup_card, nav_box]
        self.add_widget(root)

    def switch_screen(self, target, direction):
        self.manager.transition = SlideTransition(direction=direction, duration=0.25)
        self.manager.current = target

    def play_entrance_animation(self):
        for i, block in enumerate(self.anim_blocks):
            block.opacity = 0
            Clock.schedule_once(lambda dt, b=block: Animation(opacity=1, duration=0.26, t="out_quad").start(b), i * 0.05)

    def apply_theme(self, theme):
        self.vault_icon.accent = theme["primary"]
        self.vault_icon.redraw()
        self.title_lbl.color = theme["text"]
        self.percent_label.color = theme["primary"]
        self.remain_badge.color = theme["on_sec_cont"]
        self.saved_label.color = theme["text"]
        self.daily_limit_label.color = theme["subtext"]
        self.hint_label.color = theme["on_tert_cont"]
        self.lbl_section.color = theme["text"]
        for w in [
            self.btn_profile, self.btn_reset, self.hero_card, self.progress_bar,
            self.banner, self.topup_card, self.input_amount, self.input_note,
            self.btn_manual, self.btn_auto, self.btn_expenses, self.btn_cards, self.btn_goal
        ]:
            w.apply_theme(theme)

    def on_enter(self):
        self.refresh_ui()
        self.play_entrance_animation()

    def refresh_ui(self):
        app = App.get_running_app()
        data = app.data
        profile = data.get("profile", {})
        user_name = profile.get("name", "Профиль").strip() or "Профиль"
        self.btn_profile.text = user_name[:12]

        goal = max(int(data.get("goal_amount", 16000)), 1)
        saved = int(data.get("saved_amount", 0))
        remain = max(goal - saved, 0)
        percent = min(int((saved / goal) * 100), 100) if saved > 0 else 0

        self.percent_label.animate_to(percent)
        self.remain_badge.animate_to(remain)
        self.saved_label.text = f"{saved:,} ₽ из {goal:,} ₽".replace(",", " ")
        self.progress_bar.set_value(percent)

        expenses = data.get("expenses", {})
        total_spent = sum(int(v) for v in expenses.values())
        daily_budget = int(data.get("daily_limit", 350))
        daily_left = daily_budget - total_spent

        if daily_left >= 0:
            self.daily_limit_label.text = f"лимит на день: {daily_budget:,} ₽ • осталось: {daily_left:,} ₽".replace(",", " ")
            self.daily_limit_label.color = app.theme["subtext"]
        else:
            self.daily_limit_label.text = f"лимит {daily_budget:,} ₽ превышен на {abs(daily_left):,} ₽!".replace(",", " ")
            self.daily_limit_label.color = (0.95, 0.30, 0.45, 1)

        ent_spent = int(expenses.get("Развлечения", 0))
        self.hint_label.text = f"развлечения съели {int((ent_spent / goal) * 100)}% твоей мечты"

    def manual_topup(self, instance):
        app = App.get_running_app()
        val = parse_digits(self.input_amount.text)
        if val > 0:
            note = self.input_note.text.strip()
            app.data["saved_amount"] = int(app.data.get("saved_amount", 0)) + val
            self.input_amount.text = ""
            self.input_note.text = ""
            app.save_data()
            self.hero_card.pulse()
            self.refresh_ui()
            suffix = f" ({note})" if note else ""
            app.notify(f"+{val:,} ₽ внесено в сейф{suffix}".replace(",", " "))

    def auto_topup(self, instance):
        app = App.get_running_app()
        app.data["saved_amount"] = int(app.data.get("saved_amount", 0)) + 500
        app.save_data()
        self.hero_card.pulse()
        self.refresh_ui()
        app.notify("Автосейф: +500 ₽ зачислено")

    def open_reset_confirm(self, instance):
        app = App.get_running_app()
        theme = app.theme
        modal = ModalView(size_hint=(0.86, None), height=dp(200), background="", background_color=(0, 0, 0, 0.7))
        card = M3Card(orientation="vertical", padding=dp(20), spacing=dp(12), radius=26)
        card.apply_theme(theme)

        lbl1 = Label(text="Обнулить сейф и расходы?", font_size="17sp", bold=True, color=theme["text"], size_hint_y=None, height=dp(28))
        lbl2 = Label(text="Накопления и траты за день станут равны 0 ₽", font_size="12sp", color=theme["subtext"], halign="center", size_hint_y=None, height=dp(34))

        btns = BoxLayout(orientation="horizontal", spacing=dp(10), size_hint_y=None, height=dp(44))
        btn_cancel = M3Button(text="Отмена", bg_key="container", text_key="text")
        btn_ok = M3Button(text="Сбросить", bg_key="primary", text_key="on_primary")
        btn_cancel.apply_theme(theme)
        btn_ok.apply_theme(theme)

        def do_reset(*args):
            app.data["saved_amount"] = 0
            app.data["expenses"] = {"Еда": 0, "Транспорт": 0, "Развлечения": 0}
            app.save_data()
            self.hero_card.pulse()
            self.refresh_ui()
            modal.dismiss()
            app.notify("Сейф и расходы обнулены")

        btn_cancel.bind(on_release=modal.dismiss)
        btn_ok.bind(on_release=do_reset)
        btns.add_widget(btn_cancel)
        btns.add_widget(btn_ok)

        card.add_widget(lbl1)
        card.add_widget(lbl2)
        card.add_widget(btns)
        modal.add_widget(card)
        modal.open()

    def open_profile_modal(self, instance):
        app = App.get_running_app()
        theme = app.theme
        modal = ModalView(size_hint=(0.90, None), height=dp(440), background="", background_color=(0, 0, 0, 0.7))
        card = M3Card(orientation="vertical", padding=dp(18), spacing=dp(10), radius=26)
        card.apply_theme(theme)

        header = Label(text="Профиль и палитра M3", font_size="18sp", bold=True, color=theme["text"], size_hint_y=None, height=dp(28))
        card.add_widget(header)

        lbl_name = Label(text="Твоё имя:", font_size="12sp", color=theme["subtext"], halign="left", size_hint_y=None, height=dp(18))
        lbl_name.bind(size=lbl_name.setter("text_size"))
        card.add_widget(lbl_name)

        name_in = M3TextInput(text=app.data.get("profile", {}).get("name", "Мечтатель"), multiline=False, size_hint_y=None, height=dp(42))
        name_in.apply_theme(theme)
        card.add_widget(name_in)

        lbl_mode = Label(text="Режим экрана:", font_size="12sp", color=theme["subtext"], halign="left", size_hint_y=None, height=dp(18))
        lbl_mode.bind(size=lbl_mode.setter("text_size"))
        card.add_widget(lbl_mode)

        mode_row = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(40))
        selected_mode = [app.theme_mode]
        selected_accent = [app.accent_key]

        btn_light = M3Button(
            text="M3 Светлая",
            bg_key="primary" if selected_mode[0] == "light" else "container",
            text_key="on_primary" if selected_mode[0] == "light" else "text",
            font_size="13sp"
        )
        btn_amoled = M3Button(
            text="M3 AMOLED",
            bg_key="primary" if selected_mode[0] == "amoled" else "container",
            text_key="on_primary" if selected_mode[0] == "amoled" else "text",
            font_size="13sp"
        )

        def pick_mode(m):
            selected_mode[0] = m
            btn_light.bg_key = "primary" if m == "light" else "container"
            btn_light.text_key = "on_primary" if m == "light" else "text"
            btn_amoled.bg_key = "primary" if m == "amoled" else "container"
            btn_amoled.text_key = "on_primary" if m == "amoled" else "text"
            btn_light.apply_theme(theme)
            btn_amoled.apply_theme(theme)

        btn_light.bind(on_release=lambda x: pick_mode("light"))
        btn_amoled.bind(on_release=lambda x: pick_mode("amoled"))
        btn_light.apply_theme(theme)
        btn_amoled.apply_theme(theme)
        mode_row.add_widget(btn_light)
        mode_row.add_widget(btn_amoled)
        card.add_widget(mode_row)

        lbl_acc = Label(text="Акцентный цвет Material 3:", font_size="12sp", color=theme["subtext"], halign="left", size_hint_y=None, height=dp(18))
        lbl_acc.bind(size=lbl_acc.setter("text_size"))
        card.add_widget(lbl_acc)

        acc_row = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(42))
        acc_btns = {}

        def pick_accent(k):
            selected_accent[0] = k
            for ak, ab in acc_btns.items():
                ab.set_checked(ak == k)

        for ak, ainfo in M3_ACCENTS.items():
            b = ColorSwatchButton(swatch_color=ainfo["light"], checked=(ak == selected_accent[0]))
            b.bind(on_release=lambda inst, k=ak: pick_accent(k))
            acc_btns[ak] = b
            acc_row.add_widget(b)
        card.add_widget(acc_row)

        btns = BoxLayout(orientation="horizontal", spacing=dp(10), size_hint_y=None, height=dp(44))
        btn_cancel = M3Button(text="Отмена", bg_key="container", text_key="text")
        btn_save = M3Button(text="Применить", bg_key="primary", text_key="on_primary")
        btn_cancel.apply_theme(theme)
        btn_save.apply_theme(theme)

        def save_profile(*args):
            app.data["profile"] = {"name": name_in.text.strip() or "Мечтатель"}
            app.set_theme_and_accent(selected_mode[0], selected_accent[0])
            self.refresh_ui()
            modal.dismiss()
            app.notify("Профиль и палитра обновлены")

        btn_cancel.bind(on_release=modal.dismiss)
        btn_save.bind(on_release=save_profile)
        btns.add_widget(btn_cancel)
        btns.add_widget(btn_save)
        card.add_widget(btns)

        modal.add_widget(card)
        modal.open()

    def open_goal_modal(self, instance):
        app = App.get_running_app()
        theme = app.theme
        modal = ModalView(size_hint=(0.88, None), height=dp(320), background="", background_color=(0, 0, 0, 0.7))
        card = M3Card(orientation="vertical", padding=dp(20), spacing=dp(12), radius=26)
        card.apply_theme(theme)

        header = Label(text="Цель и дневной лимит", font_size="18sp", bold=True, color=theme["text"], size_hint_y=None, height=dp(28))
        lbl1 = Label(text="Сумма мечты (₽):", font_size="13sp", color=theme["subtext"], halign="left", size_hint_y=None, height=dp(20))
        lbl1.bind(size=lbl1.setter("text_size"))
        goal_in = M3TextInput(text=str(app.data.get("goal_amount", 16000)), multiline=False, size_hint_y=None, height=dp(44))
        goal_in.apply_theme(theme)

        lbl2 = Label(text="Лимит расходов на день (₽):", font_size="13sp", color=theme["subtext"], halign="left", size_hint_y=None, height=dp(20))
        lbl2.bind(size=lbl2.setter("text_size"))
        limit_in = M3TextInput(text=str(app.data.get("daily_limit", 350)), multiline=False, size_hint_y=None, height=dp(44))
        limit_in.apply_theme(theme)

        btns = BoxLayout(orientation="horizontal", spacing=dp(10), size_hint_y=None, height=dp(46))
        btn_cancel = M3Button(text="Отмена", bg_key="container", text_key="text")
        btn_save = M3Button(text="Сохранить", bg_key="primary", text_key="on_primary")
        btn_cancel.apply_theme(theme)
        btn_save.apply_theme(theme)

        def save_changes(*args):
            g_val = parse_digits(goal_in.text)
            l_val = parse_digits(limit_in.text)
            if g_val > 0:
                app.data["goal_amount"] = g_val
            if limit_in.text.strip() != "":
                app.data["daily_limit"] = l_val
            app.save_data()
            self.refresh_ui()
            modal.dismiss()
            app.notify("Цель и лимит сохранены")

        btn_cancel.bind(on_release=modal.dismiss)
        btn_save.bind(on_release=save_changes)
        btns.add_widget(btn_cancel)
        btns.add_widget(btn_save)

        for w in [header, lbl1, goal_in, lbl2, limit_in, btns]:
            card.add_widget(w)
        modal.add_widget(card)
        modal.open()
class ExpensesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=[dp(18), dp(16), dp(18), dp(18)], spacing=dp(12))

        top_bar = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), spacing=dp(12))
        self.btn_back = M3Button(text="← Назад", bg_key="sec_cont", text_key="on_sec_cont", font_size="14sp", size_hint_x=0.36)
        self.btn_back.bind(on_release=self.go_main)
        self.title_lbl = Label(text="Расходы", font_size="22sp", bold=True, halign="left")
        self.title_lbl.bind(size=self.title_lbl.setter("text_size"))
        top_bar.add_widget(self.btn_back)
        top_bar.add_widget(self.title_lbl)
        root.add_widget(top_bar)

        self.hint_tap = Label(text="Нажми на категорию, чтобы выбрать её", font_size="12sp", halign="left", size_hint_y=None, height=dp(18))
        self.hint_tap.bind(size=self.hint_tap.setter("text_size"))
        root.add_widget(self.hint_tap)

        self.selected_cat = "Еда"
        self.cat_labels, self.cat_name_labels, self.cat_cards, self.cat_icons = {}, {}, {}, []
        categories_meta = [
            ("Еда", "scallop", "food", (0.45, 0.42, 0.96, 1)),
            ("Транспорт", "diamond", "transport", (0.16, 0.72, 0.65, 1)),
            ("Развлечения", "squircle", "fun", (0.92, 0.34, 0.56, 1)),
        ]

        for category, shape_name, icon_name, icon_col in categories_meta:
            card = ClickableCategoryCard(
                category=category,
                on_select_cb=self.select_category,
                orientation="horizontal",
                padding=[dp(14), dp(12)],
                spacing=dp(12),
                size_hint_y=None,
                height=dp(68)
            )
            self.cat_cards[category] = card
            ic = M3ShapeIcon(shape=shape_name, icon=icon_name, accent=icon_col)
            self.cat_icons.append(ic)

            name_lbl = Label(text=category, font_size="16sp", bold=True, halign="left")
            name_lbl.bind(size=name_lbl.setter("text_size"))
            self.cat_name_labels[category] = name_lbl

            sum_lbl = AnimatedNumberLabel(template="{} ₽", font_size="17sp", bold=True, halign="right")
            sum_lbl.bind(size=sum_lbl.setter("text_size"))
            self.cat_labels[category] = sum_lbl

            card.add_widget(ic)
            card.add_widget(name_lbl)
            card.add_widget(sum_lbl)
            root.add_widget(card)

        self.total_card = M3Card(bg_key="sec_cont", border_key="sec_cont", radius=20, padding=[dp(18), dp(12)], size_hint_y=None, height=dp(58))
        self.total_label = Label(text="Потрачено: 0 ₽ из 350 ₽", font_size="16sp", bold=True)
        self.total_card.add_widget(self.total_label)
        root.add_widget(self.total_card)

        self.form_card = M3Card(orientation="vertical", padding=dp(16), spacing=dp(10), size_hint_y=None, height=dp(138))
        add_box = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(44))
        self.cat_toggle = M3Button(text="Еда ▾", bg_key="container", text_key="text", font_size="14sp", size_hint_x=0.45)
        self.cat_toggle.bind(on_release=self.cycle_category)
        self.expense_input = M3TextInput(hint_text="Сумма ₽", multiline=False, font_size="15sp", size_hint_x=0.55)
        self.expense_input.bind(on_text_validate=self.add_expense)
        add_box.add_widget(self.cat_toggle)
        add_box.add_widget(self.expense_input)
        self.form_card.add_widget(add_box)

        self.btn_add = M3Button(text="+ Записать расход", bg_key="primary", text_key="on_primary", font_size="15sp", size_hint_y=None, height=dp(48))
        self.btn_add.bind(on_release=self.add_expense)
        self.form_card.add_widget(self.btn_add)
        root.add_widget(self.form_card)

        self.add_widget(root)

    def go_main(self, instance):
        self.manager.transition = SlideTransition(direction="right", duration=0.25)
        self.manager.current = "main"

    def select_category(self, category):
        self.selected_cat = category
        self.cat_toggle.text = f"{self.selected_cat} ▾"
        app = App.get_running_app()
        if app:
            self.update_selection_highlight(app.theme)

    def update_selection_highlight(self, theme):
        for cat, card in self.cat_cards.items():
            is_sel = (cat == self.selected_cat)
            card.set_selected(is_sel, theme)
            self.cat_name_labels[cat].color = theme["on_sec_cont"] if is_sel else theme["text"]

    def apply_theme(self, theme):
        self.title_lbl.color = theme["text"]
        self.hint_tap.color = theme["subtext"]
        self.total_label.color = theme["on_sec_cont"]
        for lbl in self.cat_labels.values():
            lbl.color = theme["primary"]
        for ic in self.cat_icons:
            ic.redraw()
        self.update_selection_highlight(theme)
        for w in [self.btn_back, self.total_card, self.form_card, self.cat_toggle, self.expense_input, self.btn_add]:
            w.apply_theme(theme)

    def on_enter(self):
        self.refresh_expenses()
        for i, card in enumerate(self.cat_cards.values()):
            card.opacity = 0
            Clock.schedule_once(lambda dt, c=card: Animation(opacity=1, duration=0.24).start(c), i * 0.06)

    def cycle_category(self, instance):
        cats = ["Еда", "Транспорт", "Развлечения"]
        next_cat = cats[(cats.index(self.selected_cat) + 1) % len(cats)]
        self.select_category(next_cat)

    def add_expense(self, instance):
        app = App.get_running_app()
        val = parse_digits(self.expense_input.text)
        if val > 0:
            app.data["expenses"][self.selected_cat] = int(app.data["expenses"].get(self.selected_cat, 0)) + val
            self.expense_input.text = ""
            app.save_data()
            self.cat_cards[self.selected_cat].pulse()
            self.refresh_expenses()
            app.notify(f"-{val:,} ₽ ({self.selected_cat})".replace(",", " "))

    def refresh_expenses(self):
        app = App.get_running_app()
        expenses = app.data.get("expenses", {})
        total = 0
        for cat, lbl in self.cat_labels.items():
            amount = int(expenses.get(cat, 0))
            lbl.animate_to(amount)
            total += amount
        limit = int(app.data.get("daily_limit", 350))
        self.total_label.text = f"Потрачено: {total:,} ₽ из {limit:,} ₽".replace(",", " ")
        self.update_selection_highlight(app.theme)


class CardsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        root = BoxLayout(orientation="vertical", padding=[dp(18), dp(16), dp(18), dp(18)], spacing=dp(12))

        top_bar = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), spacing=dp(10))
        self.btn_back = M3Button(text="← Назад", bg_key="sec_cont", text_key="on_sec_cont", font_size="14sp", size_hint_x=0.34)
        self.btn_back.bind(on_release=self.go_main)
        self.title_lbl = Label(text="Мои карты", font_size="21sp", bold=True, halign="left")
        self.title_lbl.bind(size=self.title_lbl.setter("text_size"))

        self.btn_new_card = M3Button(text="+ Карта", bg_key="primary", text_key="on_primary", font_size="13sp", size_hint_x=0.30)
        self.btn_new_card.bind(on_release=self.open_add_card_modal)

        top_bar.add_widget(self.btn_back)
        top_bar.add_widget(self.title_lbl)
        top_bar.add_widget(self.btn_new_card)
        root.add_widget(top_bar)

        self.scroll = ScrollView()
        self.cards_list = BoxLayout(orientation="vertical", spacing=dp(12), size_hint_y=None)
        self.cards_list.bind(minimum_height=self.cards_list.setter("height"))
        self.scroll.add_widget(self.cards_list)
        root.add_widget(self.scroll)

        self.add_widget(root)

    def go_main(self, instance):
        self.manager.transition = SlideTransition(direction="right", duration=0.25)
        self.manager.current = "main"

    def apply_theme(self, theme):
        self.title_lbl.color = theme["text"]
        for w in [self.btn_back, self.btn_new_card]:
            w.apply_theme(theme)
        self.rebuild_cards()

    def on_enter(self):
        self.rebuild_cards()

    def rebuild_cards(self):
        app = App.get_running_app()
        if not app:
            return
        theme = app.theme
        self.cards_list.clear_widgets()
        cards = app.data.get("cards", [])

        if not cards:
            empty_card = M3Card(orientation="vertical", padding=dp(24), spacing=dp(8), size_hint_y=None, height=dp(145))
            empty_card.apply_theme(theme)
            lbl1 = Label(text="Пока нет привязанных карт", font_size="16sp", bold=True, color=theme["text"])
            lbl2 = Label(
                text="Нажми «+ Карта», введи реквизиты\nили отсканируй карту через NFC",
                font_size="13sp",
                color=theme["subtext"],
                halign="center"
            )
            empty_card.add_widget(lbl1)
            empty_card.add_widget(lbl2)
            self.cards_list.add_widget(empty_card)
            return

        for idx, c in enumerate(cards):
            col = tuple(c.get("color", [0.25, 0.22, 0.62, 1]))
            bank_card = M3Card(orientation="vertical", padding=dp(18), spacing=dp(8), radius=24, custom_bg=col, size_hint_y=None, height=dp(204))
            bank_card.apply_theme(theme)

            row1 = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(26))
            bank_title = c.get("bank", "Банк")
            lbl_bank = Label(text=bank_title, font_size="17sp", bold=True, color=(1, 1, 1, 1), halign="left")
            lbl_bank.bind(size=lbl_bank.setter("text_size"))
            btn_del = Button(
                text="Удалить",
                background_normal="",
                background_color=(0, 0, 0, 0),
                color=(1, 1, 1, 0.78),
                font_size="12sp",
                size_hint=(None, None),
                size=(dp(64), dp(26))
            )
            btn_del.bind(on_release=lambda inst, i=idx: self.delete_card(i))
            row1.add_widget(lbl_bank)
            row1.add_widget(btn_del)

            chip_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(24))
            chip_row.add_widget(CardChipAndNfc())
            chip_row.add_widget(Widget())

            masked = c.get("masked", f"••••  ••••  ••••  {c.get('last4', '0000')}")
            lbl_num = Label(text=masked, font_size="18sp", bold=True, color=(1, 1, 1, 0.96), halign="left", size_hint_y=None, height=dp(26))
            lbl_num.bind(size=lbl_num.setter("text_size"))

            meta_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(18))
            holder = c.get("holder", "CARDHOLDER").upper()
            expiry = c.get("expiry", "12/29")
            lbl_holder = Label(text=holder, font_size="11sp", color=(1, 1, 1, 0.82), halign="left")
            lbl_holder.bind(size=lbl_holder.setter("text_size"))
            lbl_exp = Label(text=f"VALID {expiry}", font_size="11sp", color=(1, 1, 1, 0.82), halign="right")
            lbl_exp.bind(size=lbl_exp.setter("text_size"))
            meta_row.add_widget(lbl_holder)
            meta_row.add_widget(lbl_exp)

            row_act = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(38))
            btn_topup_200 = M3Button(text="+200 ₽", custom_bg=(1, 1, 1, 0.22), font_size="12sp")
            btn_topup_200.apply_theme(theme)
            btn_topup_200.bind(on_release=lambda inst, bc=bank_card, bn=bank_title: self.topup_from_card(200, bc, bn))

            btn_topup_500 = M3Button(text="+500 ₽", custom_bg=(1, 1, 1, 0.22), font_size="12sp")
            btn_topup_500.apply_theme(theme)
            btn_topup_500.bind(on_release=lambda inst, bc=bank_card, bn=bank_title: self.topup_from_card(500, bc, bn))

            btn_custom = M3Button(text="Другая сумма", custom_bg=(1, 1, 1, 0.28), font_size="12sp")
            btn_custom.apply_theme(theme)
            btn_custom.bind(on_release=lambda inst, bc=bank_card, bn=bank_title: self.open_custom_card_topup(bc, bn))

            row_act.add_widget(btn_topup_200)
            row_act.add_widget(btn_topup_500)
            row_act.add_widget(btn_custom)

            bank_card.add_widget(row1)
            bank_card.add_widget(chip_row)
            bank_card.add_widget(lbl_num)
            bank_card.add_widget(meta_row)
            bank_card.add_widget(row_act)

            bank_card.opacity = 0
            self.cards_list.add_widget(bank_card)
            Clock.schedule_once(lambda dt, bc=bank_card: Animation(opacity=1, duration=0.24).start(bc), idx * 0.05)

    def topup_from_card(self, amount, card_widget, bank_name):
        app = App.get_running_app()
        app.data["saved_amount"] = int(app.data.get("saved_amount", 0)) + amount
        app.save_data()
        card_widget.pulse()
        app.notify(f"+{amount:,} ₽ с карты {bank_name}".replace(",", " "))

    def open_custom_card_topup(self, card_widget, bank_name):
        app = App.get_running_app()
        theme = app.theme
        modal = ModalView(size_hint=(0.86, None), height=dp(220), background="", background_color=(0, 0, 0, 0.7))
        card = M3Card(orientation="vertical", padding=dp(20), spacing=dp(12), radius=26)
        card.apply_theme(theme)

        hdr = Label(text=f"Пополнить с «{bank_name}»", font_size="16sp", bold=True, color=theme["text"], size_hint_y=None, height=dp(26))
        amt_in = M3TextInput(hint_text="Сумма ₽", multiline=False, size_hint_y=None, height=dp(44))
        amt_in.apply_theme(theme)

        btns = BoxLayout(orientation="horizontal", spacing=dp(10), size_hint_y=None, height=dp(44))
        btn_c = M3Button(text="Отмена", bg_key="container", text_key="text")
        btn_ok = M3Button(text="Перевести", bg_key="primary", text_key="on_primary")
        btn_c.apply_theme(theme)
        btn_ok.apply_theme(theme)

        def confirm(*args):
            val = parse_digits(amt_in.text)
            if val > 0:
                self.topup_from_card(val, card_widget, bank_name)
            modal.dismiss()

        amt_in.bind(on_text_validate=confirm)
        btn_c.bind(on_release=modal.dismiss)
        btn_ok.bind(on_release=confirm)
        btns.add_widget(btn_c)
        btns.add_widget(btn_ok)

        card.add_widget(hdr)
        card.add_widget(amt_in)
        card.add_widget(btns)
        modal.add_widget(card)
        modal.open()

    def delete_card(self, index):
        app = App.get_running_app()
        cards = app.data.get("cards", [])
        if 0 <= index < len(cards):
            removed = cards.pop(index)
            app.save_data()
            self.rebuild_cards()
            app.notify(f"Карта «{removed.get('bank', 'Карта')}» удалена")

    def open_add_card_modal(self, instance):
        app = App.get_running_app()
        theme = app.theme
        modal = ModalView(size_hint=(0.90, None), height=dp(495), background="", background_color=(0, 0, 0, 0.72))
        card = M3Card(orientation="vertical", padding=dp(18), spacing=dp(9), radius=26)
        card.apply_theme(theme)

        top_hdr = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(34), spacing=dp(8))
        header = Label(text="Новая карта", font_size="18sp", bold=True, color=theme["text"], halign="left")
        header.bind(size=header.setter("text_size"))

        btn_nfc = M3Button(text="Скан NFC", bg_key="sec_cont", text_key="on_sec_cont", font_size="12sp", size_hint=(None, None), size=(dp(108), dp(34)))
        btn_nfc.apply_theme(theme)
        top_hdr.add_widget(header)
        top_hdr.add_widget(btn_nfc)
        card.add_widget(top_hdr)

        nfc_status = Label(text="Введи данные карты или приложи её к NFC", font_size="12sp", color=theme["subtext"], halign="left", size_hint_y=None, height=dp(18))
        nfc_status.bind(size=nfc_status.setter("text_size"))
        card.add_widget(nfc_status)

        bank_in = M3TextInput(hint_text="Банк (напр. Т-Банк / Сбер / Альфа)", multiline=False, size_hint_y=None, height=dp(42))
        bank_in.apply_theme(theme)
        card.add_widget(bank_in)

        num_in = M3TextInput(hint_text="Номер карты (16 цифр)", multiline=False, size_hint_y=None, height=dp(42))
        num_in.apply_theme(theme)
        card.add_widget(num_in)

        def format_card_num(inst, val):
            digits = "".join(ch for ch in val if ch.isdigit())[:16]
            grouped = " ".join(digits[i:i + 4] for i in range(0, len(digits), 4))
            if inst.text != grouped:
                inst.text = grouped
                inst.cursor = (len(grouped), 0)

        num_in.bind(text=format_card_num)

        sec_row = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(42))
        exp_in = M3TextInput(hint_text="ММ/ГГ (08/29)", multiline=False, size_hint_x=0.52)
        cvc_in = M3TextInput(hint_text="CVC (3 цифры)", password=True, multiline=False, size_hint_x=0.48)
        exp_in.apply_theme(theme)
        cvc_in.apply_theme(theme)

        def format_exp(inst, val):
            digits = "".join(ch for ch in val if ch.isdigit())[:4]
            formatted = f"{digits[:2]}/{digits[2:]}" if len(digits) > 2 else digits
            if inst.text != formatted:
                inst.text = formatted
                inst.cursor = (len(formatted), 0)

        def format_cvc(inst, val):
            digits = "".join(ch for ch in val if ch.isdigit())[:3]
            if inst.text != digits:
                inst.text = digits
                inst.cursor = (len(digits), 0)

        exp_in.bind(text=format_exp)
        cvc_in.bind(text=format_cvc)
        sec_row.add_widget(exp_in)
        sec_row.add_widget(cvc_in)
        card.add_widget(sec_row)

        holder_in = M3TextInput(hint_text="Имя держателя (напр. IVAN IVANOV)", multiline=False, size_hint_y=None, height=dp(42))
        holder_in.apply_theme(theme)
        card.add_widget(holder_in)

        def start_nfc_scan(*args):
            nfc_status.text = "Поиск NFC-метки... поднесите карту"
            nfc_status.color = theme["primary"]
            card.pulse()

            def complete_nfc(dt):
                sample_banks = [("Т-Банк", 1), ("СберБанк", 2), ("Альфа-Банк", 3), ("ВТБ", 4)]
                b_name, col_idx = random.choice(sample_banks)
                p1 = random.choice(["2200", "4276", "5536"])
                p2 = f"{random.randint(1000, 9999)}"
                p3 = f"{random.randint(1000, 9999)}"
                p4 = f"{random.randint(1000, 9999)}"
                bank_in.text = b_name
                num_in.text = f"{p1} {p2} {p3} {p4}"
                exp_in.text = f"{random.randint(1, 12):02d}/{random.randint(27, 31)}"
                cvc_in.text = f"{random.randint(100, 999)}"
                holder_in.text = app.data.get("profile", {}).get("name", "CARDHOLDER").upper()
                select_c(col_idx)
                nfc_status.text = "Карта считана по NFC! Нажми «Добавить»"

            Clock.schedule_once(complete_nfc, 0.55)

        btn_nfc.bind(on_release=start_nfc_scan)

        lbl_col = Label(text="Цвет карты:", font_size="12sp", color=theme["subtext"], halign="left", size_hint_y=None, height=dp(18))
        lbl_col.bind(size=lbl_col.setter("text_size"))
        card.add_widget(lbl_col)

        col_row = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(40))
        chosen_col = [CARD_PALETTES[0][1]]
        col_btns = []

        def select_c(idx):
            chosen_col[0] = CARD_PALETTES[idx][1]
            for i, b in enumerate(col_btns):
                b.set_checked(i == idx)

        for i, (_, rgba) in enumerate(CARD_PALETTES):
            b = ColorSwatchButton(swatch_color=rgba, checked=(i == 0))
            b.bind(on_release=lambda inst, idx=i: select_c(idx))
            col_btns.append(b)
            col_row.add_widget(b)
        card.add_widget(col_row)

        btns = BoxLayout(orientation="horizontal", spacing=dp(10), size_hint_y=None, height=dp(44))
        btn_cancel = M3Button(text="Отмена", bg_key="container", text_key="text")
        btn_save = M3Button(text="Добавить", bg_key="primary", text_key="on_primary")
        btn_cancel.apply_theme(theme)
        btn_save.apply_theme(theme)

        def save_card(*args):
            b_name = bank_in.text.strip() or "Моя карта"
            digits = "".join(ch for ch in num_in.text if ch.isdigit())
            last4 = (digits[-4:] if len(digits) >= 4 else digits.zfill(4)) if digits else "1234"
            first4 = digits[:4] if len(digits) >= 8 else "••••"
            masked = f"{first4}  ••••  ••••  {last4}"
            expiry = exp_in.text.strip() if len(exp_in.text.strip()) == 5 else "09/29"
            holder = holder_in.text.strip() or app.data.get("profile", {}).get("name", "CARDHOLDER")

            app.data.setdefault("cards", []).append({
                "bank": b_name,
                "last4": last4,
                "masked": masked,
                "expiry": expiry,
                "holder": holder,
                "color": list(chosen_col[0])
            })
            app.save_data()
            self.rebuild_cards()
            modal.dismiss()
            app.notify(f"Карта «{b_name}» добавлена")

        btn_cancel.bind(on_release=modal.dismiss)
        btn_save.bind(on_release=save_card)
        btns.add_widget(btn_cancel)
        btns.add_widget(btn_save)
        card.add_widget(btns)

        modal.add_widget(card)
        modal.open()
class SafeDreamsApp(App):
    def _data_path(self):
        try:
            base = self.user_data_dir or os.getcwd()
            os.makedirs(base, exist_ok=True)
            return os.path.join(base, "safe_dreams_m3.json")
        except Exception:
            return "safe_dreams_m3.json"

    def build(self):
        self.title = "СейфМечты • Material 3"
        self.data_file = self._data_path()
        self.data = self.load_data()
        self.theme_mode = self.data.get("theme", "light")
        self.accent_key = self.data.get("accent", "indigo")
        self.theme = build_m3_theme(self.theme_mode, self.accent_key)

        root_overlay = FloatLayout()

        self.sm = ScreenManager()
        self.main_screen = MainScreen(name="main")
        self.exp_screen = ExpensesScreen(name="expenses")
        self.cards_screen = CardsScreen(name="cards")

        self.sm.add_widget(self.main_screen)
        self.sm.add_widget(self.exp_screen)
        self.sm.add_widget(self.cards_screen)

        self.snackbar = M3Snackbar()

        root_overlay.add_widget(self.sm)
        root_overlay.add_widget(self.snackbar)

        self.apply_current_theme()
        return root_overlay

    def notify(self, text):
        self.snackbar.show_message(text, self.theme)

    def set_theme_and_accent(self, mode, accent_key):
        self.theme_mode = mode
        self.accent_key = accent_key
        self.theme = build_m3_theme(mode, accent_key)
        self.data["theme"] = mode
        self.data["accent"] = accent_key
        self.save_data()
        self.apply_current_theme()

    def apply_current_theme(self):
        Window.clearcolor = self.theme["bg"]
        self.main_screen.apply_theme(self.theme)
        self.exp_screen.apply_theme(self.theme)
        self.cards_screen.apply_theme(self.theme)

    def load_data(self):
        default_data = {
            "theme": "light",
            "accent": "indigo",
            "profile": {"name": "Мечтатель"},
            "goal_amount": 16000,
            "saved_amount": 0,
            "daily_limit": 350,
            "expenses": {"Еда": 0, "Транспорт": 0, "Развлечения": 0},
            "cards": []
        }
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        default_data.update(loaded)
                        if not isinstance(default_data.get("expenses"), dict):
                            default_data["expenses"] = {"Еда": 0, "Транспорт": 0, "Развлечения": 0}
                        if not isinstance(default_data.get("cards"), list):
                            default_data["cards"] = []
                    return default_data
            except Exception:
                return default_data
        return default_data

    def save_data(self):
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=4)
        except Exception:
            pass


if __name__ == "__main__":
    SafeDreamsApp().run()
