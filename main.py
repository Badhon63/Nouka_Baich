import asyncio
import math
import os
import random
import sys

os.environ.setdefault("SDL_RENDER_SCALE_QUALITY", "linear")
import pygame

AUDIO_BUF = 4096 if sys.platform == "emscripten" else 512      # browser-e boro buffer: gaan bhenge jay na
try:
    pygame.mixer.pre_init(44100, -16, 2, AUDIO_BUF)
except pygame.error:
    pass
pygame.init()
WIN_W, WIN_H = 1000, 560
is_fullscreen = False
# SCALED: game nijer 1000x560 size-e cholbe, window/fullscreen-e ashol screen onujayi smooth scale hobe. vsync: ghosting/tearing kombe
IS_WEB = sys.platform == "emscripten"      # browser-e (pygbag) challe True
try:
    if IS_WEB:
        screen = pygame.display.set_mode((WIN_W, WIN_H))
    else:
        screen = pygame.display.set_mode((WIN_W, WIN_H), pygame.SCALED | pygame.RESIZABLE, vsync=1)
except (pygame.error, TypeError):
    screen = pygame.display.set_mode((WIN_W, WIN_H))
try:                                                      # shuru-te-i "Loading" dekhao (browser-e build-er shomoy kalo screen na thake)
    _lf = pygame.font.Font(None, 44)
    screen.fill((14, 30, 50))
    _t = _lf.render("Loading Nouka Baich...", True, (255, 226, 130))
    screen.blit(_t, _t.get_rect(center=(WIN_W // 2, WIN_H // 2)))
    pygame.display.flip()
except Exception:
    pass
WIDTH, HEIGHT = screen.get_size()

pygame.display.set_caption("Bangla Nouka Baich - Side View")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 28)

try:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    BASE_DIR = os.getcwd()
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def load_image(filename):
    path = os.path.join(ASSETS_DIR, filename)
    if not os.path.exists(path):
        return None
    try:
        return pygame.image.load(path).convert_alpha()
    except pygame.error:
        return None


def fit_sprite(img, width=None, height=None, crop=None):
    """স্বচ্ছ ফাঁকা অংশ কেটে, aspect ratio ঠিক রেখে স্কেল করে (stretch হবে না)।"""
    if img is None:
        return None
    if crop is None:
        crop = img.get_bounding_rect(40)
    img = img.subsurface(crop).copy()
    w, h = img.get_size()
    if width is not None:
        height = max(1, round(h * width / w))
    else:
        width = max(1, round(w * height / h))
    return pygame.transform.smoothscale(img, (width, height))


# nouka (player + 3 rival) - shob nouka-r jonno ekoi crop, ekoi size, jate chhoto (250px) hoy ar 4-ta pasha-pasha dhore
BOAT_W = 250
HULL_DROP = 22            # lane-er y theke nouka-r tola koto niche
_boat_files = ["boat_frame1.png", "boat_frame2.png", "lal_tara1.png", "lal_tara2.png",
               "nil_bijoy1.png", "nil_bijoy2.png", "sobuj_panshi1.png", "sobuj_panshi2.png"]
_boat_raw = {n: load_image(n) for n in _boat_files}
_union = None
for _img in _boat_raw.values():
    if _img is not None:
        _r = _img.get_bounding_rect(40)
        _union = _r.copy() if _union is None else _union.union(_r)


def load_boat_frames(a, b):
    out = []
    for n in (a, b):
        img = _boat_raw.get(n)
        if img is not None and _union is not None:
            out.append(fit_sprite(img, width=BOAT_W, crop=_union))
    return out if len(out) == 2 else []


boat_frames = load_boat_frames("boat_frame1.png", "boat_frame2.png")
BOAT_H = boat_frames[0].get_height() if boat_frames else 70
HYACINTH_W = 80
hyacinth_img = fit_sprite(load_image("hyacinth.png"), width=HYACINTH_W)

# আকাশের মেঘ
cloud_img = fit_sprite(load_image("clouds.png"), width=240)

# পাড়ের দৃশ্য (বসতভিটা, প্রাইমারি স্কুল, মাটির ঘর, গাছ)
compound_img = fit_sprite(load_image("village_compound.png"), width=400)
school_img = fit_sprite(load_image("primary_school.png"), width=250)
house_img = fit_sprite(load_image("village_house.png"), width=200)
tree_img = fit_sprite(load_image("tree.png"), width=130)

SCENERY_ASSETS = {
    "compound": compound_img,
    "school": school_img,
    "house": house_img,
    "tree": tree_img,
}

SCENERY_OFFSETS = {
    "compound": 14,
    "school": 8,
    "house": 8,
    "tree": 8,
}

# bank_road.png: ছবির কোন row-তে আকাশ শেষ (উপরের স্বচ্ছ অংশ) আর কোন row-তে পাড় নদীর সাথে মিশেছে
bank_src = load_image("bank_road.png")
BANK_H_RATIO = 0.22      # স্ক্রিনের উচ্চতার কত অংশ জুড়ে পাড় থাকবে
BANK_ROAD_FRAC = 0.40    # পাড়ের নিচ থেকে কত অংশ উপরে রাস্তা (বাড়ি-ঘর এখানে দাঁড়ায়)
BANK_OVERLAP = 6         # পাড়ের নিচের কিনারা নদীর কতটুকু ভেতরে ঢুকবে
WATER_HIDE = 24          # নদীর ছবি পাড়ের পেছনে কতটুকু উপর থেকে শুরু হবে

# নদীর ছবি
water_src = load_image("river_water.png")

# রঙ
SKY_TOP = (125, 190, 245)
SKY_BOTTOM = (210, 236, 255)
BANK_TOP = (86, 158, 78)
BANK_BOTTOM = (52, 114, 58)
BANK_EDGE = (36, 78, 44)
RIVER_BLUE = (24, 108, 156)
BOAT_WOOD = (120, 58, 24)
BOAT_TRIM = (225, 55, 45)
HYACINTH_GREEN = (52, 128, 58)


RIVER_RATIO = 0.40       # nodi ager cheye choura (par/akash kom, nodi beshi)


def get_lanes(h):
    """4-ta lane, pasha-pasha 4-ta nouka-r jonno."""
    top = int(h * RIVER_RATIO) + 62
    bottom = h - 48
    n = 4
    return [round(top + (bottom - top) * i / (n - 1)) for i in range(n)]


LANES = get_lanes(HEIGHT)


def build_sky(w, h):
    """মসৃণ উল্লম্ব গ্রেডিয়েন্ট (২টা আলাদা রঙের ব্লক নয়)।"""
    surf = pygame.Surface((w, h))
    for y in range(h):
        t = y / max(1, h - 1)
        col = tuple(int(SKY_TOP[i] + (SKY_BOTTOM[i] - SKY_TOP[i]) * t) for i in range(3))
        pygame.draw.line(surf, col, (0, y), (w, y))
    return surf.convert()


def build_bank(river_y, h):
    """bank_road.png: ফাঁকা অংশ কেটে aspect ঠিক রেখে স্কেল, mirror-tile করে seamless strip।"""
    if bank_src is None:
        return None, 0, 0, 0
    img = bank_src.subsurface(bank_src.get_bounding_rect(40)).copy()
    global bank_k
    bh = max(1, round(h * BANK_H_RATIO))
    bank_k = bh / img.get_height()
    bw = max(1, round(img.get_width() * bh / img.get_height()))
    scaled = pygame.transform.smoothscale(img, (bw, bh))
    strip = pygame.Surface((bw * 2, bh), pygame.SRCALPHA)
    strip.blit(scaled, (0, 0))
    strip.blit(pygame.transform.flip(scaled, True, False), (bw, 0))
    return strip.convert_alpha(), bw, river_y + BANK_OVERLAP - bh, bh


def build_water(river_y, h):
    """river_water.png: aspect ঠিক রেখে স্কেল, mirror-tile করে seamless strip।"""
    if water_src is None:
        return None, 0, 0
    top = river_y - WATER_HIDE
    wh = max(1, h - top)
    ww = max(1, round(water_src.get_width() * wh / water_src.get_height()))
    scaled = pygame.transform.smoothscale(water_src, (ww, wh))
    strip = pygame.Surface((ww * 2, wh))
    strip.blit(scaled, (0, 0))
    strip.blit(pygame.transform.flip(scaled, True, False), (ww, 0))
    return strip.convert(), ww, top


bank_k = 1.0
river_y = ground_y = bank_y = bank_w = bank_h = water_w = water_y = 0
sky_surf = bank_strip = water_strip = None


def rebuild_scene():
    global river_y, ground_y, bank_y, bank_w, bank_h, sky_surf, bank_strip
    global water_strip, water_w, water_y
    river_y = int(HEIGHT * RIVER_RATIO)
    sky_surf = build_sky(WIDTH, river_y + BANK_OVERLAP)
    bank_strip, bank_w, bank_y, bank_h = build_bank(river_y, HEIGHT)
    water_strip, water_w, water_y = build_water(river_y, HEIGHT)
    if bank_strip:
        ground_y = bank_y + bank_h - int(bank_h * BANK_ROAD_FRAC)
    else:
        ground_y = river_y - int(HEIGHT * 0.08)


rebuild_scene()

from types import SimpleNamespace

# =====================================================================
#  RACE SETTINGS
# =====================================================================
boat_x = 110                     # player-er nouka screen-e fixed thake
BOW_X = boat_x + BOAT_W          # player-er nouka-r mathar x
WS = 1.15                        # water-er jinish (nouka, kochuripana) distance-unit pichhu koto px sorbe
BS = 0.48                        # par-er scenery distance-unit pichhu koto px sorbe
RACE_LEN = 18000.0               # race koto distance (~75 sec)
START_DIST = -10.0               # start line-er thik pichone
CAPSIZE_TIME = 3.5               # nouka ultale koto second lage
START_GATE_X = 500               # haat_start surface-er bhitor gate-er x
FINISH_GATE_X = 90               # haat_finish surface-er bhitor gate-er x

OW, OH = 190, 95                 # samne-asha nouka (chhoto size)
OB = round(118 * OH / 125)       # hull-er tola
WAVE_W, WAVE_H = 230, 100        # boro dheu

big_font = pygame.font.Font(None, 130)
mid_font = pygame.font.Font(None, 46)
hud_font = pygame.font.Font(None, 30)
small_font = pygame.font.Font(None, 22)


# =====================================================================
#  SOUND  (bg_song1-3, wave_sound, starting_crowd, ending_crowd)
# =====================================================================
import array

MUSIC_VOL = 0.35                       # bg song-er volume (crowd/wave-er cheye kom, jate sound-gulo shona jay)
audio = SimpleNamespace(ok=False, muted=False, music=[], wave=None, start=None, end=None, wave_ch=None, status="Sound: starting...")
SHOW_FPS = [False]                      # F3 chaple FPS dekhay
keys = {"row": False, "boost": False}  # ENTER (nouka chalano) / SPACE (boost) dhore ache kina

# sound file ei folder gulo-te khuje dekhe (apnar "New folder"-o dhore)
SOUND_DIRS = [os.path.join(ASSETS_DIR, "sounds"), os.path.join(ASSETS_DIR, "New folder"), ASSETS_DIR]


def find_sound(*names):
    for d in SOUND_DIRS:
        for n in names:
            for ext in (".ogg", ".wav", ".mp3"):      # browser-e shudhu ogg chole, desktop-e mp3-o
                p = os.path.join(d, n + ext)
                if os.path.exists(p):
                    return p
    return None


def normalize_sound(snd, peak=0.9):
    """khub aste record kora sound (jemon wave_sound) ke ucchu kore, jate shona jay."""
    try:
        fmt = pygame.mixer.get_init()
        if not fmt or fmt[1] != -16:
            return snd
        a = array.array("h")
        a.frombytes(snd.get_raw())
        if not len(a):
            return snd
        mx = max(max(a), -min(a))
        if mx < 100:
            return snd
        gain = peak * 32767.0 / mx
        if gain < 1.05:
            return snd
        return pygame.mixer.Sound(buffer=array.array("h", [int(x * gain) for x in a]).tobytes())
    except Exception:
        return snd


def apply_volume():
    if not audio.ok:
        return
    m = 0.0 if audio.muted else 1.0
    pygame.mixer.music.set_volume(MUSIC_VOL * m)
    for sn in (audio.start, audio.end, audio.wave):
        if sn:
            sn.set_volume(m)


def init_audio():
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(44100, -16, 2, AUDIO_BUF)
        pygame.mixer.set_num_channels(12)
    except pygame.error:
        audio.status = "Sound: no audio device found"
        return
    audio.ok = True
    for n in ("bg_song1", "bg_song2", "bg_song3"):
        p = find_sound(n)
        if p:
            audio.music.append(p)

    def load(names, norm=False):
        p = find_sound(*names)
        if not p:
            return None
        try:
            sn = pygame.mixer.Sound(p)
            return normalize_sound(sn) if norm else sn
        except pygame.error:
            return None

    audio.wave = load(("wave_sound",), True)
    audio.start = load(("starting_crowd", "staring_crowd"))
    audio.end = load(("ending_crowd",))
    apply_volume()
    got = "%d/3 songs, wave %s, start crowd %s, end crowd %s" % (
        len(audio.music), "OK" if audio.wave else "MISSING", "OK" if audio.start else "MISSING", "OK" if audio.end else "MISSING")
    audio.status = "Sound: " + got
    if not (audio.music and audio.wave and audio.start and audio.end):
        audio.status += "  -> put the files in assets/sounds"
    print("[sound]", got, "| looked in:", ", ".join(SOUND_DIRS))


def play_sfx(snd, vol=1.0):
    if audio.ok and snd and not audio.muted:
        ch = snd.play()
        if ch:
            ch.set_volume(vol)


def play_wave(vol=1.0):
    """wave_sound: wave ashar somoy baje. age theke baje thakle abar shuru kore na (dhorone dhorone bhenge jay na)."""
    if not audio.ok or not audio.wave or audio.muted:
        return
    if audio.wave_ch is not None and audio.wave_ch.get_busy():
        return
    audio.wave_ch = audio.wave.play()
    if audio.wave_ch:
        audio.wave_ch.set_volume(vol)


def play_track():
    if not audio.ok or not audio.music:
        return
    try:
        pygame.mixer.music.load(audio.music[st.music_i % len(audio.music)])
        apply_volume()
        pygame.mixer.music.play()
    except pygame.error:
        pass


def stop_audio():
    audio.wave_ch = None
    if audio.ok:
        pygame.mixer.music.stop()
        pygame.mixer.stop()


def toggle_mute():
    audio.muted = not audio.muted
    apply_volume()
    if st.mode != "ready":
        set_banner("Sound OFF" if audio.muted else "Sound ON", 1.0, (255, 255, 255))


def update_audio(dt):
    """gaan: nouka jotokkhon cholche totokkhon baje. crowd: start/finish-e."""
    if not audio.ok:
        return
    s = st
    P = s.P
    if s.mode != s.prev_mode:
        s.prev_mode = s.mode
        if s.mode == "countdown":
            play_sfx(audio.start)                                  # starting_crowd
        elif s.mode == "racing":
            s.music_i = random.randrange(max(1, len(audio.music)))
            play_track()
            s.music_on, s.music_paused, s.still_t, s.go_t, s.start_faded = True, False, 0.0, 0.0, False
        elif s.mode == "finished":
            s.music_on = False
            pygame.mixer.music.fadeout(1500)
            play_sfx(audio.end)                                    # ending_crowd
    if s.mode == "racing" and s.music_on:
        s.go_t += dt
        if s.go_t > 7.0 and not s.start_faded:
            s.start_faded = True
            if audio.start:
                audio.start.fadeout(2500)
        moving = P.speed > 0.8 and P.capsize_t <= 0
        if moving:
            s.still_t = 0.0
            if s.music_paused:
                pygame.mixer.music.unpause()
                s.music_paused = False
        else:
            s.still_t += dt
            if s.still_t > 0.6 and not s.music_paused:
                pygame.mixer.music.pause()
                s.music_paused = True
        if not s.music_paused and not pygame.mixer.music.get_busy():
            s.music_i += 1                                         # ek gaan shesh hole porer gaan
            play_track()


init_audio()


_text_cache = {}
_panel_cache = {}


def render_text(text, fnt, color):
    key = (text, id(fnt), color)
    img = _text_cache.get(key)
    if img is None:
        if len(_text_cache) > 400:
            _text_cache.clear()
        img = fnt.render(text, True, color)
        _text_cache[key] = img
    return img


def draw_text(text, fnt, color, pos, center=False, shadow=True):
    img = render_text(text, fnt, color)
    r = img.get_rect()
    if center:
        r.center = pos
    else:
        r.topleft = pos
    if shadow:
        screen.blit(render_text(text, fnt, (20, 20, 30)), (r.x + 2, r.y + 2))
    screen.blit(img, r)
    return r


def panel(rect, alpha=150, color=(10, 18, 30), radius=12):
    key = (rect[2], rect[3], alpha, color, radius)
    surf = _panel_cache.get(key)
    if surf is None:
        if len(_panel_cache) > 120:
            _panel_cache.clear()
        surf = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
        pygame.draw.rect(surf, (*color, alpha), (0, 0, rect[2], rect[3]), border_radius=radius)
        surf = surf.convert_alpha()
        _panel_cache[key] = surf
    screen.blit(surf, (rect[0], rect[1]))


# =====================================================================
#  HAAT BAZAR GHAT (start) ar MELA GHAT (finish) - code diye aka
# =====================================================================
HAAT_W, HAAT_H = 590, 205
OUTLINE = (62, 40, 24)
BAMBOO = (170, 132, 66)
WOOD = (146, 98, 52)
WOOD_LT = (186, 134, 74)
SAREE_COLS = [(205, 58, 58), (52, 110, 190), (232, 170, 40), (60, 150, 88), (150, 70, 160), (230, 110, 60)]
SHIRT_COLS = [(240, 240, 230), (70, 120, 190), (190, 80, 60), (90, 150, 100), (220, 190, 70)]
LUNGI_COLS = [(60, 90, 150), (150, 60, 60), (80, 130, 90), (210, 210, 200)]
SKINS = [(166, 108, 70), (142, 92, 58), (190, 130, 88), (120, 76, 46)]
GOODS = [(206, 52, 42), (86, 156, 62), (236, 146, 40), (178, 136, 82), (120, 72, 150)]
CANOPY_COLS = [(214, 64, 52), (52, 112, 196), (232, 168, 40), (70, 150, 90), (160, 70, 150)]


def build_haat(kind):
    S = 2
    rnd = random.Random(7 if kind == "start" else 19)
    surf = pygame.Surface((HAAT_W * S, HAAT_H * S), pygame.SRCALPHA)
    base = HAAT_H - 6

    def _i(v):
        return int(round(v * S))

    def R(x, y, w, h, col, out=None):
        rc = (_i(x), _i(y), _i(w), _i(h))
        pygame.draw.rect(surf, col, rc)
        if out:
            pygame.draw.rect(surf, out, rc, S)

    def C(x, y, r, col, out=None):
        pygame.draw.circle(surf, col, (_i(x), _i(y)), _i(r))
        if out:
            pygame.draw.circle(surf, out, (_i(x), _i(y)), _i(r), S)

    def PG(pts, col, out=None):
        p = [(_i(x), _i(y)) for x, y in pts]
        pygame.draw.polygon(surf, col, p)
        if out:
            pygame.draw.polygon(surf, out, p, S)

    def L(p1, p2, col, w=1):
        pygame.draw.line(surf, col, (_i(p1[0]), _i(p1[1])), (_i(p2[0]), _i(p2[1])), max(1, _i(w)))

    def person(x, arms_up=False):
        skin = rnd.choice(SKINS)
        h = rnd.randint(34, 42)
        if rnd.random() < 0.45:  # meye, saree
            col = rnd.choice(SAREE_COLS)
            PG([(x - 5, base - h + 11), (x + 5, base - h + 11), (x + 7, base - 2), (x - 7, base - 2)], col, OUTLINE)
            C(x, base - h + 6, 5, (30, 22, 18))
            C(x + 1, base - h + 7, 4, skin)
        else:  # purush, lungi + shirt
            shirt = rnd.choice(SHIRT_COLS)
            lungi = rnd.choice(LUNGI_COLS)
            R(x - 5, base - h + 11, 10, 14, shirt, OUTLINE)
            R(x - 5, base - h + 25, 10, h - 27, lungi, OUTLINE)
            R(x - 4, base - 3, 3, 3, skin)
            R(x + 1, base - 3, 3, 3, skin)
            C(x, base - h + 6, 5, skin, OUTLINE)
            if rnd.random() < 0.4:
                R(x - 4, base - h + 1, 8, 3, (245, 245, 240))
        if arms_up:
            L((x - 5, base - h + 13), (x - 10, base - h + 2), skin, 2)
            L((x + 5, base - h + 13), (x + 10, base - h + 2), skin, 2)
        else:
            L((x - 5, base - h + 13), (x - 6, base - h + 24), skin, 2)
            L((x + 5, base - h + 13), (x + 6, base - h + 24), skin, 2)

    def stall(x, w, col):
        # bash-er khuti
        R(x - 2, base - 78, 4, 78, BAMBOO, OUTLINE)
        R(x + w - 2, base - 78, 4, 78, BAMBOO, OUTLINE)
        # dokandar
        vc = rnd.choice(SHIRT_COLS)
        R(x + w / 2 - 7, base - 58, 14, 26, vc, OUTLINE)
        C(x + w / 2, base - 64, 6, rnd.choice(SKINS), OUTLINE)
        R(x + w / 2 - 5, base - 71, 10, 3, (245, 245, 240))
        # counter + jinish
        R(x, base - 32, w, 24, WOOD, OUTLINE)
        R(x - 2, base - 35, w + 4, 4, WOOD_LT, OUTLINE)
        n = int(w // 10)
        for i in range(n):
            gc = rnd.choice(GOODS)
            C(x + 6 + i * 10, base - 40, 4.5, gc, OUTLINE)
            if i % 2 == 0:
                C(x + 11 + i * 10, base - 45, 4, rnd.choice(GOODS), OUTLINE)
        # chhad
        PG([(x - 12, base - 72), (x + w + 12, base - 72), (x + w + 6, base - 96), (x - 6, base - 96)], col, OUTLINE)
        nst = 6
        for i in range(0, nst, 2):
            a0, a1 = i / nst, (i + 1) / nst
            PG([(x - 6 + (w + 12) * a0, base - 96), (x - 6 + (w + 12) * a1, base - 96),
                (x - 12 + (w + 24) * a1, base - 72), (x - 12 + (w + 24) * a0, base - 72)], (242, 236, 220))
        step = (w + 24) / 8
        for i in range(8):
            C(x - 12 + step * (i + 0.5), base - 72, step / 2, col if i % 2 else (242, 236, 220), OUTLINE)
        # bosta
        R(x + w + 8, base - 16, 14, 16, (222, 206, 172), OUTLINE)

    def bunting(x1, x2, ytop):
        pts = []
        for i in range(25):
            t = i / 24
            pts.append((x1 + (x2 - x1) * t, ytop + 8 * math.sin(math.pi * t)))
        for a, b in zip(pts, pts[1:]):
            L(a, b, (90, 60, 40), 1)
        for i in range(2, 24, 3):
            x, y = pts[i]
            PG([(x - 4, y), (x + 4, y), (x, y + 9)], rnd.choice(SAREE_COLS), OUTLINE)

    def gate(gx, label, col):
        R(gx - 66, base - 156, 6, 156, BAMBOO, OUTLINE)
        R(gx + 60, base - 156, 6, 156, BAMBOO, OUTLINE)
        R(gx - 62, base - 152, 124, 26, col, OUTLINE)
        for i in range(0, 124, 8):
            R(gx - 62 + i, base - 126, 8, 6, (20, 20, 20) if (i // 8) % 2 == 0 else (245, 245, 245), OUTLINE)
        f = pygame.font.Font(None, 21 * S)
        t = f.render(label, True, (255, 255, 255))
        surf.blit(t, (_i(gx) - t.get_width() // 2, _i(base - 139) - t.get_height() // 2))
        for sx in (gx - 60, gx + 34):  # Bangladesh flag
            R(sx, base - 168, 26, 16, (0, 106, 78), OUTLINE)
            C(sx + 12, base - 160, 4.5, (219, 35, 55))

    def sign(cx, text):
        R(cx - 34, base - 118, 4, 22, BAMBOO, OUTLINE)
        R(cx + 30, base - 118, 4, 22, BAMBOO, OUTLINE)
        R(cx - 52, base - 134, 104, 20, (36, 120, 70), OUTLINE)
        f = pygame.font.Font(None, 16 * S)
        t = f.render(text, True, (255, 255, 255))
        surf.blit(t, (_i(cx) - t.get_width() // 2, _i(base - 124) - t.get_height() // 2))

    if kind == "start":
        xs = [14, 142, 270]
        for i, x in enumerate(xs):
            stall(x, 104, CANOPY_COLS[i % len(CANOPY_COLS)])
        sign(xs[1] + 52, "HAAT BAZAR")
        bunting(xs[0] - 6, xs[2] + 110, base - 100)
        for px in (126, 134, 250, 258, 380, 392, 404, 418, 432, 452, 468, 540, 556):
            person(px)
        gate(START_GATE_X, "START", (200, 40, 44))
    else:
        xs = [196, 324, 452]
        for i, x in enumerate(xs):
            stall(x, 104, CANOPY_COLS[(i + 2) % len(CANOPY_COLS)])
        sign(xs[1] + 52, "GRAM MELA")
        bunting(xs[0] - 6, xs[2] + 110, base - 100)
        for px in (22, 34, 46, 58, 70, 110, 122, 134, 150, 168, 180, 310, 440, 566):
            person(px, arms_up=px < 190)
        gate(FINISH_GATE_X, "FINISH", (30, 120, 60))
        for _ in range(26):  # confetti
            R(rnd.randint(10, 190), rnd.randint(20, 110), 3, 3, rnd.choice(SAREE_COLS))
        for bx in (14, 176, 198):  # belun
            col = rnd.choice(SAREE_COLS)
            C(bx, base - 150, 9, col, OUTLINE)
            L((bx, base - 141), (bx + 2, base - 100), (60, 50, 40), 1)

    return pygame.transform.smoothscale(surf, (HAAT_W, HAAT_H))


def _has_asset(name):
    return os.path.exists(os.path.join(ASSETS_DIR, name))


if not _has_asset("starting_point.png"):
    SCENERY_ASSETS["haat_start"] = build_haat("start")
if not _has_asset("ending_point.png"):
    SCENERY_ASSETS["haat_finish"] = build_haat("finish")
SCENERY_OFFSETS["haat_start"] = 12
SCENERY_OFFSETS["haat_finish"] = 12


# =====================================================================
#  SAMNE-ASHA NOUKA (pal-er nouka, chhoi-wala nouka) - code diye aka
# =====================================================================
DW, DH, DB = 250, 125, 118


def make_country_boat(kind, sail_col, seed):
    S = 3
    rnd = random.Random(seed)
    surf = pygame.Surface((DW * S, DH * S), pygame.SRCALPHA)

    def _i(v):
        return int(round(v * S))

    def PG(pts, col, out=None, w=1):
        p = [(_i(x), _i(y)) for x, y in pts]
        pygame.draw.polygon(surf, col, p)
        if out:
            pygame.draw.polygon(surf, out, p, _i(w))

    def L(p1, p2, col, w=1):
        pygame.draw.line(surf, col, (_i(p1[0]), _i(p1[1])), (_i(p2[0]), _i(p2[1])), max(1, _i(w)))

    def C(x, y, r, col):
        pygame.draw.circle(surf, col, (_i(x), _i(y)), _i(r))

    def gun(t):
        return 80 - 14 * (2 * abs(t - 0.5)) ** 2.5

    def bot(t):
        return DB - 34 * (2 * abs(t - 0.5)) ** 1.4

    n = 28
    xs = [8 + (DW - 16) * i / n for i in range(n + 1)]
    ts = [i / n for i in range(n + 1)]
    hull = [(x, gun(t)) for x, t in zip(xs, ts)] + [(x, bot(t)) for x, t in reversed(list(zip(xs, ts)))]

    if kind == "sail":
        mx = 118
        # sail
        PG([(mx + 3, 12), (mx + 101, 30), (mx + 95, 74), (mx + 3, 76)], sail_col, (120, 100, 70), 1)
        for k in (1, 2, 3):
            L((mx + 3 + 24 * k, 14 + 4.5 * k), (mx + 3 + 23 * k, 76 - 0.4 * k), tuple(int(c * 0.82) for c in sail_col), 1)
        for _ in range(3):
            px, py = rnd.randint(mx + 8, mx + 80), rnd.randint(26, 58)
            PG([(px, py), (px + 14, py), (px + 14, py + 10), (px, py + 10)], tuple(int(c * 0.78) for c in sail_col))
        L((mx, 8), (mx, 82), (88, 60, 34), 4)
        L((mx + 3, 76), (mx + 98, 74), (88, 60, 34), 3)
        L((mx + 101, 30), (DW - 20, 70), (70, 56, 40), 1)
    else:
        # chhoi (khor-er chhauni)
        pts = []
        for i in range(0, 31):
            a = math.pi * i / 30
            pts.append((120 - 52 * math.cos(a), 84 - 46 * math.sin(a)))
        PG(pts, (178, 142, 74), (110, 82, 40), 1.2)
        for k in range(1, 6):
            a = math.pi * k / 6
            L((120 - 52 * math.cos(a), 84 - 46 * math.sin(a)), (120 - 52 * math.cos(a), 84), (126, 96, 46), 1)
        pygame.draw.ellipse(surf, (46, 32, 22), (_i(64), _i(56), _i(14), _i(28)))
        L((DW - 22, 40), (DW - 42, DB - 6), (130, 96, 50), 2.5)  # lagi (bash)

    # hull
    PG(hull, (112, 66, 36), (52, 30, 16), 1.2)
    PG([(x, gun(t) + 10) for x, t in zip(xs, ts)] + [(x, gun(t) + 13) for x, t in reversed(list(zip(xs, ts)))], (84, 50, 28))
    PG([(x, gun(t) + 22) for x, t in zip(xs, ts)] + [(x, gun(t) + 24.5) for x, t in reversed(list(zip(xs, ts)))], (84, 50, 28))
    L((xs[0], gun(0)), (xs[-1], gun(1)), (190, 140, 82), 2.5)
    for i in range(len(xs) - 1):
        L((xs[i], gun(ts[i])), (xs[i + 1], gun(ts[i + 1])), (190, 140, 82), 2.5)

    # bosta (bow-r dike)
    for k in range(3):
        pygame.draw.ellipse(surf, (222, 206, 172), (_i(34 + k * 12), _i(66 - (k % 2) * 4), _i(14), _i(10)))
    # majhi (stern)
    px = 214
    PG([(px - 5, 64), (px + 5, 64), (px + 5, 76), (px - 5, 76)], rnd.choice([(235, 235, 225), (200, 220, 240)]), (60, 50, 40), 0.8)
    PG([(px - 5, 50), (px + 5, 50), (px + 5, 64), (px - 5, 64)], rnd.choice([(70, 110, 180), (190, 90, 60), (90, 150, 100)]), (60, 50, 40), 0.8)
    C(px, 44, 5, (160, 104, 66))
    L((px - 5, 52), (px - 9, 60), (160, 104, 66), 2)
    L((px + 5, 52), (px + 9, 60), (160, 104, 66), 2)

    return pygame.transform.smoothscale(surf, (OW, OH)).convert_alpha()


onc_imgs = [] if _has_asset("small_boat.png") else [
    make_country_boat("sail", (238, 224, 192), 1),
    make_country_boat("sail", (236, 196, 150), 2),
    make_country_boat("chhoi", (0, 0, 0), 3),
]
ONC_HULL = {id(_i): OB for _i in onc_imgs}
IMG_STATUS = ""                        # sprite-er bhitor hull-er tola kothay
_small_boat_src = load_image("small_boat.png")
if _small_boat_src is not None:                                   # small_boat.png thakle sheta-i samne-asha nouka
    _small_boat = fit_sprite(_small_boat_src, width=215)
    onc_imgs = [_small_boat]
    ONC_HULL = {id(_small_boat): _small_boat.get_height()}


# =====================================================================
#  BORO DHEU (jhor-er dheu) - code diye aka
# =====================================================================
DWW, DWH = 300, 130


def make_wave(seed):
    S = 2
    W, H = DWW * S, DWH * S
    rnd = random.Random(seed)
    peak = 0.30

    def top(x):
        u = x / W
        v = (u / peak) ** 0.55 if u < peak else ((1 - u) / (1 - peak)) ** 1.5
        return (H - 8 * S) - v * (H - 34 * S)

    pts = [(x, top(x)) for x in range(0, W + 1, 4)] + [(W, H), (0, H)]
    mask = pygame.Surface((W, H), pygame.SRCALPHA)
    pygame.draw.polygon(mask, (255, 255, 255, 255), pts)
    grad = pygame.Surface((W, H), pygame.SRCALPHA)
    for y in range(H):
        t = max(0.0, min(1.0, (y - H * 0.2) / (H * 0.8)))
        col = (int(92 + (14 - 92) * t), int(170 + (74 - 170) * t), int(186 + (104 - 186) * t), 228)
        pygame.draw.line(grad, col, (0, y), (W, y))
    grad.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    for _ in range(9):  # dheu-r gay-er dag
        x0 = rnd.randint(int(0.1 * W), int(0.85 * W))
        lo, hi = int(top(x0)) + 16 * S, H - 14 * S
        if lo >= hi:
            continue
        y0 = rnd.randint(lo, hi)
        pygame.draw.line(grad, (170, 220, 232, 150), (x0, y0), (x0 + rnd.randint(20, 50) * S, y0 - rnd.randint(2, 6) * S), 2 * S)
    for x in range(0, W, 9):  # foena
        u = x / W
        r = rnd.randint(3, 7) * S + (2 * S if abs(u - peak) < 0.2 else 0)
        pygame.draw.circle(grad, (244, 251, 253, 255), (x, int(top(x)) + rnd.randint(-2, 4) * S), r)
    cx = int(peak * W)
    pygame.draw.arc(grad, (242, 250, 252, 240), (cx - 40 * S, int(top(cx)) - 6 * S, 76 * S, 46 * S), 0.25 * math.pi, 1.15 * math.pi, 4 * S)
    return pygame.transform.smoothscale(grad, (WAVE_W, WAVE_H)).convert_alpha()


wave_imgs = [] if _has_asset("wave.png") else [make_wave(1), make_wave(2)]
_wave_src = load_image("wave.png")
if _wave_src is not None:                                         # wave.png thakle sheta-i dheu
    WAVE_W = 240
    wave_imgs = [fit_sprite(_wave_src, width=WAVE_W)]
    WAVE_H = wave_imgs[0].get_height()
IMG_STATUS = "Images: wave.png %s, small_boat.png %s" % ("OK" if _wave_src is not None else "MISSING (using drawn wave)",
                                                         "OK" if _small_boat_src is not None else "MISSING (using drawn boats)")
print("[images]", IMG_STATUS)


# =====================================================================
#  START / FINISH LANDMARK (starting_point.png, ending_point.png)
# =====================================================================
LANDMARK_INFO = {
    # top/bottom = ছবির কোন row থেকে কোন row পর্যন্ত আসল content, cliff = মাটির কিনারার row, gate = start/finish line যে x-এ পড়বে
    "haat_start": {"src": load_image("starting_point.png"), "top": 162, "bottom": 624, "cliff": 591, "gate": 790},
    "haat_finish": {"src": load_image("ending_point.png"), "top": 126, "bottom": 664, "cliff": 637, "gate": 1148},
}
LANDMARKS = {}


def sharpen(surf, amount=0.5):
    """halka unsharp-mask (numpy lage na) - scale korar por ghola bhab komay."""
    w, h = surf.get_size()
    blur = pygame.transform.smoothscale(pygame.transform.smoothscale(surf, (max(1, w // 2), max(1, h // 2))), (w, h))
    pos = surf.copy()
    pos.blit(blur, (0, 0), special_flags=pygame.BLEND_RGB_SUB)      # surf - blur (jekhane surf beshi ujjol)
    neg = blur.copy()
    neg.blit(surf, (0, 0), special_flags=pygame.BLEND_RGB_SUB)      # blur - surf
    gv = int(255 * amount)
    pos.fill((gv, gv, gv), special_flags=pygame.BLEND_RGB_MULT)
    neg.fill((gv, gv, gv), special_flags=pygame.BLEND_RGB_MULT)
    out = surf.copy()
    out.blit(pos, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    out.blit(neg, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
    return out


def clean_alpha(surf, threshold=60):
    """aboychhan semi-transparent dhushor kinara (dag) muche dey."""
    m = pygame.mask.from_surface(surf, threshold)
    keep = m.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
    out = surf.copy()
    out.blit(keep, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return out


def feather(surf, left=0, right=0):
    """dui pashe-r kata kinara dhire dhire mishiye dey (par-er sathe mile jay)."""
    w, h = surf.get_size()
    mask = pygame.Surface((w, h), pygame.SRCALPHA)
    mask.fill((255, 255, 255, 255))
    for i in range(left):
        pygame.draw.line(mask, (255, 255, 255, int(255 * i / left)), (i, 0), (i, h))
    for i in range(right):
        pygame.draw.line(mask, (255, 255, 255, int(255 * i / right)), (w - 1 - i, 0), (w - 1 - i, h))
    out = surf.copy()
    out.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return out


def build_landmarks():
    """start/finish ghat. Start ghat ekdom screen-er left kinara theke shuru (kata dag dekha jabe na).
    Image 1344px-er theke chhoto (web version) hole-o thik kaj kore: shob row/x 1344-wide reference theke scale hoy."""
    LANDMARKS.clear()
    ks = BOW_X / LANDMARK_INFO["haat_start"]["gate"]        # screen px per reference px: start gate -> BOW_X, left edge -> 0
    for kind, info in LANDMARK_INFO.items():
        src = info["src"]
        if src is not None and bank_strip:
            sc = src.get_width() / 1344.0                   # source px per reference px
            top, bottom, cliff = (round(info[n] * sc) for n in ("top", "bottom", "cliff"))
            crop = pygame.Rect(0, top, src.get_width(), bottom - top + 1)
            w, h = max(1, round(1344 * ks)), max(1, round(crop.h / sc * ks))
            surf = pygame.transform.smoothscale(src.subsurface(crop).copy(), (w, h)).convert_alpha()
            surf = clean_alpha(sharpen(surf, 0.55))
            if kind == "haat_start":
                surf = feather(surf, left=0, right=56)
            else:
                surf = feather(surf, left=56, right=40)
            surf = surf.convert_alpha()
            bank_sc = (bank_src.get_width() / 1344.0) if bank_src is not None else 1.0
            cliff_screen = bank_y + bank_h - round(8 * bank_sc * bank_k)    # bank_road-er cliff-er row-er shathe mila
            y = cliff_screen - round((cliff - top) / sc * ks)
            LANDMARKS[kind] = {"surf": surf, "y": y, "gate_x": round(info["gate"] * ks)}
        else:                                                       # image na thakle code-e aka ghat
            img = SCENERY_ASSETS.get(kind)
            if img is None:
                img = SCENERY_ASSETS[kind] = build_haat("start" if kind == "haat_start" else "finish")
            gx = START_GATE_X if kind == "haat_start" else FINISH_GATE_X
            LANDMARKS[kind] = {"surf": img, "y": ground_y - img.get_height() + 12, "gate_x": gx}


def scenery_img(kind):
    lm = LANDMARKS.get(kind)
    return lm["surf"] if lm else SCENERY_ASSETS.get(kind)


build_landmarks()


# =====================================================================
#  RACER (player + competitor nouka)
# =====================================================================
if not boat_frames:
    _ph = pygame.Surface((BOAT_W, BOAT_H), pygame.SRCALPHA)
    pygame.draw.polygon(_ph, BOAT_WOOD, [(0, BOAT_H - 50), (BOAT_W, BOAT_H - 55), (BOAT_W - 50, BOAT_H - 5), (40, BOAT_H - 5)])
    boat_frames = [_ph, _ph]


def tint_frames(frames, rgb):
    out = []
    for fr in frames:
        t = fr.copy()
        t.fill((*rgb, 255), special_flags=pygame.BLEND_RGBA_MULT)
        out.append(t)
    return out


RIVALS = [
    # name, HUD colour, (frame1, frame2), tint (image na thakle), base speed, skill (kotota shotorko)
    ("Lal Tara", (232, 70, 70), ("lal_tara1.png", "lal_tara2.png"), (255, 170, 160), 3.88, 0.75),
    ("Nil Bijoy", (70, 120, 235), ("nil_bijoy1.png", "nil_bijoy2.png"), (170, 200, 255), 3.97, 0.60),
    ("Sobuj Panshi", (60, 190, 90), ("sobuj_panshi1.png", "sobuj_panshi2.png"), (180, 255, 180), 4.06, 0.85),
]

st = SimpleNamespace()

SCENERY_SEQUENCE = ["compound", "school", "house", "tree"]


def draw_bird(x, y, phase):
    flap = math.sin(phase) * 6
    pygame.draw.lines(screen, (45, 55, 70), False, [(x - 10, y - flap), (x, y + 2), (x + 10, y - flap)], 2)



class Racer:
    def __init__(self, name, color, lane, dist, base, skill, frames, is_player=False):
        self.name = name
        self.color = color
        self.lane = lane
        self.y = float(LANES[lane])
        self.dist = dist
        self.speed = 0.0
        self.base = base
        self.skill = skill
        self.frames = frames
        self.is_player = is_player
        self.frame_idx = random.randint(0, 1)
        self.frame_t = random.random() * 0.4
        self.phase = random.uniform(0, 6.28)
        self.capsize_t = 0.0
        self.slow_t = 0.0
        self.boost_t = 0.0
        self.lane_cd = 0.0
        self.bump_cd = 0.0
        self.burst_t = 0.0
        self.next_burst = random.uniform(5, 12)
        self.follow_cap = None
        self.finish_time = None
        self.stamina = 100.0
        self.boost_lock = False
        self.rolls = {}

    def sx(self):
        return boat_x + (self.dist - st.P.dist) * WS


def new_id():
    st.next_id += 1
    return st.next_id


def new_race():
    s = st
    stop_audio()
    s.prev_mode = "ready"
    s.music_on, s.music_paused, s.still_t, s.go_t, s.start_faded, s.music_i = False, False, 0.0, 0.0, False, 0
    s.mode = "ready"          # ready -> countdown -> racing -> finished -> results
    s.cd = 3.0
    s.clock = 0.0
    P = Racer("YOU", (255, 215, 70), 1, START_DIST, 4.0, 1.0, boat_frames, True)
    rivals = []
    lanes = [0, 2, 3]            # 4-ta nouka pasha-pasha, ekoi start line-e
    for i, (nm, col, files, tint, base, skill) in enumerate(RIVALS):
        frames = load_boat_frames(*files) or tint_frames(boat_frames, tint)
        rivals.append(Racer(nm, col, lanes[i], START_DIST, base, skill, frames))
    s.P = P
    s.racers = [P] + rivals
    s.hyac, s.onc, s.waves, s.parts, s.streaks = [], [], [], [], []
    s.next_id = 1
    s.hyac_timer = 3.5
    s.onc_timer = random.uniform(8, 12)
    s.storm_phase = "idle"
    s.storm_timer = random.uniform(13, 18)
    s.storm_t = 0.0
    s.storm_k = 0.0
    s.plan = []
    s.banner = None
    s.flash = 0.0
    s.water_scroll = 0.0
    s.finish_wait = 0.0
    s.hint_t = 10.0
    s.f = 1.0
    s.bump_msg_cd = 0.0
    haat_x = BOW_X - LANDMARKS["haat_start"]["gate_x"] + round(BS * START_DIST)
    finish_x = round(BS * RACE_LEN) + BOW_X - LANDMARKS["haat_finish"]["gate_x"]
    s.finish_world = finish_x
    s.scenery = [[haat_x, "haat_start"], [finish_x, "haat_finish"], [660, "compound"]]
    s.next_scn_x = 1140
    s.scn_idx = 1


def set_banner(text, secs=2.0, color=(255, 255, 255)):
    st.banner = [text, secs, color]


def ranking():
    fin = sorted([b for b in st.racers if b.finish_time is not None], key=lambda b: b.finish_time)
    rest = sorted([b for b in st.racers if b.finish_time is None], key=lambda b: -b.dist)
    return fin + rest


def spawn_splash(x, y, n):
    for _ in range(n):
        st.parts.append([x + random.uniform(-60, 60), y, random.uniform(-2.5, 2.5), random.uniform(-6.5, -1.5),
                         random.uniform(0.6, 1.2), random.uniform(2.5, 5.5)])


def do_capsize(b):
    if b.capsize_t > 0 or b.finish_time is not None:
        return
    b.capsize_t = CAPSIZE_TIME
    b.boost_t = 0.0
    sx = int(b.sx())
    spawn_splash(sx + BOAT_W // 2, int(b.y) + 20, 34)
    if b.is_player:
        play_wave(1.0)                                            # dheu-te nouka ulte gele (age theke baje thakle chalu thake)
    elif -BOAT_W < sx < WIDTH:
        play_wave(0.5)
    if b.is_player:
        st.flash = 1.0
        set_banner("CAPSIZED! Hold on...", 2.6, (255, 120, 100))


def racer_rect(b):
    return pygame.Rect(int(b.sx() + BOAT_W * 0.07), int(b.y) - 14, int(BOAT_W * 0.88), 30)


def lane_free(b, lane, margin=int(BOAT_W * 1.25)):
    for o in st.racers:
        if o is b or o.lane != lane:
            continue
        if abs(o.dist - b.dist) * WS < margin:
            return False
    return True


def notices(b, oid):
    if oid not in b.rolls:
        b.rolls[oid] = random.random() < b.skill
    return b.rolls[oid]


def ai_think(b):
    s = st
    b.follow_cap = None
    if b.capsize_t > 0 or b.finish_time is not None:
        return
    front = b.sx() + BOAT_W
    ahead, agap = None, 1e9
    for o in s.racers:
        if o is b or o.lane != b.lane:
            continue
        gap = (o.dist - b.dist) * WS
        if 0 < gap < BOAT_W * 1.4 and gap < agap:
            ahead, agap = o, gap
    danger = set()
    for o in s.onc:
        if front <= o["x"] <= front + 620 and notices(b, o["id"]):
            danger.add(o["lane"])
    for w in s.waves:
        if front <= w["x"] <= front + 700 and notices(b, w["id"]):
            danger.add(w["lane"])
    for h in s.hyac:
        if front <= h["x"] <= front + 360 and notices(b, h["id"]):
            danger.add(h["lane"])
    blocked = ahead is not None and agap < BOAT_W * 1.2
    if (b.lane in danger or blocked) and b.lane_cd <= 0:
        cands = [l for l in (b.lane - 1, b.lane + 1) if 0 <= l < len(LANES) and l not in danger and lane_free(b, l)]
        if cands:
            b.lane = random.choice(cands)
            b.lane_cd = 0.9
            return
    if blocked:
        b.follow_cap = ahead.speed * 0.98


def make_plan():
    lanes_all = list(range(len(LANES)))
    first = set(random.sample(lanes_all, 1 if random.random() < 0.6 else 2))
    rest = [l for l in lanes_all if l not in first] or lanes_all
    second = set(random.sample(rest, 1))
    if random.random() < 0.35:
        second.add(random.choice(lanes_all))
    while len(second) > 2:
        second.pop()
    return [{"at": 2.8, "lanes": first, "done": False}, {"at": 4.6, "lanes": second, "done": False}]


def update_racer(b, dt, f):
    s = st
    P = s.P
    racing = s.mode in ("racing", "finished", "results")
    b.capsize_t = max(0.0, b.capsize_t - dt)
    b.slow_t = max(0.0, b.slow_t - dt)
    b.boost_t = max(0.0, b.boost_t - dt)
    b.lane_cd = max(0.0, b.lane_cd - dt)
    b.bump_cd = max(0.0, b.bump_cd - dt)

    interval = 0.28 if (b.boost_t > 0 or b.burst_t > 0) else 0.42
    rate = 0.35 if s.mode in ("ready", "countdown") else min(1.6, b.speed / 3.6)   # nouka thamle majhira-o thame
    b.frame_t += dt * rate
    if b.frame_t >= interval:
        b.frame_t = 0.0
        b.frame_idx = 1 - b.frame_idx

    accel = 0.10
    if not racing:
        target = 0.0
    elif b.finish_time is not None:
        target, accel = 0.0, 0.03
    elif b.capsize_t > 0:
        target, accel = 0.0, 0.12
    else:
        if b.is_player:
            rowing = keys["row"]                                  # ENTER dhore thakle nouka chole
            if b.boost_lock and b.stamina >= 25:
                b.boost_lock = False
            boosting = keys["boost"] and rowing and b.stamina > 0 and not b.boost_lock
            if boosting:                                          # SPACE dhore thakle boost (stamina khoroch)
                b.stamina = max(0.0, b.stamina - 30.0 * dt)
                b.boost_t = 0.12
                if b.stamina <= 0:
                    b.boost_lock = True
            target = (b.base + (3.0 if boosting else 0.0)) if rowing else 0.0
            accel = 0.10 if boosting else (0.07 if rowing else 0.03)
        else:
            rhythm = math.sin(s.clock * 0.9 + b.phase) * 0.10
            gap = P.dist - b.dist
            rubber = 0.14 if gap > 1100 else (-0.14 if gap < -1100 else 0.0)
            b.next_burst -= dt
            if b.next_burst <= 0:
                b.burst_t = 1.3
                b.next_burst = random.uniform(7, 13)
            b.burst_t = max(0.0, b.burst_t - dt)
            target = b.base + rhythm + rubber + (0.9 if b.burst_t > 0 else 0.0)
            if b.follow_cap is not None:
                target = min(target, b.follow_cap)
        target *= 1.0 - 0.07 * s.storm_k
        if b.slow_t > 0:
            target *= 0.55
    b.speed += (target - b.speed) * min(1.0, accel * f)
    b.dist += b.speed * f
    b.y += (LANES[b.lane] - b.y) * min(1.0, (0.18 if b.is_player else 0.10) * f)
    if b.is_player and racing and b.finish_time is None:
        if b.boost_t <= 0:
            b.stamina = min(100.0, b.stamina + (16.0 if keys["row"] else 26.0) * dt)
    if racing and b.finish_time is None and b.dist >= RACE_LEN:
        b.finish_time = s.clock


def step(dt):
    s = st
    P = s.P
    f = dt * 60.0
    s.f = f
    racing = s.mode in ("racing", "finished", "results")

    if s.mode == "countdown":
        s.cd -= dt
        if s.cd <= 0:
            s.mode = "racing"
            s.clock = 0.0
            set_banner("GO!", 1.0, (255, 235, 120))
    if racing:
        s.clock += dt
        s.hint_t = max(0.0, s.hint_t - dt)

    for b in s.racers:
        if not b.is_player and racing:
            ai_think(b)
        update_racer(b, dt, f)

    water_px = P.speed * WS * f

    # ---- kochuripana ----
    if s.mode == "racing":
        s.hyac_timer -= dt
        if s.hyac_timer <= 0 and 150 < P.dist < RACE_LEN - 800:
            s.hyac_timer = random.uniform(1.8, 3.4)
            s.hyac.append({"x": float(WIDTH + 60), "lane": random.randint(0, len(LANES) - 1), "id": new_id()})
    for h in s.hyac[:]:
        h["x"] -= water_px
        hr = pygame.Rect(int(h["x"]) + 6, LANES[h["lane"]] - 10, HYACINTH_W - 12, 30)
        hit = False
        for b in s.racers:
            if b.capsize_t <= 0 and racer_rect(b).colliderect(hr):
                b.slow_t = 0.9
                b.boost_t = 0.0
                hit = True
        if hit or h["x"] < -140:
            s.hyac.remove(h)

    # ---- samne-asha nouka ----
    if s.mode == "racing":
        s.onc_timer -= dt
        if s.onc_timer <= 0 and 400 < P.dist < RACE_LEN - 900:
            s.onc_timer = random.uniform(6, 11)
            s.onc.append({"x": float(WIDTH + 140), "lane": random.randint(0, len(LANES) - 1),
                          "v": random.uniform(2.0, 3.2), "img": random.choice(onc_imgs), "id": new_id(), "hit": set()})
    for o in s.onc[:]:
        o["x"] -= water_px + o["v"] * f
        orc = pygame.Rect(int(o["x"]) + 10, LANES[o["lane"]] - 12, o["img"].get_width() - 20, 36)
        for i, b in enumerate(s.racers):
            if i in o["hit"] or b.capsize_t > 0:
                continue
            if racer_rect(b).colliderect(orc):
                o["hit"].add(i)
                b.slow_t = 1.6 if b.is_player else 1.0
                b.boost_t = 0.0
                b.speed *= 0.45
                if b.is_player:
                    set_banner("CRASH! Oncoming boat!", 1.6, (255, 170, 90))
                    s.flash = 0.5
        if o["x"] < -o["img"].get_width() - 60:
            s.onc.remove(o)

    # ---- jhor + boro dheu ----
    sp = s.storm_phase
    if s.mode == "racing":
        if sp == "idle":
            s.storm_timer -= dt
            if s.storm_timer <= 0 and P.dist < RACE_LEN - 3500:
                s.storm_phase = "warn"
                s.storm_t = 0.0
                s.plan = make_plan()
                set_banner("STORM! Big waves coming - switch lane!", 3.0, (255, 150, 130))
        else:
            s.storm_t += dt
            for item in s.plan:
                if not item["done"] and s.storm_t >= item["at"]:
                    item["done"] = True
                    s.storm_phase = "active"
                    for lane in item["lanes"]:
                        s.waves.append({"x": float(WIDTH + 140), "lane": lane, "id": new_id()})
                    play_wave(1.0)                                # wave ashche: sound shuru
            if all(i["done"] for i in s.plan) and s.storm_t > s.plan[-1]["at"] + 3.5:
                s.storm_phase = "idle"
                s.plan = []
                s.storm_timer = random.uniform(14, 22)
    elif s.storm_phase != "idle":
        s.storm_phase = "idle"
        s.plan = []
    target_k = 1.0 if s.storm_phase != "idle" else 0.0
    s.storm_k += max(-0.5 * dt, min(0.5 * dt, target_k - s.storm_k))

    for w in s.waves[:]:
        w["x"] -= water_px + 4.2 * f
        wr = pygame.Rect(int(w["x"] + WAVE_W * 0.10), LANES[w["lane"]] - 28, int(WAVE_W * 0.72), 60)
        for b in s.racers:
            if b.capsize_t <= 0 and b.finish_time is None and racer_rect(b).colliderect(wr):
                do_capsize(b)
        if w["x"] < -WAVE_W - 60:
            s.waves.remove(w)

    # ---- player nouka-r sathe rival-er dhakka ----
    if racing:
        for b in s.racers[1:]:
            if b.bump_cd <= 0 and P.bump_cd <= 0 and b.capsize_t <= 0 and P.capsize_t <= 0 \
                    and abs(b.y - P.y) < 38 and abs(b.sx() - P.sx()) < BOAT_W * 0.95:
                b.bump_cd = P.bump_cd = 1.2
                b.slow_t = max(b.slow_t, 0.7)
                P.slow_t = max(P.slow_t, 0.7)
                set_banner("Bump!", 1.0, (255, 220, 150))

    # ---- finish ----
    if s.mode == "racing" and P.finish_time is not None:
        s.mode = "finished"
        s.finish_wait = 0.0
        place = ranking().index(P) + 1
        set_banner("FINISH!  You came %s" % ("1st", "2nd", "3rd", "4th")[min(place, 4) - 1], 6.0, (255, 235, 120))
    if s.mode == "finished":
        s.finish_wait += dt
        done = all(b.finish_time is not None for b in s.racers)
        if (done and s.finish_wait > 2.0) or s.finish_wait > 10.0:
            s.mode = "results"

    # ---- scenery spawn (par-er bari-ghor) ----
    scroll = BS * P.dist
    limit = round(scroll) + WIDTH + 80
    while s.next_scn_x <= limit and s.next_scn_x < s.finish_world - 520:
        kind = SCENERY_SEQUENCE[s.scn_idx % len(SCENERY_SEQUENCE)]
        s.scn_idx += 1
        s.scenery.append([int(s.next_scn_x), kind])
        img = scenery_img(kind)
        s.next_scn_x += (img.get_width() if img else 120) + random.randint(60, 220)
    for item in s.scenery[:]:
        img = scenery_img(item[1])
        if item[0] - round(scroll) < -((img.get_width() if img else 200) + 60):
            s.scenery.remove(item)

    # ---- misc: megh, pakhi, nodir sroto, particle ----
    s.water_scroll += P.speed * 0.6 * f + 2.5 * s.storm_k * f
    for c in clouds:
        c[0] -= (c[2] + P.speed * 0.08 + 1.2 * s.storm_k) * f
        if c[0] < -400:
            c[0] = float(WIDTH + random.randint(40, 140))
            c[1] = float(random.randint(20, max(32, int(HEIGHT * 0.12))))
    s.bird_timer = getattr(s, "bird_timer", 150) - f
    if s.bird_timer <= 0:
        s.bird_timer = random.randint(240, 400)
        sy = random.randint(28, max(40, int(HEIGHT * 0.18)))
        for i in range(random.randint(3, 6)):
            birds.append([float(WIDTH + 30 + i * 28), float(sy + (i % 2) * 14 - 7), random.uniform(0, 6.28), random.uniform(2.2, 3.0)])
    for bd in birds[:]:
        bd[0] -= (bd[3] + P.speed * 0.15) * f
        bd[2] += 0.22 * f
        if bd[0] < -40:
            birds.remove(bd)
    for p in s.parts[:]:
        p[0] += (p[2] - P.speed * WS) * f
        p[1] += p[3] * f
        p[3] += 0.35 * f
        p[4] -= dt
        if p[4] <= 0:
            s.parts.remove(p)
    if s.banner:
        s.banner[1] -= dt
        if s.banner[1] <= 0:
            s.banner = None
    s.flash = max(0.0, s.flash - dt * 1.6)
    update_audio(dt)


# =====================================================================
#  RENDER
# =====================================================================
birds = []
_storm_ov = None
_band_cache = {}


def _band_surf():
    if "b" not in _band_cache:
        sf = pygame.Surface((WIDTH, 76))
        sf.fill((255, 70, 50))
        _band_cache["b"] = sf
    return _band_cache["b"]


def _flash_surf():
    if "f" not in _band_cache:
        sf = pygame.Surface((WIDTH, HEIGHT))
        sf.fill((255, 255, 255))
        _band_cache["f"] = sf
    return _band_cache["f"]


def draw_racer(b):
    s = st
    sx = round(b.sx())
    if sx > WIDTH + 10 or sx + BOAT_W < -10:
        return
    bob = math.sin(wave_phase * (2.2 if b.boost_t > 0 else 1.4) + b.phase) * 3
    by = round(b.y + bob)
    fr = b.frames[b.frame_idx]
    if b.capsize_t > 0:
        el = CAPSIZE_TIME - b.capsize_t

        def ease(t):
            t = max(0.0, min(1.0, t))
            return t * t * (3 - 2 * t)

        if el < 0.8:
            th = math.pi * ease(el / 0.8)
        elif el < 2.6:
            th = math.pi
        else:
            th = math.pi + math.pi * ease((el - 2.6) / 0.8)
        sy = math.cos(th)
        h = max(3, int(BOAT_H * abs(sy)))
        img = pygame.transform.smoothscale(fr, (BOAT_W, h))
        if sy < 0:
            img = pygame.transform.flip(img, False, True)
        sink = 10 * math.sin(math.pi * min(1.0, el / CAPSIZE_TIME))
        cy = by + HULL_DROP - BOAT_H / 2 + sink
        screen.blit(img, (sx, round(cy - h / 2)))
        for k in range(3):  # foena
            pygame.draw.ellipse(screen, (235, 246, 250), (sx + 20 + k * 68 + int(math.sin(wave_phase + k) * 5), int(by + HULL_DROP - 8 + sink * 0.4), 56, 10), 2)
    else:
        screen.blit(fr, (sx, by + HULL_DROP - BOAT_H))


def draw_hyacinth(h):
    ox, oy = int(h["x"]), LANES[h["lane"]]
    if hyacinth_img:
        screen.blit(hyacinth_img, (ox, oy + 8 - hyacinth_img.get_height()))
    else:
        pygame.draw.ellipse(screen, HYACINTH_GREEN, (ox, oy - 10, HYACINTH_W, 26))


def draw_oncoming(o):
    x = round(o["x"])
    bob = math.sin(wave_phase * 1.2 + o["id"]) * 3
    screen.blit(o["img"], (x, round(LANES[o["lane"]] + HULL_DROP + bob - ONC_HULL.get(id(o["img"]), OB))))


def draw_wave(w):
    img = wave_imgs[int(wave_phase * 1.6) % len(wave_imgs)]
    bob = math.sin(wave_phase * 2 + w["id"]) * 3
    screen.blit(img, (round(w["x"]), round(LANES[w["lane"]] + HULL_DROP + 6 + bob - WAVE_H)))


def draw_waterline(target, kind):
    P = st.P
    x = int(BOW_X + (target - P.dist) * WS)
    if x < -20 or x > WIDTH + 20:
        return
    y0, y1 = river_y + 8, HEIGHT
    if kind == "finish":
        for i, y in enumerate(range(y0, y1, 10)):
            for j in range(2):
                col = (20, 20, 20) if (i + j) % 2 == 0 else (245, 245, 245)
                pygame.draw.rect(screen, col, (x - 8 + j * 8, y, 8, 10))
    else:
        for y in range(y0, y1, 14):
            pygame.draw.line(screen, (250, 250, 250), (x, y), (x, y + 8), 4)
    for i, y in enumerate(range(y0 + 20, y1, 64)):
        pygame.draw.circle(screen, (225, 60, 50) if i % 2 == 0 else (250, 250, 250), (x, y), 7)
        pygame.draw.circle(screen, (60, 40, 30), (x, y), 7, 1)


def ordinal(n):
    return ("1st", "2nd", "3rd", "4th")[max(0, min(3, n - 1))]


def fmt_time(t):
    return "%02d:%04.1f" % (int(t // 60), t % 60)


# =====================================================================
#  START CARD + RESULT CARD
# =====================================================================
def fit_text(text, fnt, max_w):
    """text card-er baire jabe na: boro hole ... diye kete dey."""
    if render_text(text, fnt, (0, 0, 0)).get_width() <= max_w:
        return text
    while text and render_text(text + "...", fnt, (0, 0, 0)).get_width() > max_w:
        text = text[:-1]
    return text + "..."


def draw_text_right(text, fnt, color, right, cy, shadow=False):
    img = render_text(text, fnt, color)
    if shadow:
        screen.blit(render_text(text, fnt, (20, 20, 30)), (right - img.get_width() + 2, cy - img.get_height() // 2 + 2))
    screen.blit(img, (right - img.get_width(), cy - img.get_height() // 2))


def draw_keycap(label, x, cy, min_w=44):
    img = render_text(label, small_font, (30, 34, 44))
    w, h = max(min_w, img.get_width() + 24), 28
    r = pygame.Rect(x, cy - h // 2, w, h)
    pygame.draw.rect(screen, (30, 36, 50), r.move(0, 3), border_radius=7)
    pygame.draw.rect(screen, (238, 240, 244), r, border_radius=7)
    pygame.draw.rect(screen, (150, 160, 180), r, 2, border_radius=7)
    screen.blit(img, img.get_rect(center=r.center))
    return r.right


def draw_warn_icon(cx, cy, r, col):
    pts = [(cx, cy - r), (cx + r, cy + r * 0.8), (cx - r, cy + r * 0.8)]
    pygame.draw.polygon(screen, col, pts)
    pygame.draw.polygon(screen, (255, 255, 255), pts, 2)


def draw_card(rect, alpha=205):
    panel(rect, alpha, (12, 22, 38), 16)
    pygame.draw.rect(screen, (120, 150, 190), rect, 2, border_radius=16)


def draw_start_card():
    CW, CH = 700, 510
    cx0, cy0 = WIDTH // 2 - CW // 2, max(6, (HEIGHT - CH) // 2)
    card = pygame.Rect(cx0, cy0, CW, CH)
    draw_card(card)
    inner = CW - 80                                    # text-er max width (card-er baire jabe na)
    mid = WIDTH // 2
    gold, white, soft = (255, 226, 130), (255, 255, 255), (205, 218, 235)
    line = (90, 115, 150)

    draw_text("NOUKA BAICH", mid_font, gold, (mid, cy0 + 36), center=True)
    draw_text(fit_text("Race from the Haat Bazar Ghat to the Gram Mela!", small_font, inner), small_font, soft, (mid, cy0 + 66), center=True, shadow=False)
    pygame.draw.line(screen, line, (cx0 + 40, cy0 + 86), (cx0 + CW - 40, cy0 + 86), 1)

    # ---- controls ----
    draw_text("CONTROLS", hud_font, gold, (cx0 + 40, cy0 + 98), shadow=False)
    kx, dx = cx0 + 40, cx0 + 230
    rows = [
        (["ENTER"], "Hold to row. Let go and the boat slows down."),
        (["SPACE"], "Hold (while rowing) to boost. Uses the BOOST bar."),
        (["UP", "DOWN"], "Change lane (W / S also work)."),
        (["M"], "Sound on / off."),
    ]
    for i, (caps, desc) in enumerate(rows):
        cy = cy0 + 146 + i * 34
        x = kx
        for c in caps:
            x = draw_keycap(c, x, cy, 72 if len(caps) == 1 else 50) + 8
        draw_text(fit_text(desc, small_font, cx0 + CW - 40 - dx), small_font, white, (dx, cy - 8), shadow=False)

    pygame.draw.line(screen, line, (cx0 + 40, cy0 + 272), (cx0 + CW - 40, cy0 + 272), 1)

    # ---- hazards ----
    draw_text("WATCH OUT", hud_font, gold, (cx0 + 40, cy0 + 284), shadow=False)
    tx = cx0 + 78
    hz = [
        ("lane", "A flashing red lane means a big wave is coming. Switch lane!"),
        ("warn", "Boats come from the front. Change lane to dodge them."),
        ("wave", "A wave flips your boat and costs you about 3 seconds."),
        ("flag", "Cross the finish line first to win!"),
    ]
    for i, (icon, text) in enumerate(hz):
        cy = cy0 + 330 + i * 28
        if icon == "lane":
            pygame.draw.rect(screen, (230, 70, 55), (cx0 + 44, cy - 8, 24, 16), border_radius=4)
        elif icon == "warn":
            draw_warn_icon(cx0 + 56, cy, 10, (255, 176, 40))
        elif icon == "wave":
            pygame.draw.circle(screen, (70, 170, 210), (cx0 + 56, cy), 9)
            pygame.draw.circle(screen, (235, 248, 252), (cx0 + 56, cy - 2), 4)
        else:
            pygame.draw.line(screen, (210, 200, 190), (cx0 + 50, cy + 10), (cx0 + 50, cy - 10), 2)
            pygame.draw.polygon(screen, (0, 140, 90), [(cx0 + 51, cy - 10), (cx0 + 68, cy - 5), (cx0 + 51, cy)])
        draw_text(fit_text(text, small_font, cx0 + CW - 40 - tx), small_font, white, (tx, cy - 8), shadow=False)

    # ---- footer ----
    pygame.draw.line(screen, line, (cx0 + 40, cy0 + 440), (cx0 + CW - 40, cy0 + 440), 1)
    ok = audio.ok and audio.music and audio.wave and audio.start and audio.end
    status = "Sound and images loaded" if ok else audio.status
    draw_text(fit_text(status, small_font, inner), small_font, (160, 215, 170) if ok else (255, 170, 150), (mid, cy0 + 458), center=True, shadow=False)
    if int(pygame.time.get_ticks() / 450) % 2 == 0:
        draw_text("Press ENTER or SPACE to start", hud_font, gold, (mid, cy0 + 484), center=True)


def draw_results_card(order):
    CW, CH = 580, 440
    cx0, cy0 = WIDTH // 2 - CW // 2, max(8, (HEIGHT - CH) // 2)
    card = pygame.Rect(cx0, cy0, CW, CH)
    draw_card(card, 215)
    mid = WIDTH // 2
    gold, white, soft = (255, 226, 130), (255, 255, 255), (170, 188, 212)
    P = st.P

    draw_text("RACE RESULT", mid_font, gold, (mid, cy0 + 40), center=True)
    place = order.index(P) + 1
    if P.finish_time is not None:
        summary = "You finished %s in %s" % (ordinal(place), fmt_time(P.finish_time))
    else:
        summary = "You did not finish"
    draw_text(fit_text(summary, hud_font, CW - 60), hud_font, white, (mid, cy0 + 82), center=True)

    # ---- table ----
    c_pos, c_name, c_time, c_gap = cx0 + 58, cx0 + 100, cx0 + CW - 150, cx0 + CW - 36
    hy = cy0 + 124
    draw_text("POS", small_font, soft, (c_pos - 16, hy - 9), shadow=False)
    draw_text("BOAT", small_font, soft, (c_name, hy - 9), shadow=False)
    draw_text_right("TIME", small_font, soft, c_time, hy)
    draw_text_right("GAP", small_font, soft, c_gap, hy)
    pygame.draw.line(screen, (90, 115, 150), (cx0 + 30, hy + 14), (cx0 + CW - 30, hy + 14), 1)

    medals = [(240, 200, 60), (200, 206, 218), (205, 132, 72), (108, 124, 146)]
    winner_t = order[0].finish_time
    for i, b in enumerate(order):
        cy = cy0 + 172 + i * 54
        if b is P:
            panel((cx0 + 22, cy - 24, CW - 44, 48), 120, (255, 205, 80), 12)
        pygame.draw.circle(screen, medals[min(i, 3)], (c_pos, cy), 16)
        pygame.draw.circle(screen, (40, 44, 56), (c_pos, cy), 16, 2)
        draw_text(str(i + 1), hud_font, (30, 34, 44), (c_pos, cy), center=True, shadow=False)
        pygame.draw.circle(screen, b.color, (c_name + 8, cy), 8)
        name = "You" if b is P else b.name
        draw_text(fit_text(name, hud_font, c_time - 90 - (c_name + 26)), hud_font, white, (c_name + 26, cy - 10), shadow=False)
        if b.finish_time is not None:
            draw_text_right(fmt_time(b.finish_time), hud_font, (255, 240, 170), c_time, cy)
            if i == 0 or winner_t is None:
                gap, gcol = "-", soft
            else:
                gap, gcol = "+%.1fs" % (b.finish_time - winner_t), (255, 190, 170)
        else:
            draw_text_right("--:--", hud_font, soft, c_time, cy)
            gap, gcol = "DNF", (255, 150, 140)
        draw_text_right(gap, hud_font, gcol, c_gap, cy)

    draw_text("Press ENTER, SPACE or R to race again", small_font, gold, (mid, cy0 + CH - 28), center=True, shadow=False)



def render():
    global _storm_ov
    s = st
    P = s.P
    scroll = round(BS * P.dist)

    screen.blit(sky_surf, (0, 0))
    for c in clouds:
        if cloud_img:
            screen.blit(cloud_img, (int(c[0]), int(c[1])))
        else:
            pygame.draw.ellipse(screen, (245, 250, 255), (int(c[0]), int(c[1]), 140, 42))
    for bd in birds:
        draw_bird(int(bd[0]), int(bd[1]), bd[2])

    # nodi
    if water_strip:
        wsw = water_w * 2
        woff = round(s.water_scroll) % wsw
        for tx in range(-woff, WIDTH, wsw):
            screen.blit(water_strip, (tx, water_y))
    else:
        pygame.draw.rect(screen, RIVER_BLUE, (0, river_y, WIDTH, HEIGHT - river_y))

    # jhor-er age-r shotorkota: ghor lane gulo lal hoye jhilik mare
    # par
    if bank_strip:
        strip_w = bank_w * 2
        off = scroll % strip_w
        for tx in range(-off, WIDTH, strip_w):
            screen.blit(bank_strip, (tx, bank_y))
    else:
        pygame.draw.rect(screen, BANK_TOP, (0, river_y - int(HEIGHT * 0.13), WIDTH, int(HEIGHT * 0.13)))
    for item in s.scenery:
        sx = item[0] - scroll
        lm = LANDMARKS.get(item[1])
        if lm:
            if -lm["surf"].get_width() < sx < WIDTH:
                screen.blit(lm["surf"], (sx, lm["y"]))
            continue
        img = SCENERY_ASSETS.get(item[1])
        if img and -img.get_width() < sx < WIDTH:
            screen.blit(img, (sx, ground_y - img.get_height() + SCENERY_OFFSETS.get(item[1], 10)))

    # start / finish line (jole)
    draw_waterline(0.0, "start")
    draw_waterline(RACE_LEN, "finish")

    # nouka, kochuripana, samne-asha nouka, dheu: lane onujayi gotha
    items = []
    for h in s.hyac:
        items.append((LANES[h["lane"]] - 2, draw_hyacinth, h))
    for b in s.racers:
        items.append((b.y, draw_racer, b))
    for o in s.onc:
        items.append((LANES[o["lane"]] + 1, draw_oncoming, o))
    for w in s.waves:
        items.append((LANES[w["lane"]] + 6, draw_wave, w))
    items.sort(key=lambda it: it[0])
    for _, fn, obj in items:
        fn(obj)

    for p in s.parts:
        pygame.draw.circle(screen, (235, 246, 250), (int(p[0]), int(p[1])), max(1, int(p[5] * min(1.0, p[4] * 2))))

    # samne ki ashche sheta dekhate warning
    if s.mode in ("racing",):
        for o in s.onc:
            if WIDTH - 10 <= o["x"] <= WIDTH + 560:
                pulse = 1 + 0.25 * math.sin(s.clock * 12)
                cy = LANES[o["lane"]]
                r = int(18 * pulse)
                pygame.draw.polygon(screen, (255, 176, 40), [(WIDTH - 30, cy - r), (WIDTH - 10, cy + r * 0.7), (WIDTH - 50, cy + r * 0.7)])
                draw_text("!", hud_font, (40, 25, 10), (WIDTH - 30, cy + 3), center=True, shadow=False)

    # jhor: aakash kalo + hawar dag
    if s.storm_k > 0.01:
        if _storm_ov is None:
            _storm_ov = pygame.Surface((WIDTH, HEIGHT))
            _storm_ov.fill((22, 34, 60))
        _storm_ov.set_alpha(int(90 * s.storm_k))
        screen.blit(_storm_ov, (0, 0))
        want = int(38 * s.storm_k)
        while len(s.streaks) < want:
            s.streaks.append([random.uniform(0, WIDTH), random.uniform(10, HEIGHT - 10), random.uniform(60, 130), random.uniform(24, 40)])
        while len(s.streaks) > want:
            s.streaks.pop()
        for k in s.streaks:
            k[0] -= k[3] * s.f
            if k[0] + k[2] < 0:
                k[0] = WIDTH + random.uniform(0, 200)
                k[1] = random.uniform(10, HEIGHT - 10)
            pygame.draw.line(screen, (205, 222, 238), (round(k[0]), round(k[1])), (round(k[0] + k[2]), round(k[1])), 2)
    elif s.streaks:
        s.streaks.clear()

    # jhor-er age-r shotorkota: ghor lane gulo lal hoye jhilik mare
    # par
    if bank_strip:
        strip_w = bank_w * 2
        off = scroll % strip_w
        for tx in range(-off, WIDTH, strip_w):
            screen.blit(bank_strip, (tx, bank_y))
    else:
        pygame.draw.rect(screen, BANK_TOP, (0, river_y - int(HEIGHT * 0.13), WIDTH, int(HEIGHT * 0.13)))
    for item in s.scenery:
        sx = item[0] - scroll
        lm = LANDMARKS.get(item[1])
        if lm:
            if -lm["surf"].get_width() < sx < WIDTH:
                screen.blit(lm["surf"], (sx, lm["y"]))
            continue
        img = SCENERY_ASSETS.get(item[1])
        if img and -img.get_width() < sx < WIDTH:
            screen.blit(img, (sx, ground_y - img.get_height() + SCENERY_OFFSETS.get(item[1], 10)))

    # start / finish line (jole)
    draw_waterline(0.0, "start")
    draw_waterline(RACE_LEN, "finish")

    # nouka, kochuripana, samne-asha nouka, dheu: lane onujayi gotha
    items = []
    for h in s.hyac:
        items.append((LANES[h["lane"]] - 2, draw_hyacinth, h))
    for b in s.racers:
        items.append((b.y, draw_racer, b))
    for o in s.onc:
        items.append((LANES[o["lane"]] + 1, draw_oncoming, o))
    for w in s.waves:
        items.append((LANES[w["lane"]] + 6, draw_wave, w))
    items.sort(key=lambda it: it[0])
    for _, fn, obj in items:
        fn(obj)

    for p in s.parts:
        pygame.draw.circle(screen, (235, 246, 250), (int(p[0]), int(p[1])), max(1, int(p[5] * min(1.0, p[4] * 2))))

    # samne ki ashche sheta dekhate warning
    if s.mode in ("racing",):
        for o in s.onc:
            if WIDTH - 10 <= o["x"] <= WIDTH + 560:
                pulse = 1 + 0.25 * math.sin(s.clock * 12)
                cy = LANES[o["lane"]]
                r = int(18 * pulse)
                pygame.draw.polygon(screen, (255, 176, 40), [(WIDTH - 30, cy - r), (WIDTH - 10, cy + r * 0.7), (WIDTH - 50, cy + r * 0.7)])
                draw_text("!", hud_font, (40, 25, 10), (WIDTH - 30, cy + 3), center=True, shadow=False)

    # jhor: aakash kalo + hawar dag
    if s.storm_k > 0.01:
        if _storm_ov is None or _storm_ov.get_size() != (WIDTH, HEIGHT):
            _storm_ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        _storm_ov.fill((22, 34, 60, int(90 * s.storm_k)))
        want = int(38 * s.storm_k)
        while len(s.streaks) < want:
            s.streaks.append([random.uniform(0, WIDTH), random.uniform(10, HEIGHT - 10), random.uniform(60, 130), random.uniform(24, 40)])
        while len(s.streaks) > want:
            s.streaks.pop()
        for k in s.streaks:
            k[0] -= k[3]
            if k[0] + k[2] < 0:
                k[0] = WIDTH + random.uniform(0, 200)
                k[1] = random.uniform(10, HEIGHT - 10)
            pygame.draw.line(_storm_ov, (240, 248, 255, 150), (int(k[0]), int(k[1])), (int(k[0] + k[2]), int(k[1])), 2)
        screen.blit(_storm_ov, (0, 0))
    elif s.streaks:
        s.streaks.clear()

    # jhor-er age-r shotorkota: porer dheu-er lane gulo lal hoye jhilik mare
    if s.plan:
        pend = set()
        for item in s.plan:
            if not item["done"]:
                pend = item["lanes"]
                break
        if pend:
            a = int(70 + 45 * math.sin(s.clock * 10))
            band = _band_surf()
            band.set_alpha(a)
            for l in pend:
                screen.blit(band, (0, LANES[l] - 38))
                pr = int(18 * (1 + 0.25 * math.sin(s.clock * 12)))
                cy = LANES[l]
                pygame.draw.polygon(screen, (255, 70, 50), [(WIDTH - 30, cy - pr), (WIDTH - 10, cy + pr * 0.7), (WIDTH - 50, cy + pr * 0.7)])
                pygame.draw.polygon(screen, (255, 255, 255), [(WIDTH - 30, cy - pr), (WIDTH - 10, cy + pr * 0.7), (WIDTH - 50, cy + pr * 0.7)], 2)
                draw_text("!", hud_font, (255, 255, 255), (WIDTH - 30, cy + 3), center=True, shadow=False)

    if s.flash > 0:
        fl = _flash_surf()
        fl.set_alpha(int(110 * min(1.0, s.flash)))
        screen.blit(fl, (0, 0))

    # ---------------- HUD ----------------
    order = ranking()
    place = order.index(P) + 1
    t_show = P.finish_time if P.finish_time is not None else (s.clock if s.mode != "ready" and s.mode != "countdown" else 0.0)
    if s.mode not in ("ready", "results"):
        panel((10, 8, 200, 64), 130)
        draw_text("Position  %s / 4" % ordinal(place), hud_font, (255, 255, 255), (22, 14))
        draw_text("Time  " + fmt_time(t_show), hud_font, (255, 235, 150), (22, 42))

        # mini race track + standings (dan dike)
        panel((WIDTH - 300, 8, 290, 128), 130)
        x0, x1, ty = WIDTH - 280, WIDTH - 30, 30
        pygame.draw.line(screen, (230, 230, 230), (x0, ty), (x1, ty), 3)
        pygame.draw.rect(screen, (245, 245, 245), (x0 - 2, ty - 8, 3, 16))
        for i in range(4):
            pygame.draw.rect(screen, (20, 20, 20) if i % 2 == 0 else (245, 245, 245), (x1, ty - 8 + i * 4, 4, 4))
        for b in reversed(s.racers):
            fr = max(0.0, min(1.0, b.dist / RACE_LEN))
            px = int(x0 + (x1 - x0) * fr)
            if b.is_player:
                pygame.draw.circle(screen, (255, 255, 255), (px, ty), 9)
            pygame.draw.circle(screen, b.color, (px, ty), 6 if not b.is_player else 7)
        for i, b in enumerate(order):
            yy = 50 + i * 20
            pygame.draw.circle(screen, b.color, (WIDTH - 280, yy + 8), 5)
            col = (255, 245, 170) if b.is_player else (235, 240, 245)
            draw_text("%d.  %s" % (i + 1, b.name), small_font, col, (WIDTH - 268, yy), shadow=False)
            if b.finish_time is not None:
                draw_text(fmt_time(b.finish_time), small_font, col, (WIDTH - 98, yy), shadow=False)

        # stamina
        panel((10, HEIGHT - 44, 210, 34), 130)
        draw_text("BOOST", small_font, (255, 255, 255), (20, HEIGHT - 35), shadow=False)
        pygame.draw.rect(screen, (50, 60, 70), (92, HEIGHT - 33, 118, 12), border_radius=4)
        w = int(118 * P.stamina / 100)
        if w > 0:
            pygame.draw.rect(screen, (255, 190, 50) if P.stamina >= 22 else (200, 90, 70), (92, HEIGHT - 33, w, 12), border_radius=4)

    if s.hint_t > 0 and s.mode == "racing":
        draw_text("HOLD ENTER: row   |   SPACE: boost   |   UP/DOWN: lane   |   M: sound", small_font, (255, 255, 255), (WIDTH // 2, HEIGHT - 20), center=True)

    if s.mode == "racing" and not keys["row"] and P.capsize_t <= 0 and P.finish_time is None and P.speed < 3.0:
        if int(pygame.time.get_ticks() / 350) % 2 == 0:
            panel((WIDTH // 2 - 190, HEIGHT - 92, 380, 46), 160)
            draw_text("HOLD  ENTER  TO  ROW!", mid_font, (255, 235, 120), (WIDTH // 2, HEIGHT - 69), center=True)

    if s.banner:
        text, secs, col = s.banner
        img = mid_font.render(text, True, col)
        bx = int(WIDTH * 0.45)
        panel((bx - img.get_width() // 2 - 18, 80, img.get_width() + 36, 52), 150)
        draw_text(text, mid_font, col, (bx, 106), center=True)

    # ---------------- overlays ----------------
    if s.mode == "ready":
        draw_start_card()
    elif s.mode == "countdown":
        n = int(math.ceil(s.cd))
        draw_text(str(max(1, n)), big_font, (255, 245, 200), (WIDTH // 2, 220), center=True)
    elif s.mode == "results":
        draw_results_card(order)

    if SHOW_FPS[0]:
        draw_text("FPS %d" % clock.get_fps(), small_font, (255, 255, 120), (WIDTH - 90, HEIGHT - 24))
    pygame.display.flip()


# =====================================================================
#  FULLSCREEN
# =====================================================================
def toggle_fullscreen():
    global is_fullscreen
    is_fullscreen = not is_fullscreen
    try:
        pygame.display.toggle_fullscreen()
    except pygame.error:
        pass


def change_lane(P, d):
    nl = P.lane + d
    if not 0 <= nl < len(LANES) or P.capsize_t > 0:
        return
    if st.mode in ("ready", "countdown"):          # start-er age lane bodlale oi lane-er nouka-r sathe jaiga bodol
        for o in st.racers:
            if o is not P and o.lane == nl:
                o.lane = P.lane
                break
    elif st.mode != "racing":
        return
    P.lane = nl


# =====================================================================
#  MAIN LOOP
# =====================================================================
wave_phase = 0.0
clouds = [[120.0, 32.0, 0.35], [620.0, 58.0, 0.25]]



async def main():
    global wave_phase
    new_race()
    running = True
    while running:
        dt = min(clock.tick(0 if IS_WEB else 120) / 1000.0, 0.05)     # browser paced (requestAnimationFrame), tai delay nai
        wave_phase += 0.08 * dt * 60

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                P = st.P
                k = event.key
                if k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    if st.mode == "ready":
                        st.mode = "countdown"
                        st.cd = 3.0
                    elif st.mode == "results":
                        new_race()
                        continue
                    if k == pygame.K_SPACE:
                        keys["boost"] = True
                    else:
                        keys["row"] = True
                elif k == pygame.K_F11:
                    toggle_fullscreen()
                elif k == pygame.K_ESCAPE and is_fullscreen:
                    toggle_fullscreen()
                elif k == pygame.K_r:
                    new_race()
                elif k == pygame.K_m:
                    toggle_mute()
                elif k == pygame.K_F3:
                    SHOW_FPS[0] = not SHOW_FPS[0]
                elif k in (pygame.K_UP, pygame.K_w):
                    change_lane(P, -1)
                elif k in (pygame.K_DOWN, pygame.K_s):
                    change_lane(P, 1)
            elif event.type == pygame.KEYUP:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    keys["row"] = False
                elif event.key == pygame.K_SPACE:
                    keys["boost"] = False
            elif event.type == getattr(pygame, "WINDOWFOCUSLOST", -1):
                keys["row"] = keys["boost"] = False               # window theke focus gele chabi chhere dao

        step(dt)
        render()
        await asyncio.sleep(0)      # browser-e frame ferot dite lage (pygbag)
    pygame.quit()


asyncio.run(main())