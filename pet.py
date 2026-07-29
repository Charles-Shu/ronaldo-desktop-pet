# -*- coding: utf-8 -*-
"""
Ronaldo Desktop Pet  (罗纳尔多 桌面宠物)
=======================================
A transparent, frameless, always-on-top desktop companion of Cristiano Ronaldo
in a red Manchester United kit.

Features
--------
* Transparent per-pixel frameless window, always on top.
* Mostly STATIC (stands / strikes iconic poses), with occasional movement.
* Autonomously walks (and sometimes runs) along the bottom of the screen,
  randomly pausing, turning, sitting, and striking iconic poses:
      - SIUUU jump celebration (with a "SIUUUU!" speech bubble)
      - Meditation (hands crossed on chest, head up)
      - Knee slide
      - Bicycle / overhead kick
      - "Shhh / calm down" downward palm gesture
      - Pointing one finger to the sky
* Left-click  -> jump + "SIUUUU!" celebration.
* Left-drag   -> pick him up and move him; he falls with gravity when released.
* Right-click -> context menu (all actions, speed, size, always-on-top, quit).
* Speed and size adjustable (persisted to a config file).
* On Windows, uses OTHER visible windows as obstacles: he stands on their top
  edges (ledges), is blocked by their vertical sides, and respects the taskbar.

Requires: PyQt5   (pip install PyQt5)
Windows extras (optional): pywin32  (enables window-edge collision)
"""

import os
import sys
import json
import random

from PyQt5 import QtCore, QtGui, QtWidgets

# --------------------------------------------------------------------------- #
#  Optional Windows integration
# --------------------------------------------------------------------------- #
IS_WINDOWS = sys.platform.startswith("win")
try:
    if IS_WINDOWS:
        import win32gui       # type: ignore
        import win32con       # type: ignore
        HAVE_WIN32 = True
    else:
        HAVE_WIN32 = False
except Exception:
    HAVE_WIN32 = False


# --------------------------------------------------------------------------- #
#  Asset resolution (source + PyInstaller bundle)
# --------------------------------------------------------------------------- #
def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


ASSET_DIR = resource_path("assets")

FRAME_FILES = {
    "idle":     "idle.png",
    "walk1":    "walk1.png",
    "walk_mid": "walk_mid.png",
    "walk2":    "walk2.png",
    "run1":     "run1.png",
    "run_mid":  "run_mid.png",
    "run2":     "run2.png",
    "sit":      "sit.png",
    "jump":     "jump.png",
    "siu":      "siu.png",
    "meditate": "meditate.png",
    "slide":    "slide.png",
    "bicycle":  "bicycle.png",
    "quiet":    "quiet.png",
    "point":    "point.png",
    "drink":    "drink.png",
    "wipe":     "wipe.png",
    "armscross":"armscross.png",
    "hips":     "hips.png",
    "clap":     "clap.png",
    "stretch":  "stretch.png",
}

# --------------------------------------------------------------------------- #
#  Portuguese / signature phrases he has actually said or is associated with.
#  (Chinese meaning kept here as a comment for the developer.)
# --------------------------------------------------------------------------- #
PHRASES = [
    "Siuuu!",                       # 招牌庆祝呐喊
    "Vamos!",                       # “我们上！/加油！”
    "Hala Madrid!",                 # 皇马口号 “前进马德里！”
    "Trabalho!",                    # “努力（工作）！” 他常强调的信条
    "Foco e fe.",                   # “专注与信念。”
    "Obrigado!",                    # “谢谢！”
    "O melhor!",                    # “最棒的！”
    "Red Devils!",                  # 曼联绰号“红魔”（短，能完整显示）
    "Dedicacao total!",            # “全心投入！”
    "Historia!",                    # “历史（我要创造历史）！”
]


CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".ronaldo_pet_config.json")

DEFAULT_CONFIG = {
    "scale": 0.55,
    "speed": 1.6,
    "on_top": True,
}


def load_config() -> dict:
    cfg = dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg.update(json.load(f))
    except Exception:
        pass
    return cfg


def save_config(cfg: dict) -> None:
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f)
    except Exception:
        pass


# --------------------------------------------------------------------------- #
#  Window obstacle scanner (Windows only)
# --------------------------------------------------------------------------- #
class ObstacleScanner:
    def __init__(self, own_hwnd_getter):
        self._own_hwnd_getter = own_hwnd_getter
        self.rects = []

    def refresh(self):
        if not HAVE_WIN32:
            self.rects = []
            return
        own = self._own_hwnd_getter()
        results = []

        def _cb(hwnd, _):
            try:
                if hwnd == own:
                    return
                if not win32gui.IsWindowVisible(hwnd):
                    return
                if win32gui.IsIconic(hwnd):
                    return
                title = win32gui.GetWindowText(hwnd)
                if not title:
                    return
                ex = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
                if ex & win32con.WS_EX_TOOLWINDOW:
                    return
                l, t, r, b = win32gui.GetWindowRect(hwnd)
                if r - l < 80 or b - t < 60:
                    return
                results.append((l, t, r, b))
            except Exception:
                pass

        try:
            win32gui.EnumWindows(_cb, None)
        except Exception:
            pass
        self.rects = results


# --------------------------------------------------------------------------- #
#  The pet widget
# --------------------------------------------------------------------------- #
class Pet(QtWidgets.QWidget):

    BASE_W = 300
    BASE_H = 340

    # Which states are "airborne" (obey gravity) vs grounded static/moving.
    AIRBORNE = {"jump", "siu", "fall", "bicycle"}
    MOVING = {"walk", "run"}
    # Static poses that simply hold a single frame for a while.
    STATIC_POSES = {
        "idle":     "idle",
        "sit":      "sit",
        "meditate": "meditate",
        "slide":    "slide",
        "quiet":    "quiet",
        "point":    "point",
        "drink":    "drink",
        "wipe":     "wipe",
        "armscross":"armscross",
        "hips":     "hips",
        "clap":     "clap",
        "stretch":  "stretch",
    }

    def __init__(self):
        super().__init__()
        self.cfg = load_config()

        flags = (
            QtCore.Qt.FramelessWindowHint
            | QtCore.Qt.Tool
            | QtCore.Qt.WindowDoesNotAcceptFocus
        )
        if self.cfg.get("on_top", True):
            flags |= QtCore.Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
        self.setAttribute(QtCore.Qt.WA_NoSystemBackground, True)

        # load frames
        self.frames_raw = {}
        for key, fn in FRAME_FILES.items():
            pm = QtGui.QPixmap(os.path.join(ASSET_DIR, fn))
            if pm.isNull():
                pm = QtGui.QPixmap(self.BASE_W, self.BASE_H)
                pm.fill(QtCore.Qt.transparent)
            self.frames_raw[key] = pm
        self.frames = {}
        self._rescale_frames()

        # motion / state
        self.state = "idle"
        self.facing = 1
        self.frame_key = "idle"
        self.anim_tick = 0
        self.gait_index = 0        # index into WALK_CYCLE / RUN_CYCLE

        self.pos_x = 200.0
        self.pos_y = 0.0
        self.vel_y = 0.0
        self.on_ground_y = 0.0

        self.state_timer = 0
        self.turn_cooldown = 0          # frames until facing may flip again
        self.dragging = False
        self.drag_offset = QtCore.QPoint(0, 0)
        self._siu_after_jump = False
        self._pending_landing_state = None   # pose to strike after a jump lands
        self.show_siu_text = False

        # generic speech-bubble (Portuguese phrases)
        self.bubble_text = ""
        self.bubble_timer = 0                # frames the bubble stays visible
        self.speak_cooldown = random.randint(150, 400)  # frames until next auto-line

        self.scanner = ObstacleScanner(self._own_hwnd)
        self.obstacle_refresh_counter = 0

        # widget geometry (extra headroom above sprite for the speech bubble)
        self.top_pad = 70
        self.resize(self.sprite_w, self.sprite_h + self.top_pad)

        self._init_position()

        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self._update_loop)
        self.timer.start(33)          # ~30 FPS

        self._enter_state("idle")
        self.show()

    # ------------------------------------------------------------------ #
    #  scaling
    # ------------------------------------------------------------------ #
    @property
    def scale(self):
        return float(self.cfg.get("scale", 0.55))

    @property
    def sprite_w(self):
        return max(40, int(self.BASE_W * self.scale))

    @property
    def sprite_h(self):
        return max(45, int(self.BASE_H * self.scale))

    def _rescale_frames(self):
        w, h = self.sprite_w, self.sprite_h
        self.frames = {}
        for key, pm in self.frames_raw.items():
            self.frames[key] = pm.scaled(
                w, h, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation
            )

    def _own_hwnd(self):
        try:
            return int(self.winId())
        except Exception:
            return 0

    # ------------------------------------------------------------------ #
    #  screen / ground geometry
    # ------------------------------------------------------------------ #
    def _screen_rect(self):
        pt = QtCore.QPoint(int(self.pos_x + self.sprite_w / 2),
                           int(self.pos_y + self.top_pad + self.sprite_h / 2))
        screen = QtWidgets.QApplication.screenAt(pt)
        if screen is None:
            screen = QtWidgets.QApplication.primaryScreen()
        return screen.availableGeometry()

    def _sprite_bottom_offset(self):
        """Where the sprite's feet are, measured from the WIDGET top."""
        return self.top_pad + self.sprite_h

    def _ground_line(self):
        """Window-top Y so the sprite feet rest on the floor."""
        sr = self._screen_rect()
        return sr.bottom() - self._sprite_bottom_offset() + 1

    def _init_position(self):
        sr = self._screen_rect()
        self.pos_x = sr.left() + sr.width() * 0.4
        self.pos_y = self._ground_line()
        self.on_ground_y = self.pos_y
        self.move(int(self.pos_x), int(self.pos_y))

    def _feet_center_x(self):
        return self.pos_x + self.sprite_w / 2

    def _resolve_ground(self):
        sr = self._screen_rect()
        floor = sr.bottom() - self._sprite_bottom_offset() + 1
        fx = self._feet_center_x()
        best = floor
        if HAVE_WIN32 and self.scanner.rects:
            feet_y = self.pos_y + self._sprite_bottom_offset()
            for (l, t, r, b) in self.scanner.rects:
                if l + 6 <= fx <= r - 6:
                    ledge_top = t
                    if sr.top() + 10 < ledge_top < floor + self._sprite_bottom_offset():
                        candidate = ledge_top - self._sprite_bottom_offset() + 1
                        if candidate < best and (feet_y <= ledge_top + 18):
                            best = candidate
        return best

    def _blocked_horizontally(self, new_x):
        if not (HAVE_WIN32 and self.scanner.rects):
            return False
        fx = new_x + self.sprite_w / 2
        feet_y = self.pos_y + self._sprite_bottom_offset()
        for (l, t, r, b) in self.scanner.rects:
            if t <= feet_y <= b:
                if self.facing == 1 and l - 4 <= fx <= l + 6:
                    return True
                if self.facing == -1 and r - 6 <= fx <= r + 4:
                    return True
        return False

    def _try_flip(self):
        """Flip facing, but only if the cooldown allows it (prevents jitter)."""
        if self.turn_cooldown <= 0:
            self.facing *= -1
            self.turn_cooldown = 18      # ~0.6s before it may flip again

    # ------------------------------------------------------------------ #
    #  state machine
    # ------------------------------------------------------------------ #
    def _enter_state(self, state):
        self.state = state
        self.show_siu_text = False
        # a couple of poses have signature lines
        if state == "slide":
            self._say("Vamos!", frames=80)
        elif state == "point":
            if random.random() < 0.6:
                self._say("Historia!", frames=80)
        if state in self.STATIC_POSES:
            self.frame_key = self.STATIC_POSES[state]
            # static poses are held longer -> "mostly static"
            if state == "idle":
                self.state_timer = random.randint(70, 160)
            else:
                self.state_timer = random.randint(90, 200)
        elif state in ("walk", "run"):
            # walking/running are silent connectors -> clear any bubble
            self.bubble_timer = 0
            self.bubble_text = ""
        if state == "walk":
            # walking is a short "connector" that leads into the next pose
            self.gait_index = 0
            self.frame_key = "walk1"
            self.state_timer = random.randint(55, 120)
        elif state == "run":
            self.gait_index = 0
            self.frame_key = "run1"
            self.state_timer = random.randint(40, 85)
        elif state == "jump":
            self.frame_key = "jump"
            self.vel_y = -13.5
        elif state == "siu":
            self.frame_key = "siu"
            self.state_timer = 30
            self.show_siu_text = True

    def _pick_new_state(self):
        """Weighted random next behaviour. Static-heavy, motion secondary.

        NOTE: moving states (walk/run) keep the CURRENT facing direction.
        Facing only flips when the pet hits an obstacle/edge or on a click.
        """
        # (state, weight)  -- static poses dominate
        choices = [
            ("idle",     18),
            ("meditate",  8),
            ("quiet",     6),
            ("point",     6),
            ("armscross", 7),
            ("hips",      7),
            ("clap",      6),
            ("stretch",   6),
            ("sit",       6),
            ("slide",     4),
            ("drink",     6),
            ("wipe",      6),
            ("walk",     13),
            ("run",       6),
            ("jump",      3),
            ("siu",       3),
            ("bicycle",   2),
        ]
        total = sum(w for _, w in choices)
        r = random.uniform(0, total)
        upto = 0
        pick = "idle"
        for name, w in choices:
            upto += w
            if r <= upto:
                pick = name
                break

        if pick == "jump":
            self._start_jump(siu=False)
        elif pick == "siu":
            self._start_jump(siu=True)
        elif pick == "bicycle":
            self._start_bicycle()
        else:
            self._enter_state(pick)

    def _start_jump(self, siu=False):
        if self.state in self.AIRBORNE:
            return
        self._siu_after_jump = siu
        self._pending_landing_state = None
        self._enter_state("jump")

    def _start_siu(self):
        self._start_jump(siu=True)

    def _start_bicycle(self):
        if self.state in self.AIRBORNE:
            return
        # jump into the air and show the bicycle-kick frame while airborne
        self._siu_after_jump = False
        self._pending_landing_state = "idle"
        self.state = "bicycle"
        self.frame_key = "bicycle"
        self.vel_y = -12.0

    def _say(self, text=None, frames=70):
        """Show a Portuguese speech bubble for a while."""
        if text is None:
            text = random.choice(PHRASES)
        self.bubble_text = text
        self.bubble_timer = frames
        self.speak_cooldown = random.randint(200, 500)

    # ------------------------------------------------------------------ #
    #  main loop
    # ------------------------------------------------------------------ #
    def _update_loop(self):
        if self.turn_cooldown > 0:
            self.turn_cooldown -= 1

        # speech-bubble timers
        if self.bubble_timer > 0:
            self.bubble_timer -= 1
        if self.speak_cooldown > 0:
            self.speak_cooldown -= 1
        elif self.bubble_timer <= 0 and not self.dragging:
            # occasionally say a Portuguese line when standing still / posing.
            # NEVER while walking or running (those are silent connectors).
            if self.state in ("idle", "meditate", "point", "quiet"):
                if random.random() < 0.25:
                    self._say()
                else:
                    self.speak_cooldown = random.randint(120, 300)
            else:
                self.speak_cooldown = random.randint(120, 300)

        self.obstacle_refresh_counter += 1
        if self.obstacle_refresh_counter >= 20:
            self.obstacle_refresh_counter = 0
            self.scanner.refresh()

        if self.dragging:
            self._animate()
            return

        if self.state in self.MOVING:
            self._do_move()
        elif self.state in self.STATIC_POSES:
            self._do_static()
        elif self.state in self.AIRBORNE:
            self._do_airborne()

        self._apply_gravity_if_needed()
        self.move(int(self.pos_x), int(self.pos_y))
        self._animate()

    def _do_move(self):
        base = 2.2 if self.state == "walk" else 4.6      # run is faster
        speed = base * float(self.cfg.get("speed", 1.6))
        step = speed * self.facing
        new_x = self.pos_x + step

        sr = self._screen_rect()
        hit_wall = False
        if new_x < sr.left():
            new_x = sr.left(); hit_wall = True
        elif new_x + self.sprite_w > sr.right():
            new_x = sr.right() - self.sprite_w; hit_wall = True

        if hit_wall:
            self._try_flip()
        elif self._blocked_horizontally(new_x):
            self._try_flip()
        else:
            self.pos_x = new_x

        target_y = self._resolve_ground()
        if target_y < self.pos_y:
            self.pos_y = target_y
        self.on_ground_y = target_y

        self.state_timer -= 1
        if self.state_timer <= 0:
            self._pick_new_state()

    def _do_static(self):
        self.frame_key = self.STATIC_POSES[self.state]
        self.on_ground_y = self._resolve_ground()
        self.state_timer -= 1
        if self.state_timer <= 0:
            self._pick_new_state()

    def _do_airborne(self):
        self.vel_y += 1.1
        self.pos_y += self.vel_y
        ground = self._resolve_ground()
        self.on_ground_y = ground

        if self.state == "bicycle":
            self.frame_key = "bicycle"
        elif self.state == "siu":
            self.frame_key = "siu"
        else:
            self.frame_key = "jump"

        if self.pos_y >= ground:
            self.pos_y = ground
            self.vel_y = 0.0
            if self._siu_after_jump:
                self._siu_after_jump = False
                self._enter_state("siu")           # land -> hold SIUUU + text
            elif self.state == "siu":
                self.state_timer -= 1
                if self.state_timer <= 0:
                    self._pick_new_state()
            else:
                nxt = self._pending_landing_state
                self._pending_landing_state = None
                if nxt:
                    self._enter_state(nxt)
                else:
                    self._pick_new_state()
        else:
            if self.state == "siu":
                self.frame_key = "jump"            # in air use jump art

    def _apply_gravity_if_needed(self):
        if self.state in self.AIRBORNE:
            return
        ground = self._resolve_ground()
        if self.pos_y < ground - 2:
            self.state = "fall"
            self.frame_key = "jump"
            self.vel_y = 0.0

    # ------------------------------------------------------------------ #
    #  animation
    # ------------------------------------------------------------------ #
    # 3-frame gait cycles:  contact -> passing -> contact -> passing -> ...
    WALK_CYCLE = ["walk1", "walk_mid", "walk2", "walk_mid"]
    RUN_CYCLE = ["run1", "run_mid", "run2", "run_mid"]

    def _animate(self):
        self.anim_tick += 1
        if self.dragging:
            self.frame_key = "jump"
        elif self.state == "walk":
            # advance one cycle step every N ticks
            if self.anim_tick % 7 == 0:
                self.gait_index = (self.gait_index + 1) % len(self.WALK_CYCLE)
            self.frame_key = self.WALK_CYCLE[self.gait_index]
        elif self.state == "run":
            if self.anim_tick % 4 == 0:
                self.gait_index = (self.gait_index + 1) % len(self.RUN_CYCLE)
            self.frame_key = self.RUN_CYCLE[self.gait_index]
        self.update()

    # ------------------------------------------------------------------ #
    #  painting
    # ------------------------------------------------------------------ #
    def paintEvent(self, _event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.SmoothPixmapTransform, True)
        painter.setRenderHint(QtGui.QPainter.Antialiasing, True)

        pm = self.frames.get(self.frame_key, self.frames.get("idle"))
        if pm is not None:
            x = (self.width() - pm.width()) // 2
            y = self.top_pad + (self.sprite_h - pm.height())
            if self.facing == -1:
                pm = pm.transformed(QtGui.QTransform().scale(-1, 1),
                                    QtCore.Qt.SmoothTransformation)
            painter.drawPixmap(x, y, pm)

        # decide what (if anything) to show in the speech bubble
        text = ""
        if self.show_siu_text:
            text = "Siuuu!"
        elif self.bubble_timer > 0 and self.bubble_text:
            text = self.bubble_text
        if text:
            self._draw_bubble(painter, text)

    # a single, consistent bubble font for ALL lines
    BUBBLE_FONT_FAMILY = "Segoe UI"     # clean modern font (falls back gracefully)

    def _draw_bubble(self, painter, text):
        """Draw a uniform white speech bubble with black text above the head.

        Font size is uniform: it is chosen from a fixed reference string so that
        every line renders at the same size, and only shrinks if a very long
        line would overflow the widget width.
        """
        # uniform reference size (based on the longest common line "Dedicacao total!")
        ref = "Dedicacao total!"
        fs = max(11, int(self.sprite_h * 0.095))

        def make_font(size):
            f = QtGui.QFont(self.BUBBLE_FONT_FAMILY, size, QtGui.QFont.DemiBold)
            f.setBold(True)
            return f

        # ensure even the reference string fits; that fixes the size for all lines
        for _ in range(20):
            font = make_font(fs)
            fm = QtGui.QFontMetrics(font)
            pad = int(fs * 0.6)
            ref_w = fm.horizontalAdvance(ref) + pad * 2
            if ref_w <= self.width() - 4 or fs <= 8:
                break
            fs -= 1

        # now, if THIS specific line is still wider than the widget, shrink a bit
        font = make_font(fs)
        fm = QtGui.QFontMetrics(font)
        pad = int(fs * 0.6)
        while fm.horizontalAdvance(text) + pad * 2 > self.width() - 4 and fs > 8:
            fs -= 1
            font = make_font(fs)
            fm = QtGui.QFontMetrics(font)
            pad = int(fs * 0.6)

        painter.setFont(font)
        tw = fm.horizontalAdvance(text)
        th = fm.height()
        bw = tw + pad * 2
        bh = th + int(pad * 0.8)
        bx = max(1, (self.width() - bw) // 2)
        by = max(2, self.top_pad - bh - 6)

        # bubble body (white, subtle border) + tail
        path = QtGui.QPainterPath()
        path.addRoundedRect(QtCore.QRectF(bx, by, bw, bh), bh * 0.4, bh * 0.4)
        cx = self.width() // 2
        tail = QtGui.QPolygonF([
            QtCore.QPointF(cx - fs * 0.32, by + bh - 1),
            QtCore.QPointF(cx + fs * 0.32, by + bh - 1),
            QtCore.QPointF(cx, by + bh + fs * 0.55),
        ])
        painter.setPen(QtGui.QPen(QtGui.QColor(200, 200, 200), 1))
        painter.setBrush(QtGui.QColor(255, 255, 255, 245))
        painter.drawPath(path)
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawPolygon(tail)

        painter.setPen(QtGui.QColor(25, 25, 25))
        painter.drawText(QtCore.QRectF(bx, by, bw, bh),
                         QtCore.Qt.AlignCenter, text)

    # ------------------------------------------------------------------ #
    #  mouse interaction
    # ------------------------------------------------------------------ #
    def mousePressEvent(self, e):
        if e.button() == QtCore.Qt.LeftButton:
            self.dragging = True
            self._drag_moved = False
            self.drag_offset = e.globalPos() - self.frameGeometry().topLeft()
            self.setCursor(QtCore.Qt.ClosedHandCursor)
        elif e.button() == QtCore.Qt.RightButton:
            self._show_menu(e.globalPos())

    def mouseMoveEvent(self, e):
        if self.dragging and (e.buttons() & QtCore.Qt.LeftButton):
            self._drag_moved = True
            new_top_left = e.globalPos() - self.drag_offset
            self.pos_x = float(new_top_left.x())
            self.pos_y = float(new_top_left.y())
            self.move(int(self.pos_x), int(self.pos_y))

    def mouseReleaseEvent(self, e):
        if e.button() == QtCore.Qt.LeftButton and self.dragging:
            self.dragging = False
            self.setCursor(QtCore.Qt.ArrowCursor)
            if getattr(self, "_drag_moved", False):
                self.state = "fall"
                self.frame_key = "jump"
                self.vel_y = 0.0
            else:
                self._on_click()

    def _on_click(self):
        """A plain click: randomly SIUUU, do a small action, or turn around."""
        roll = random.random()
        if roll < 0.45:
            self._start_siu()                      # 45%: SIUUU celebration
        elif roll < 0.65:
            self._enter_state("drink")             # 20%: drink water
        elif roll < 0.82:
            self._enter_state("wipe")              # 17%: wipe sweat
        else:
            # 18%: turn around and walk the other way
            self.turn_cooldown = 0
            self._try_flip()
            self._enter_state("walk")

    # ------------------------------------------------------------------ #
    #  context menu
    # ------------------------------------------------------------------ #
    def _show_menu(self, global_pos):
        m = QtWidgets.QMenu()
        m.setStyleSheet("""
            QMenu { background:#2b2b2b; color:#eee; border:1px solid #c00; padding:4px;}
            QMenu::item { padding:5px 22px 5px 14px; }
            QMenu::item:selected { background:#c00; }
            QMenu::separator { height:1px; background:#555; margin:4px 8px; }
        """)

        # --- actions submenu -----------------------------------------
        actions = m.addMenu("🎬  动作")
        act_map = {}
        for label, key in [
            ("⚽  SIUUU 庆祝",     ("special", "siu")),
            ("🧘  冥想庆祝",       ("state",   "meditate")),
            ("🛝  滑跪庆祝",       ("state",   "slide")),
            ("🚲  倒钩射门",       ("special", "bicycle")),
            ("🤫  嘘（安静）",     ("state",   "quiet")),
            ("☝️  单手指天",       ("state",   "point")),
            ("🙅  双臂抱胸",       ("state",   "armscross")),
            ("🧎  叉腰",           ("state",   "hips")),
            ("👏  鼓掌",           ("state",   "clap")),
            ("🙆  伸展热身",       ("state",   "stretch")),
            ("🦘  跳一下",         ("special", "jump")),
            ("🪑  坐下",           ("state",   "sit")),
            ("💧  喝水",           ("state",   "drink")),
            ("😅  擦汗",           ("state",   "wipe")),
            ("🚶  走一走",         ("state",   "walk")),
            ("🏃  跑起来",         ("state",   "run")),
            ("🧍  站立",           ("state",   "idle")),
        ]:
            a = actions.addAction(label)
            act_map[a] = key

        m.addSeparator()
        act_say = m.addAction("💬  说句台词")
        m.addSeparator()

        # size submenu
        size_menu = m.addMenu("📏  大小")
        for label, val in [("小 (0.35)", 0.35), ("中 (0.55)", 0.55),
                           ("大 (0.8)", 0.8), ("超大 (1.1)", 1.1)]:
            a = size_menu.addAction(label)
            a.setCheckable(True)
            a.setChecked(abs(self.scale - val) < 0.01)
            a.triggered.connect(lambda _c, v=val: self._set_scale(v))

        # speed submenu
        speed_menu = m.addMenu("🏃  速度")
        for label, val in [("慢 (0.8)", 0.8), ("正常 (1.6)", 1.6),
                           ("快 (2.6)", 2.6), ("疾风 (4.0)", 4.0)]:
            a = speed_menu.addAction(label)
            a.setCheckable(True)
            a.setChecked(abs(float(self.cfg.get("speed", 1.6)) - val) < 0.01)
            a.triggered.connect(lambda _c, v=val: self._set_speed(v))

        m.addSeparator()
        act_top = m.addAction("📌  总在最前")
        act_top.setCheckable(True)
        act_top.setChecked(bool(self.cfg.get("on_top", True)))
        m.addSeparator()
        act_quit = m.addAction("❌  退出")

        chosen = m.exec_(global_pos)
        if chosen is None:
            return
        if chosen in act_map:
            kind, val = act_map[chosen]
            if kind == "state":
                self._enter_state(val)
            elif kind == "special":
                if val == "siu":
                    self._start_siu()
                elif val == "jump":
                    self._start_jump(siu=False)
                elif val == "bicycle":
                    self._start_bicycle()
        elif chosen == act_say:
            self._say()
        elif chosen == act_top:
            self._toggle_on_top(act_top.isChecked())
        elif chosen == act_quit:
            QtWidgets.QApplication.quit()

    def _set_scale(self, v):
        self.cfg["scale"] = float(v)
        save_config(self.cfg)
        old_center = self.pos_x + self.sprite_w / 2
        self._rescale_frames()
        self.resize(self.sprite_w, self.sprite_h + self.top_pad)
        self.pos_x = old_center - self.sprite_w / 2
        self.pos_y = self._resolve_ground()
        self.move(int(self.pos_x), int(self.pos_y))

    def _set_speed(self, v):
        self.cfg["speed"] = float(v)
        save_config(self.cfg)

    def _toggle_on_top(self, on):
        self.cfg["on_top"] = bool(on)
        save_config(self.cfg)
        flags = self.windowFlags()
        if on:
            flags |= QtCore.Qt.WindowStaysOnTopHint
        else:
            flags &= ~QtCore.Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.show()


def main():
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    app = QtWidgets.QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    pet = Pet()          # noqa: F841
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
