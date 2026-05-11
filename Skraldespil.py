import pygame
import random
import sys
import math
import json
import os

pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)

W, H = 560, 680
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Affaldssortering")
clock = pygame.time.Clock()

# Farver
BG         = (240, 238, 232)
WHITE      = (255, 255, 255)
BLACK      = (44,  44,  41)
GRAY_L     = (211, 209, 199)
GREEN      = (59,  109, 17)
GREEN_L    = (192, 221, 151)
BLUE       = (24,  95,  165)
BLUE_L     = (181, 212, 244)
AMBER      = (133, 79,  11)
AMBER_L    = (250, 199, 117)
PINK       = (114, 36,  62)
PINK_L     = (244, 192, 209)
DARKGRAY   = (68,  68,  65)
DARKGRAY_L = (211, 209, 199)
RED        = (163, 45,  45)
RED_L      = (247, 193, 193)
TEXT_MUTED = (136, 135, 128)
CREAM      = (252, 250, 243)
GOLD       = (200, 155, 30)
GOLD_L     = (255, 223, 100)
DARK_GREEN = (35,  75,  10)
AMBER_DARK = (90,  50,  5)
RED_DARK   = (100, 20,  20)

# Fonte
try:
    font_title   = pygame.font.SysFont("Georgia,Times New Roman,serif", 42, bold=True)
    font_big     = pygame.font.SysFont("Arial", 28, bold=True)
    font_med     = pygame.font.SysFont("Arial", 18, bold=True)
    font_small   = pygame.font.SysFont("Arial", 14, bold=True)
    font_tiny    = pygame.font.SysFont("Arial", 12)
    font_item    = pygame.font.SysFont("Arial Unicode MS,Segoe UI Emoji,Apple Color Emoji,Arial", 36)
    font_emoji   = pygame.font.SysFont("Segoe UI Emoji,Apple Color Emoji,Noto Color Emoji,Arial", 36)
    font_emoji_sm= pygame.font.SysFont("Segoe UI Emoji,Apple Color Emoji,Noto Color Emoji,Arial", 22)
    font_score   = pygame.font.SysFont("Georgia,Times New Roman,serif", 36, bold=True)
    font_score_sm= pygame.font.SysFont("Georgia,Times New Roman,serif", 22, bold=True)
    font_score_lg= pygame.font.SysFont("Georgia,Times New Roman,serif", 48, bold=True)
except:
    font_title   = pygame.font.Font(None, 48)
    font_big     = pygame.font.Font(None, 34)
    font_med     = pygame.font.Font(None, 22)
    font_small   = pygame.font.Font(None, 17)
    font_tiny    = pygame.font.Font(None, 15)
    font_item    = pygame.font.Font(None, 40)
    font_emoji   = pygame.font.Font(None, 40)
    font_emoji_sm= pygame.font.Font(None, 26)
    font_score   = pygame.font.Font(None, 40)
    font_score_sm= pygame.font.Font(None, 26)
    font_score_lg= pygame.font.Font(None, 56)

# ── Sværhedsgrader ────────────────────────────────────────────────────────────
DIFF_NAMES  = ["Let",    "Mellem",  "Svær"]
DIFF_EMOJIS = ["🟢",     "🟡",      "🔴"]
DIFF_COLORS = [GREEN,    AMBER,     RED]
DIFF_DARKS  = [DARK_GREEN, AMBER_DARK, RED_DARK]
DIFF_LIGHTS = [GREEN_L,  AMBER_L,   RED_L]
DIFF_SPEED  = {
    0: (1.2, 0.18),   # Let:    langsom base, lille stigning
    1: (1.8, 0.28),   # Mellem: medium
    2: (2.8, 0.42),   # Svær:   hurtig base, stor stigning
}

# ── Brugere og highscores ─────────────────────────────────────────────────────
USERS_FILE     = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")
HIGHSCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.json")

def load_users():
    try:
        with open(USERS_FILE, "r") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except:
        return {}

def save_users(users):
    try:
        with open(USERS_FILE, "w") as f:
            json.dump(users, f)
    except:
        pass

def load_all_highscores():
    try:
        with open(HIGHSCORE_FILE, "r") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except:
        return {}

def save_highscore(score, level, difficulty, username):
    all_hs = load_all_highscores()
    key    = str(difficulty)
    if key not in all_hs:
        all_hs[key] = []
    all_hs[key].append({"score": score, "level": level, "user": username})
    all_hs[key].sort(key=lambda x: x["score"], reverse=True)
    all_hs[key] = all_hs[key][:5]
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            json.dump(all_hs, f)
    except:
        pass
    return all_hs

def clear_highscore_file():
    pass   # highscores gemmes nu persistent — slettes ikke ved lukning

# ── Spildata ──────────────────────────────────────────────────────────────────
ALL_BINS = [
    ("Madaffald", GREEN,    GREEN_L,    1),
    ("Papir",     BLUE,     BLUE_L,     1),
    ("Plast",     AMBER,    AMBER_L,    1),
    ("Glas",      PINK,     PINK_L,     2),
    ("Metal",     DARKGRAY, DARKGRAY_L, 3),
    ("Farligt",   RED,      RED_L,      5),
]

LEVEL_BINS = {
    1: [0, 1, 2],
    2: [0, 1, 2, 3],
    3: [0, 1, 2, 3, 4],
    4: [0, 1, 2, 3, 4],
    5: [0, 1, 2, 3, 4, 5],
    6: [0, 1, 2, 3, 4, 5],
}

ALL_ITEMS = [
    ("Bananskræl",     0, "🍌", 1), ("Æbleskrog",      0, "🍎", 1),
    ("Appelsinskal",   0, "🍊", 1), ("Sandwichrester",  0, "🥪", 1),
    ("Rugbrødsskorpe", 0, "🍞", 2), ("Druestilke",      0, "🍇", 2),
    ("Gulerødder",     0, "🥕", 2), ("Jordbær",         0, "🍓", 3),
    ("Pizzarest",      0, "🍕", 3), ("Æggeskal",        0, "🥚", 4),
    ("Tegning",        1, "✏️",  1), ("Skolehæfte",      1, "📓", 1),
    ("Avispapir",      1, "📰", 1), ("Papkasse",         1, "📦", 2),
    ("Gavepapir",      1, "🎁", 2), ("Tegneseriebog",   1, "📚", 2),
    ("Papirspose",     1, "🛍️",  3), ("Pizzaæske",       1, "🍕", 3),
    ("Toiletrulle",    1, "🧻", 3), ("Cornflakes-æske", 1, "🥣", 4),
    ("Juice-kartong",  2, "🧃", 1), ("Plastflaske",     2, "🍶", 1),
    ("Chipspose",      2, "🍿", 2), ("Slikpapir",       2, "🍬", 2),
    ("Yoghurtbæger",   2, "🥛", 2), ("Sutteflaske",     2, "🍼", 3),
    ("Legoklods",      2, "🧱", 3), ("Shampoo-flaske",  2, "🧴", 3),
    ("Vandpistol",     2, "🔫", 4),
    ("Syltetøjsglas",  3, "🫙", 2), ("Glasflaske",      3, "🍾", 2),
    ("Nutella-glas",   3, "🫙", 3), ("Drikkeglas",      3, "🥃", 3),
    ("Krydderi-glas",  3, "🧂", 4),
    ("Sodavandsdåse",  4, "🥤", 3), ("Konservesdåse",   4, "🥫", 3),
    ("Sakse",          4, "✂️",  3), ("Nøgle",           4, "🔑", 4),
    ("Mønt",           4, "🪙", 4),
    ("Batteri",        5, "🔋", 5), ("Elpære",          5, "💡", 5),
    ("Medicin",        5, "💊", 5), ("Termometer",      5, "🌡️", 6),
]

BIN_H = 74
BIN_Y = H - BIN_H - 6
PAD   = 2

# ── Lyd (deaktiveret) ─────────────────────────────────────────────────────────
def play_pling(streak=0): pass
def play_wrong(): pass
def play_level_up(): pass

def play_level_up():
    try:
        for i in range(4):
            pygame.time.set_timer(pygame.USEREVENT + i, (i+1)*130, loops=1)
    except: pass

# ── Hjælpefunktioner ──────────────────────────────────────────────────────────
def get_bin_ids(level):
    return LEVEL_BINS.get(min(level, 6), LEVEL_BINS[6])

def get_layout(level):
    ids = get_bin_ids(level)
    n   = len(ids)
    bw  = (W - PAD * (n + 1)) // n
    layout = []
    for i, bid in enumerate(ids):
        x  = PAD + (bw + PAD) * i
        cx = x + bw // 2
        layout.append({"id": bid, "x": x, "w": bw, "cx": cx,
                        "label": ALL_BINS[bid][0],
                        "color": ALL_BINS[bid][1],
                        "light": ALL_BINS[bid][2]})
    return layout

def get_pool(level):
    ids = get_bin_ids(level)
    return [it for it in ALL_ITEMS if it[1] in ids and it[3] <= level]

def bin_at_x(x, layout):
    return min(layout, key=lambda b: abs(b["cx"] - x))

# ── Tegne-funktioner (spil) ───────────────────────────────────────────────────
def draw_bin(surface, b, active):
    x, bw = b["x"], b["w"]
    color = b["color"] if active else b["light"]
    pts = [(x+6, BIN_Y), (x+bw-6, BIN_Y), (x+bw-2, BIN_Y+BIN_H), (x+2, BIN_Y+BIN_H)]
    pygame.draw.polygon(surface, color, pts)
    pygame.draw.polygon(surface, b["color"], pts, 3 if active else 2)
    if active:
        pygame.draw.line(surface, b["color"], (x, BIN_Y-5), (x+bw, BIN_Y-5), 3)
    fs = 10 if bw < 80 else 12 if bw < 100 else 13
    f  = pygame.font.SysFont("Arial", fs + (2 if active else 0), bold=True)
    lbl = f.render(b["label"], True, WHITE if active else b["color"])
    surface.blit(lbl, (b["cx"] - lbl.get_width()//2, BIN_Y + BIN_H//2 - lbl.get_height()//2))

def draw_item(surface, item_x, item_y, name, emoji):
    try:
        etxt = font_emoji.render(emoji, True, BLACK)
    except:
        etxt = font_item.render(name[0], True, BLACK)
    surface.blit(etxt, (item_x - etxt.get_width()//2, item_y - etxt.get_height()//2))
    ntxt = font_small.render(name, True, BLACK)
    surface.blit(ntxt, (item_x - ntxt.get_width()//2, item_y + 22))

def draw_hud(surface, score, lives, level, difficulty, next_txt, username=None):
    user_lbl = f"  [{username}]" if username else "  [Gæst]"
    hud_txt  = f"Point: {score}   Liv: {'❤' * lives}   Niveau: {level}   {DIFF_EMOJIS[difficulty]}{user_lbl}"
    h = font_med.render(hud_txt, True, BLACK)
    surface.blit(h, (10, 8))
    if next_txt:
        nt = font_small.render(next_txt, True, TEXT_MUTED)
        surface.blit(nt, (W - nt.get_width() - 10, 12))

# ── Fælles banner-tegning ─────────────────────────────────────────────────────
def _draw_banner(surface):
    pygame.draw.rect(surface, GREEN, (0, 0, W, 82))
    pygame.draw.rect(surface, DARK_GREEN, (0, 78, W, 4))
    title = font_title.render("♻  Affaldssortering", True, WHITE)
    surface.blit(title, (W//2 - title.get_width()//2, 12))

def _dot_bg(surface):
    for row in range(0, H, 28):
        for col in range(0, W, 28):
            pygame.draw.circle(surface, GRAY_L, (col, row), 1)

# ── Kategori-info ─────────────────────────────────────────────────────────────
BIN_INFO = [
    ("Madaffald", GREEN,    GREEN_L,   "🍌🍎🥕🍞🥚", "Madrester, skræller, frugt og grøntsager"),
    ("Papir",     BLUE,     BLUE_L,    "📰📦🎁📚🧻", "Aviser, papkasser, bøger og papirposer"),
    ("Plast",     AMBER,    AMBER_L,   "🧃🍶🍿🥛🧴", "Flasker, poser, bægre og emballage"),
    ("Glas",      PINK,     PINK_L,    "🫙🍾🥃🧂",   "Glasflasker, syltetøjsglas og drikkeglas"),
    ("Metal",     DARKGRAY, DARKGRAY_L,"🥤🥫✂️🔑🪙", "Dåser, sakse, nøgler og mønter"),
    ("Farligt",   RED,      RED_L,     "🔋💡💊🌡️",   "Batterier, elpærer, medicin og termometre"),
]

def draw_mini_bin(surface, cx, by, bw, bh, color, light, bob=0):
    x   = cx - bw // 2
    y   = by + bob
    pts = [(x+4, y), (x+bw-4, y), (x+bw, y+bh), (x, y+bh)]
    pygame.draw.polygon(surface, light, pts)
    pygame.draw.polygon(surface, color, pts, 2)

# ── LOGIN / OPRET BRUGER / BETINGELSER ───────────────────────────────────────
TERMS_TEXT = [
    "1. Dine scores gemmes lokalt på denne computer.",
    "2. Dit brugernavn vises på highscore-listen.",
    "3. Du kan til enhver tid slette din profil",
    "   ved at lukke appen og slette users.json.",
    "4. Denne app indsamler ingen personlige data",
    "   udover det brugernavn du selv vælger.",
]

def draw_login(surface, t, mode, username_buf, password_buf,
               active_field, terms_accepted, error_msg, show_terms):
    """
    Tegner login-siden.
    mode: 'login' eller 'register'
    Returnerer en dict med pygame.Rect for alle interaktive elementer.
    """
    surface.fill(CREAM)
    _dot_bg(surface)
    _draw_banner(surface)

    sub_txt = "Log ind for at gemme dine highscores" if mode == "login" else "Opret ny bruger"
    sub = font_small.render(sub_txt, True, GREEN_L)
    surface.blit(sub, (W//2 - sub.get_width()//2, 56))

    cx   = W // 2
    rects = {}

    if show_terms:
        # ── BETINGELSER-OVERLAY ──────────────────────────────────────────────
        box_x, box_y, box_w, box_h = 30, 95, W-60, 460
        pygame.draw.rect(surface, WHITE, (box_x, box_y, box_w, box_h), border_radius=12)
        pygame.draw.rect(surface, BLUE,  (box_x, box_y, box_w, box_h), 3, border_radius=12)

        # Farvet top
        pygame.draw.rect(surface, BLUE,  (box_x, box_y, box_w, 44), border_radius=12)
        pygame.draw.rect(surface, BLUE,  (box_x, box_y+34, box_w, 10))
        hdr = font_med.render("📋  Betingelser", True, WHITE)
        surface.blit(hdr, (cx - hdr.get_width()//2, box_y + 12))

        for i, line in enumerate(TERMS_TEXT):
            lt = font_small.render(line, True, DARKGRAY)
            surface.blit(lt, (box_x + 20, box_y + 58 + i * 28))

        # Accepter-knap
        acc_w, acc_h = 200, 42
        acc_x = cx - acc_w//2
        acc_y = box_y + box_h - acc_h - 16
        pygame.draw.rect(surface, GREEN,      (acc_x, acc_y, acc_w, acc_h), border_radius=11)
        pygame.draw.rect(surface, DARK_GREEN, (acc_x, acc_y, acc_w, acc_h), 3, border_radius=11)
        al = font_med.render("✓  Acceptér", True, WHITE)
        surface.blit(al, (cx - al.get_width()//2, acc_y + acc_h//2 - al.get_height()//2))
        rects["accept"] = pygame.Rect(acc_x, acc_y, acc_w, acc_h)

        # Luk
        cl_w, cl_h = 100, 42
        cl_x = box_x + box_w - cl_w - 12
        pygame.draw.rect(surface, DARKGRAY, (cl_x, acc_y, cl_w, cl_h), border_radius=11)
        cl = font_med.render("Luk", True, WHITE)
        surface.blit(cl, (cl_x + cl_w//2 - cl.get_width()//2, acc_y + cl_h//2 - cl.get_height()//2))
        rects["close_terms"] = pygame.Rect(cl_x, acc_y, cl_w, cl_h)
        return rects

    # ── FORMULAR ─────────────────────────────────────────────────────────────
    form_w = W - 80
    form_x = 40
    y      = 105

    # Mode-skifter (Login / Opret)
    tab_w = form_w // 2 - 4
    for i, (lbl, md) in enumerate([("Log ind", "login"), ("Opret bruger", "register")]):
        tx = form_x + i * (tab_w + 8)
        if mode == md:
            pygame.draw.rect(surface, GREEN,      (tx, y, tab_w, 36), border_radius=9)
            pygame.draw.rect(surface, DARK_GREEN, (tx, y, tab_w, 36), 3, border_radius=9)
            tc = WHITE
        else:
            pygame.draw.rect(surface, GREEN_L,    (tx, y, tab_w, 36), border_radius=9)
            pygame.draw.rect(surface, GREEN,      (tx, y, tab_w, 36), 2, border_radius=9)
            tc = GREEN
        tl = font_small.render(lbl, True, tc)
        surface.blit(tl, (tx + tab_w//2 - tl.get_width()//2, y + 18 - tl.get_height()//2))
        rects[f"tab_{md}"] = pygame.Rect(tx, y, tab_w, 36)
    y += 50

    # Hjælpefunktion: inputfelt
    def draw_field(label, value, field_id, fy, masked=False):
        fl = font_small.render(label, True, DARKGRAY)
        surface.blit(fl, (form_x, fy))
        fy += 20
        fh  = 38
        active = (active_field == field_id)
        bc  = BLUE if active else GRAY_L
        pygame.draw.rect(surface, WHITE, (form_x, fy, form_w, fh), border_radius=8)
        pygame.draw.rect(surface, bc,    (form_x, fy, form_w, fh), 2, border_radius=8)
        display_val = ("•" * len(value)) if masked else value
        cursor = "|" if active and int(t * 0.03) % 2 == 0 else ""
        vt = font_med.render(display_val + cursor, True, BLACK)
        surface.blit(vt, (form_x + 10, fy + fh//2 - vt.get_height()//2))
        rects[field_id] = pygame.Rect(form_x, fy, form_w, fh)
        return fy + fh + 14

    y = draw_field("Brugernavn", username_buf, "username", y)
    y = draw_field("Adgangskode", password_buf, "password", y, masked=True)

    # Betingelser-afkrydsning (kun ved registrering)
    if mode == "register":
        cb_x, cb_y, cb_s = form_x, y, 20
        pygame.draw.rect(surface, WHITE,              (cb_x, cb_y, cb_s, cb_s), border_radius=4)
        pygame.draw.rect(surface, BLUE,               (cb_x, cb_y, cb_s, cb_s), 2, border_radius=4)
        if terms_accepted:
            pygame.draw.line(surface, GREEN, (cb_x+3, cb_y+10), (cb_x+8,  cb_y+16), 3)
            pygame.draw.line(surface, GREEN, (cb_x+8, cb_y+16), (cb_x+17, cb_y+4),  3)
        cl = font_small.render("Jeg accepterer ", True, DARKGRAY)
        surface.blit(cl, (cb_x + cb_s + 8, cb_y + 2))
        link_x = cb_x + cb_s + 8 + cl.get_width()
        lt = font_small.render("betingelserne", True, BLUE)
        surface.blit(lt, (link_x, cb_y + 2))
        pygame.draw.line(surface, BLUE, (link_x, cb_y+16), (link_x+lt.get_width(), cb_y+16), 1)
        rects["terms_check"] = pygame.Rect(cb_x, cb_y, cb_s, cb_s)
        rects["terms_link"]  = pygame.Rect(link_x, cb_y, lt.get_width(), 18)
        y += 34

    # Fejlbesked
    if error_msg:
        em = font_small.render(error_msg, True, RED)
        surface.blit(em, (cx - em.get_width()//2, y))
        y += 24

    # Primær knap
    btn_w, btn_h = form_w, 44
    btn_lbl = "Log ind" if mode == "login" else "Opret konto"
    can_submit = (mode == "login") or terms_accepted
    btn_col  = GREEN      if can_submit else GRAY_L
    btn_dark = DARK_GREEN if can_submit else DARKGRAY
    pygame.draw.rect(surface, btn_col,  (form_x, y, btn_w, btn_h), border_radius=11)
    pygame.draw.rect(surface, btn_dark, (form_x, y, btn_w, btn_h), 3, border_radius=11)
    bl = font_med.render(btn_lbl, True, WHITE)
    surface.blit(bl, (cx - bl.get_width()//2, y + btn_h//2 - bl.get_height()//2))
    rects["submit"] = pygame.Rect(form_x, y, btn_w, btn_h)
    y += btn_h + 30

    # Spil uden konto-link
    skip_lbl = font_small.render("Fortsæt uden konto  →", True, TEXT_MUTED)
    skip_x   = cx - skip_lbl.get_width()//2
    surface.blit(skip_lbl, (skip_x, y))
    pygame.draw.line(surface, TEXT_MUTED, (skip_x, y+17), (skip_x+skip_lbl.get_width(), y+17), 1)
    rects["skip"] = pygame.Rect(skip_x, y, skip_lbl.get_width(), 20)

    return rects


def draw_menu(surface, t, is_gameover=False, last_score=0, last_level=1,
              new_best=False, last_difficulty=1):
    surface.fill(CREAM)
    _dot_bg(surface)
    _draw_banner(surface)

    sub = font_small.render("Sortér affaldet i den rigtige spand!", True, GREEN_L)
    surface.blit(sub, (W//2 - sub.get_width()//2, 56))

    y = 92

    # Gameover-boks
    if is_gameover:
        dcol = DIFF_COLORS[last_difficulty]
        ddark = DIFF_DARKS[last_difficulty]
        pygame.draw.rect(surface, WHITE, (55, y+4, W-110, 78), border_radius=12)
        pygame.draw.rect(surface, RED if not new_best else GOLD, (55, y+4, W-110, 78), 3, border_radius=12)
        if new_best:
            t1 = font_med.render("🏆 Ny rekord!", True, GOLD)
        else:
            t1 = font_med.render("Spillet er slut!", True, RED)
        surface.blit(t1, (W//2 - t1.get_width()//2, y+10))
        sc = font_score.render(f"{last_score} point", True, GOLD if new_best else BLACK)
        surface.blit(sc, (W//2 - sc.get_width()//2, y+32))
        lv = font_tiny.render(
            f"{DIFF_EMOJIS[last_difficulty]} {DIFF_NAMES[last_difficulty]}  ·  Nåede niveau {last_level}",
            True, TEXT_MUTED)
        surface.blit(lv, (W//2 - lv.get_width()//2, y+66))
        y += 90

    # Sorteringskategorier
    sec = font_med.render("Sorteringskategorier", True, DARKGRAY)
    surface.blit(sec, (W//2 - sec.get_width()//2, y+2))
    y += 26

    CARD_W = (W - 44) // 3
    CARD_H = 108
    GAP    = 6
    for i, (name, color, light, emojis_str, desc) in enumerate(BIN_INFO):
        col    = i % 3
        row    = i // 3
        cx_c   = 14 + col * (CARD_W + GAP)
        cy_c   = y  + row * (CARD_H + GAP)
        pygame.draw.rect(surface, light,  (cx_c, cy_c, CARD_W, CARD_H), border_radius=9)
        pygame.draw.rect(surface, color,  (cx_c, cy_c, CARD_W, CARD_H), 2, border_radius=9)
        pygame.draw.rect(surface, color,  (cx_c, cy_c, CARD_W, 26), border_radius=9)
        pygame.draw.rect(surface, color,  (cx_c, cy_c+16, CARD_W, 10))
        fn  = pygame.font.SysFont("Arial", 12, bold=True)
        lbl = fn.render(name, True, WHITE)
        surface.blit(lbl, (cx_c + CARD_W//2 - lbl.get_width()//2, cy_c+6))
        bob = math.sin(t * 0.04 + i * 0.9) * 2
        draw_mini_bin(surface, cx_c + CARD_W//2, cy_c+28, 32, 26, color, light, bob)
        try:
            fe   = pygame.font.SysFont("Segoe UI Emoji,Apple Color Emoji,Noto Color Emoji,Arial", 15)
            etxt = fe.render(emojis_str, True, color)
            surface.blit(etxt, (cx_c + CARD_W//2 - etxt.get_width()//2, cy_c+56))
        except: pass
        words = desc.split()
        lines, line = [], ""
        fd = pygame.font.SysFont("Arial", 10)
        for w in words:
            test = (line + " " + w).strip()
            if fd.size(test)[0] <= CARD_W - 8:
                line = test
            else:
                if line: lines.append(line)
                line = w
        if line: lines.append(line)
        for li, ln in enumerate(lines[:2]):
            lt = fd.render(ln, True, DARKGRAY)
            surface.blit(lt, (cx_c + CARD_W//2 - lt.get_width()//2, cy_c+76+li*14))

    y += 2 * (CARD_H + GAP) + 6

    # Controls panel
    ctrl_panel_w = W - 32
    ctrl_panel_h = 52
    ctrl_panel_x = 16
    pygame.draw.rect(surface, WHITE,    (ctrl_panel_x, y, ctrl_panel_w, ctrl_panel_h), border_radius=10)
    pygame.draw.rect(surface, DARKGRAY, (ctrl_panel_x, y, ctrl_panel_w, ctrl_panel_h), 2, border_radius=10)

    ctrl_lbl = font_small.render("Sådan styrer du:", True, DARKGRAY)
    surface.blit(ctrl_lbl, (ctrl_panel_x + 12, y + 6))

    ctrl_items = [("← →", "Bevæg skraldet"), ("↓", "Fald hurtigere"), ("ESC", "Pause / menu")]
    item_w = ctrl_panel_w // len(ctrl_items)
    for i, (key, desc) in enumerate(ctrl_items):
        ix = ctrl_panel_x + i * item_w + item_w // 2

        # Tasteknap
        kb     = font_small.render(key, True, WHITE)
        kb_w   = kb.get_width() + 14
        kb_x   = ix - kb_w // 2
        pygame.draw.rect(surface, DARKGRAY, (kb_x, y + 24, kb_w, 22), border_radius=5)
        surface.blit(kb, (kb_x + 7, y + 26))

        # Beskrivelse
        dt = font_tiny.render(desc, True, TEXT_MUTED)
        # place desc below key badge but clip to panel
        surface.blit(dt, (ix - dt.get_width()//2, y + ctrl_panel_h - 2))

    y += ctrl_panel_h + 14

    # Highscore-knap og luk-knap — allernederst
    bot_btn_h  = 42
    bot_btn_y  = H - bot_btn_h - 8
    hs_btn_w   = int((W - 32) * 0.68)
    quit_btn_w = W - 32 - hs_btn_w - 6

    hs_btn_x  = 16
    pulse_hs  = abs(math.sin(t * 0.05 + 2.0)) * 0.1 + 0.9
    hs_bc     = (int(BLUE[0]*pulse_hs), int(min(255, BLUE[1]*pulse_hs)), int(min(255, BLUE[2]*pulse_hs)))
    pygame.draw.rect(surface, hs_bc,         (hs_btn_x, bot_btn_y, hs_btn_w, bot_btn_h), border_radius=11)
    pygame.draw.rect(surface, (15, 60, 120), (hs_btn_x, bot_btn_y, hs_btn_w, bot_btn_h), 3, border_radius=11)
    hs_lbl = font_med.render("🏅  Se highscores", True, WHITE)
    surface.blit(hs_lbl, (hs_btn_x + hs_btn_w//2 - hs_lbl.get_width()//2,
                           bot_btn_y + bot_btn_h//2 - hs_lbl.get_height()//2))
    hs_btn_rect = pygame.Rect(hs_btn_x, bot_btn_y, hs_btn_w, bot_btn_h)

    quit_btn_x = hs_btn_x + hs_btn_w + 6
    pygame.draw.rect(surface, RED,      (quit_btn_x, bot_btn_y, quit_btn_w, bot_btn_h), border_radius=11)
    pygame.draw.rect(surface, RED_DARK, (quit_btn_x, bot_btn_y, quit_btn_w, bot_btn_h), 3, border_radius=11)
    ql = font_med.render("✕ Luk", True, WHITE)
    surface.blit(ql, (quit_btn_x + quit_btn_w//2 - ql.get_width()//2,
                      bot_btn_y + bot_btn_h//2 - ql.get_height()//2))
    quit_btn_rect = pygame.Rect(quit_btn_x, bot_btn_y, quit_btn_w, bot_btn_h)

    # Sværhedsgrads-knapper — over highscore/luk-knapperne
    dbw  = (W - 32 - 8) // 3
    dbh  = 52
    db_y = bot_btn_y - dbh - 10

    # "Start spil" label over sværhedsknapperne
    start_lbl = font_big.render("▶  Start spil", True, DARK_GREEN)
    surface.blit(start_lbl, (W//2 - start_lbl.get_width()//2, db_y - 32))

    diff_rects = []
    for di in range(3):
        dx    = 16 + di * (dbw + 4)
        pulse = abs(math.sin(t * 0.06 + di * 1.1)) * 0.12 + 0.88
        dcol  = DIFF_COLORS[di]
        bc    = (int(dcol[0]*pulse), int(min(255,dcol[1]*pulse)), int(min(255,dcol[2]*pulse)))
        pygame.draw.rect(surface, bc,             (dx, db_y, dbw, dbh), border_radius=11)
        pygame.draw.rect(surface, DIFF_DARKS[di], (dx, db_y, dbw, dbh), 3, border_radius=11)
        dl = font_small.render(f"{DIFF_EMOJIS[di]} {DIFF_NAMES[di]}", True, WHITE)
        surface.blit(dl, (dx + dbw//2 - dl.get_width()//2, db_y+8))
        spd_txt = ["Langsomt", "Normalt", "Hurtigt"][di]
        ds = font_tiny.render(spd_txt, True, WHITE)
        surface.blit(ds, (dx + dbw//2 - ds.get_width()//2, db_y+30))
        diff_rects.append(pygame.Rect(dx, db_y, dbw, dbh))

    return diff_rects, hs_btn_rect, quit_btn_rect

# ── HIGHSCORE-SKÆRM ───────────────────────────────────────────────────────────
def draw_highscores(surface, all_hs, t, active_tab):
    """Tegner highscore-siden. Returnerer (tab_rects, back_rect)."""
    surface.fill(CREAM)
    _dot_bg(surface)
    _draw_banner(surface)

    sub = font_small.render("Highscores", True, GREEN_L)
    surface.blit(sub, (W//2 - sub.get_width()//2, 56))

    # Faner (en per sværhedsgrad)
    tab_w  = (W - 32) // 3
    tab_h  = 38
    tab_y  = 90
    tab_rects = []
    for di in range(3):
        tx   = 16 + di * (tab_w + 4)
        col  = DIFF_COLORS[di]
        dark = DIFF_DARKS[di]
        light= DIFF_LIGHTS[di]
        if di == active_tab:
            pygame.draw.rect(surface, col,  (tx, tab_y, tab_w, tab_h), border_radius=9)
            pygame.draw.rect(surface, dark, (tx, tab_y, tab_w, tab_h), 3, border_radius=9)
            lbl_col = WHITE
        else:
            pygame.draw.rect(surface, light, (tx, tab_y, tab_w, tab_h), border_radius=9)
            pygame.draw.rect(surface, col,   (tx, tab_y, tab_w, tab_h), 2, border_radius=9)
            lbl_col = col
        lbl = font_small.render(f"{DIFF_EMOJIS[di]} {DIFF_NAMES[di]}", True, lbl_col)
        surface.blit(lbl, (tx + tab_w//2 - lbl.get_width()//2, tab_y + tab_h//2 - lbl.get_height()//2))
        tab_rects.append(pygame.Rect(tx, tab_y, tab_w, tab_h))

    # Panel til scores
    panel_x, panel_y = 30, tab_y + tab_h + 10
    panel_w, panel_h = W - 60, 430
    acol  = DIFF_COLORS[active_tab]
    alight= DIFF_LIGHTS[active_tab]
    pygame.draw.rect(surface, WHITE,  (panel_x, panel_y, panel_w, panel_h), border_radius=12)
    pygame.draw.rect(surface, acol,   (panel_x, panel_y, panel_w, panel_h), 3, border_radius=12)

    # Farvet top-stribe
    pygame.draw.rect(surface, acol,   (panel_x, panel_y, panel_w, 44), border_radius=12)
    pygame.draw.rect(surface, acol,   (panel_x, panel_y+34, panel_w, 10))
    diff_hdr = font_med.render(f"{DIFF_EMOJIS[active_tab]}  {DIFF_NAMES[active_tab]} — Bedste resultater", True, WHITE)
    surface.blit(diff_hdr, (panel_x + panel_w//2 - diff_hdr.get_width()//2, panel_y + 12))

    scores = all_hs.get(str(active_tab), [])
    medals = ["🥇", "🥈", "🥉", "4.", "5."]
    rank_colors = [GOLD, (155,155,155), (160,110,60), DARKGRAY, DARKGRAY]

    if not scores:
        no_txt  = font_med.render("Ingen score endnu!", True, TEXT_MUTED)
        no_txt2 = font_small.render(f"Spil på {DIFF_NAMES[active_tab]} for at sætte en rekord.", True, TEXT_MUTED)
        surface.blit(no_txt,  (panel_x + panel_w//2 - no_txt.get_width()//2,  panel_y + 80))
        surface.blit(no_txt2, (panel_x + panel_w//2 - no_txt2.get_width()//2, panel_y + 120))
    else:
        for i, entry in enumerate(scores[:5]):
            row_y = panel_y + 58 + i * 72
            # Række-baggrund
            row_col = GOLD_L if i == 0 else (alight if i % 2 == 0 else WHITE)
            pygame.draw.rect(surface, row_col, (panel_x+8, row_y, panel_w-16, 62), border_radius=8)
            pygame.draw.rect(surface, acol,    (panel_x+8, row_y, panel_w-16, 62), 1, border_radius=8)

            # Medalje
            try:
                ms = font_emoji_sm.render(medals[i], True, rank_colors[i])
            except:
                ms = font_score_sm.render(medals[i], True, rank_colors[i])
            surface.blit(ms, (panel_x + 22, row_y + 20))

            # Score (stor)
            sc_col = GOLD if i == 0 else (rank_colors[i] if i < 3 else BLACK)
            sc_txt = font_score_lg.render(f"{entry['score']}", True, sc_col)
            surface.blit(sc_txt, (panel_x + 65, row_y + 8))

            # "point" label
            pt_lbl = font_tiny.render("point", True, TEXT_MUTED)
            surface.blit(pt_lbl, (panel_x + 65 + sc_txt.get_width() + 6, row_y + 28))

            # Niveau + bruger
            lv_txt = font_small.render(
                f"Niveau {entry.get('level','?')}  ·  {entry.get('user','?')}",
                True, TEXT_MUTED)
            surface.blit(lv_txt, (panel_x + 65, row_y + 44))

    # Tilbage-knap
    back_w, back_h = 160, 40
    back_x = W//2 - back_w//2
    back_y = H - 52
    pulse  = abs(math.sin(t * 0.05)) * 0.1 + 0.9
    bc     = (int(DARKGRAY[0]*pulse), int(DARKGRAY[1]*pulse), int(DARKGRAY[2]*pulse))
    pygame.draw.rect(surface, bc,       (back_x, back_y, back_w, back_h), border_radius=12)
    pygame.draw.rect(surface, BLACK,    (back_x, back_y, back_w, back_h), 2, border_radius=12)
    bl = font_med.render("← Tilbage", True, WHITE)
    surface.blit(bl, (back_x + back_w//2 - bl.get_width()//2, back_y + back_h//2 - bl.get_height()//2))
    back_rect = pygame.Rect(back_x, back_y, back_w, back_h)

    return tab_rects, back_rect

# ── Partikler ─────────────────────────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, color, good):
        self.x, self.y = float(x), float(y)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 5.5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - 1
        self.life  = 50
        self.color = color
        self.good  = good
    def update(self):
        self.x += self.vx; self.y += self.vy; self.vy += 0.2; self.life -= 1
    def draw(self, surface):
        r = 5 if self.good else 4
        s = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, int(255*self.life/50)), (r, r), r)
        surface.blit(s, (int(self.x)-r, int(self.y)-r))

# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    score      = 0
    lives      = 3
    level      = 1
    items_seen = 0
    streak     = 0
    difficulty = 1
    game_state = "login"     # "login"|"menu"|"playing"|"gameover"|"highscores"
    hs_tab     = 0

    # Login
    login_mode     = "register"
    username_buf   = ""
    password_buf   = ""
    active_field   = "username"
    terms_accepted = False
    login_error    = ""
    show_terms     = False
    current_user   = None

    item_x     = float(W // 2)
    falling    = None
    particles  = []
    feedback   = None
    banner     = None
    msg        = ""
    msg_color  = BLACK
    spawn_delay= 0
    menu_t     = 0

    last_score      = 0
    last_level      = 1
    last_difficulty = 1
    new_best        = False
    all_hs          = load_all_highscores()

    diff_rects    = []
    hs_btn_rect   = pygame.Rect(0, 0, 1, 1)
    quit_btn_rect = pygame.Rect(0, 0, 1, 1)
    tab_rects     = []
    back_rect     = pygame.Rect(0, 0, 1, 1)
    login_rects   = {}

    last_bin_id    = None
    last_bin_count = 0

    def spawn_item():
        nonlocal falling, item_x, last_bin_id, last_bin_count
        pool = get_pool(level)
        if not pool: return
        if last_bin_count >= 3:
            filtered = [it for it in pool if it[1] != last_bin_id]
            if filtered: pool = filtered
        it = random.choice(pool)
        if it[1] == last_bin_id:
            last_bin_count += 1
        else:
            last_bin_id    = it[1]
            last_bin_count = 1
        base_spd, spd_inc = DIFF_SPEED[difficulty]
        item_x  = random.uniform(50, W - 50)
        falling = {"name": it[0], "bin": it[1], "emoji": it[2],
                   "y": -38.0, "spd": base_spd + level * spd_inc}

    def reset():
        nonlocal score, lives, level, items_seen, streak
        nonlocal falling, particles, feedback, banner, msg, msg_color, spawn_delay
        nonlocal last_bin_id, last_bin_count
        score = 0; lives = 3; level = 1; items_seen = 0; streak = 0
        falling = None; particles = []; feedback = None; banner = None
        spawn_delay = 0; last_bin_id = None; last_bin_count = 0
        msg = "Styr skraldet med ← → og ↓"; msg_color = BLACK

    running = True
    while running:
        clock.tick(60)
        menu_t += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                # ── Login-tastatur ───────────────────────────────────────────
                if game_state == "login":
                    if event.key == pygame.K_TAB:
                        active_field = "password" if active_field == "username" else "username"
                    elif event.key == pygame.K_RETURN:
                        # Submit
                        users = load_users()
                        uname = username_buf.strip()
                        pwd   = password_buf.strip()
                        if not uname or not pwd:
                            login_error = "Udfyld begge felter."
                        elif login_mode == "login":
                            if uname in users and users[uname] == pwd:
                                current_user = uname
                                login_error  = ""
                                game_state   = "menu"
                            else:
                                login_error = "Forkert brugernavn eller adgangskode."
                        else:  # register
                            if not terms_accepted:
                                login_error = "Du skal acceptere betingelserne."
                            elif uname in users:
                                login_error = "Brugernavnet er allerede taget."
                            else:
                                users[uname] = pwd
                                save_users(users)
                                current_user = uname
                                login_error  = ""
                                game_state   = "menu"
                    elif event.key == pygame.K_BACKSPACE:
                        if active_field == "username":
                            username_buf = username_buf[:-1]
                        else:
                            password_buf = password_buf[:-1]
                    else:
                        ch = event.unicode
                        if ch and ch.isprintable():
                            if active_field == "username" and len(username_buf) < 20:
                                username_buf += ch
                            elif active_field == "password" and len(password_buf) < 30:
                                password_buf += ch

                if event.key == pygame.K_ESCAPE:
                    if game_state == "playing":
                        if current_user:
                            all_hs = save_highscore(score, level, difficulty, current_user)
                        last_score      = score
                        last_level      = level
                        last_difficulty = difficulty
                        key_str         = str(difficulty)
                        hs_list         = all_hs.get(key_str, [])
                        new_best        = current_user and bool(hs_list) and hs_list[0]["score"] == score and hs_list[0].get("user") == current_user
                        game_state      = "gameover"
                    elif game_state == "highscores":
                        game_state = "menu"
                    elif game_state in ("menu", "gameover"):
                        running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                # ── Login-klik ───────────────────────────────────────────────
                if game_state == "login":
                    if show_terms:
                        if "accept" in login_rects and login_rects["accept"].collidepoint(mx, my):
                            terms_accepted = True
                            show_terms     = False
                        if "close_terms" in login_rects and login_rects["close_terms"].collidepoint(mx, my):
                            show_terms = False
                    else:
                        if "tab_login"    in login_rects and login_rects["tab_login"].collidepoint(mx, my):
                            login_mode  = "login";    login_error = ""
                        if "tab_register" in login_rects and login_rects["tab_register"].collidepoint(mx, my):
                            login_mode  = "register"; login_error = ""
                        if "username"     in login_rects and login_rects["username"].collidepoint(mx, my):
                            active_field = "username"
                        if "password"     in login_rects and login_rects["password"].collidepoint(mx, my):
                            active_field = "password"
                        if "terms_check"  in login_rects and login_rects["terms_check"].collidepoint(mx, my):
                            terms_accepted = not terms_accepted
                        if "terms_link"   in login_rects and login_rects["terms_link"].collidepoint(mx, my):
                            show_terms = True
                        if "submit" in login_rects and login_rects["submit"].collidepoint(mx, my):
                            users = load_users()
                            uname = username_buf.strip()
                            pwd   = password_buf.strip()
                            if not uname or not pwd:
                                login_error = "Udfyld begge felter."
                            elif login_mode == "login":
                                if uname in users and users[uname] == pwd:
                                    current_user = uname; login_error = ""; game_state = "menu"
                                else:
                                    login_error = "Forkert brugernavn eller adgangskode."
                            else:
                                if not terms_accepted:
                                    login_error = "Du skal acceptere betingelserne."
                                elif uname in users:
                                    login_error = "Brugernavnet er allerede taget."
                                else:
                                    users[uname] = pwd
                                    save_users(users)
                                    current_user = uname; login_error = ""; game_state = "menu"
                        if "skip" in login_rects and login_rects["skip"].collidepoint(mx, my):
                            current_user = None
                            game_state   = "menu"

                elif game_state in ("menu", "gameover"):
                    # Sværhedsgrads-knapper → start spil
                    for di, dr in enumerate(diff_rects):
                        if dr.collidepoint(mx, my):
                            difficulty = di
                            reset()
                            game_state = "playing"
                            spawn_item()
                    # Highscore-knap
                    if hs_btn_rect.collidepoint(mx, my):
                        hs_tab     = 0
                        game_state = "highscores"
                    # Luk-knap
                    if quit_btn_rect.collidepoint(mx, my):
                        running = False

                elif game_state == "highscores":
                    # Fane-skift
                    for di, tr in enumerate(tab_rects):
                        if tr.collidepoint(mx, my):
                            hs_tab = di
                    # Tilbage
                    if back_rect.collidepoint(mx, my):
                        game_state = "menu"



        keys = pygame.key.get_pressed()

        # ── LOGIN ────────────────────────────────────────────────────────────
        if game_state == "login":
            login_rects = draw_login(
                screen, menu_t, login_mode,
                username_buf, password_buf,
                active_field, terms_accepted,
                login_error, show_terms,
            )
            pygame.display.flip()
            continue

        # ── MENU / GAMEOVER ──────────────────────────────────────────────────
        if game_state in ("menu", "gameover"):
            diff_rects, hs_btn_rect, quit_btn_rect = draw_menu(
                screen, menu_t,
                is_gameover    = (game_state == "gameover"),
                last_score     = last_score,
                last_level     = last_level,
                new_best       = new_best,
                last_difficulty= last_difficulty,
            )
            pygame.display.flip()
            continue

        # ── HIGHSCORE-SIDE ───────────────────────────────────────────────────
        if game_state == "highscores":
            all_hs = load_all_highscores()
            tab_rects, back_rect = draw_highscores(screen, all_hs, menu_t, hs_tab)
            pygame.display.flip()
            continue

        # ── SPIL ─────────────────────────────────────────────────────────────
        layout = get_layout(level)
        screen.fill(BG)

        if game_state == "playing":
            if falling:
                if keys[pygame.K_LEFT]:  item_x = max(26, item_x - 6)
                if keys[pygame.K_RIGHT]: item_x = min(W-26, item_x + 6)
                spd = falling["spd"] * 4 if keys[pygame.K_DOWN] else falling["spd"]
                falling["y"] += spd

                if falling["y"] >= BIN_Y - 6:
                    hit = bin_at_x(item_x, layout)
                    ok  = hit["id"] == falling["bin"]
                    if ok:
                        score  += 10 + level * 3
                        streak += 1
                        play_pling(streak - 1)
                        for _ in range(16):
                            particles.append(Particle(item_x, BIN_Y, hit["color"], True))
                        st       = f"  {streak}x i træk! 🔥" if streak >= 3 else ""
                        feedback = {"text": "Rigtigt! 🎉" + st, "color": GREEN, "timer": 65}
                        msg      = "Super klaret!"; msg_color = GREEN
                    else:
                        lives  -= 1; streak = 0
                        play_wrong()
                        for _ in range(16):
                            particles.append(Particle(item_x, BIN_Y, RED, False))
                        feedback = {"text": "Forkert! 😬", "color": RED, "timer": 65}
                        msg      = "Forkert skraldespand!"; msg_color = RED

                    items_seen += 1
                    old_level   = level
                    level       = min(1 + items_seen // 8, 6)
                    if level > old_level:
                        play_level_up()
                        if len(get_bin_ids(level)) > len(get_bin_ids(old_level)):
                            nb     = ALL_BINS[get_bin_ids(level)[-1]]
                            banner = {"text": f"Ny kategori: {nb[0]}! 🎊",
                                      "col": nb[1], "timer": 140}

                    falling = None
                    if lives <= 0:
                        if current_user:
                            all_hs = save_highscore(score, level, difficulty, current_user)
                        last_score      = score
                        last_level      = level
                        last_difficulty = difficulty
                        key_str         = str(difficulty)
                        hs_list         = all_hs.get(key_str, [])
                        new_best        = current_user and bool(hs_list) and hs_list[0]["score"] == score and hs_list[0].get("user") == current_user
                        game_state      = "gameover"
                    else:
                        spawn_delay = 50
            else:
                if spawn_delay > 0: spawn_delay -= 1
                else:               spawn_item()

        # Tegn spande
        if falling:
            abin = bin_at_x(item_x, layout)
            for b in layout:
                draw_bin(screen, b, b["id"] == abin["id"])
        else:
            for b in layout:
                draw_bin(screen, b, False)

        if falling:
            draw_item(screen, int(item_x), int(falling["y"]), falling["name"], falling["emoji"])

        for p in particles[:]:
            p.update(); p.draw(screen)
            if p.life <= 0: particles.remove(p)

        next_txt = ""
        next_lv  = min(level + 1, 6)
        if next_lv in LEVEL_BINS:
            needed = next_lv * 8 - items_seen
            if len(get_bin_ids(next_lv)) > len(get_bin_ids(level)) and needed > 0:
                next_txt = f"Ny spand om {needed} pt"
        draw_hud(screen, score, lives, level, difficulty, next_txt, current_user)

        if feedback:
            alpha = min(255, feedback["timer"] * 4)
            fs    = font_big.render(feedback["text"], True, feedback["color"])
            s     = pygame.Surface(fs.get_size(), pygame.SRCALPHA)
            s.fill((0,0,0,0)); s.blit(fs, (0,0)); s.set_alpha(alpha)
            screen.blit(s, (W//2 - fs.get_width()//2, H//2 - 60))
            feedback["timer"] -= 1
            if feedback["timer"] <= 0: feedback = None

        if banner:
            alpha = min(255, banner["timer"] * 3)
            bs    = font_med.render(banner["text"], True, banner["col"])
            s     = pygame.Surface(bs.get_size(), pygame.SRCALPHA)
            s.fill((0,0,0,0)); s.blit(bs, (0,0)); s.set_alpha(alpha)
            screen.blit(s, (W//2 - bs.get_width()//2, 50))
            banner["timer"] -= 1
            if banner["timer"] <= 0: banner = None

        if msg:
            mt = font_med.render(msg, True, msg_color)
            screen.blit(mt, (W//2 - mt.get_width()//2, 34))

        esc_hint = font_tiny.render("ESC = menu", True, TEXT_MUTED)
        screen.blit(esc_hint, (W - esc_hint.get_width() - 6, H - 20))

        pygame.display.flip()

    clear_highscore_file()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()