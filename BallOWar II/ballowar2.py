import pygame
import math
import random
import sys
import os
import json
import subprocess
import time as _time

# ═══════════════════════════════════════════════════════════════
#  PyInstaller bundle path support
# ═══════════════════════════════════════════════════════════════
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
    EXE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    EXE_DIR = BASE_DIR

pygame.init()
pygame.mixer.init()

# ═══════════════════════════════════════════════════════════════
#  DISPLAY
# ═══════════════════════════════════════════════════════════════
_info = pygame.display.Info()
_MONITOR_W, _MONITOR_H = _info.current_w, _info.current_h
WIDTH, HEIGHT = _MONITOR_W, _MONITOR_H
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Top Savaşı II")

FPS = 120
PANEL_WIDTH = 280
ARENA_CX, ARENA_CY = WIDTH // 2, HEIGHT // 2
ARENA_RADIUS = min(WIDTH, HEIGHT) // 2 - 60

# ═══════════════════════════════════════════════════════════════
#  COLORS
# ═══════════════════════════════════════════════════════════════
WHITE       = (255, 255, 255)
BLACK       = (0, 0, 0)
BG          = (10, 10, 22)
PANEL_BG    = (18, 18, 36)
BORDER      = (55, 55, 85)
BTN_CLR     = (30, 95, 200)
BTN_HOV     = (50, 130, 240)
BTN_DIS     = (40, 40, 55)
INPUT_BG    = (28, 28, 48)
INPUT_FOC   = (40, 40, 66)
ARENA_BG    = (6, 6, 16)
ARENA_BORDER_CLR = (0, 200, 255)
NEON_CYAN   = (0, 230, 255)
NEON_PURPLE = (175, 60, 255)
NEON_PINK   = (255, 60, 160)
NEON_GREEN  = (60, 255, 140)
ACCENT_GOLD = (255, 210, 60)
DARK_RED    = (120, 30, 30)

# ═══════════════════════════════════════════════════════════════
#  SOUNDS
# ═══════════════════════════════════════════════════════════════
SOUND_DIR = os.path.join(BASE_DIR, "sounds")

def _load_sound(name, vol=0.15):
    path = os.path.join(SOUND_DIR, name)
    if os.path.exists(path):
        s = pygame.mixer.Sound(path)
        s.set_volume(vol)
        return s
    return None

SND_DIE    = _load_sound("die.wav", 0.18)
SND_HIT    = _load_sound("hit.wav", 0.12)
SND_ATTACK = _load_sound("attack.wav", 0.10)

def play_snd(snd):
    if snd:
        snd.play()

# ═══════════════════════════════════════════════════════════════
#  FONTS
# ═══════════════════════════════════════════════════════════════
_font_cache = {}
def get_font(size):
    if size not in _font_cache:
        try:
            _font_cache[size] = pygame.font.SysFont("Segoe UI", size)
        except Exception:
            _font_cache[size] = pygame.font.Font(None, size)
    return _font_cache[size]

# ═══════════════════════════════════════════════════════════════
#  TYPE DEFINITIONS
# ═══════════════════════════════════════════════════════════════
TYPE_NAMES = [
    "Nişancı", "Balistik", "Makineli", "Tank", "Patlayıcı",
    "Hızlı Tetik", "Zehirli", "Dondurucu", "Vampir", "Klonlayıcı",
    "Koruyucu", "Berserker", "Hayalet", "Sismik", "Avcı",
    "Şifacı", "Yıldırım", "Büyücü", "Kaplan",
    # ── Yeni toplar ──
    "Ruhçu", "Mıknatıs", "Kaleci", "Gölge", "Yankı",
    "Taşıyıcı", "Bumerang", "Plazma", "Meteor", "Parazit",
    "Kanca",
    # ── Yeni toplar v2 ──
    "Sevgililer",    # ── Özel ──
    "Özel",
]

TYPE_DEFS = {
    "Nişancı":    {"color": (255, 220, 80),  "hp": 90,  "radius": 30, "mass": 0.9,
                   "speed": 145, "armed": True,
                   "fire_rate": 2.8, "bullet_speed": 500, "bullet_damage": 30,
                   "fire_type": "single", "impact": "normal", "fire_range": 320, "bullet_radius": 5},
    "Balistik":   {"color": (180, 70, 240),  "hp": 100, "radius": 44, "mass": 1.1,
                   "speed": 135, "armed": True,
                   "fire_rate": 1.5, "bullet_speed": 220, "bullet_damage": 22,
                   "fire_type": "single", "impact": "normal", "fire_range": 350,
                   "homing": True, "bullet_radius": 6},
    "Makineli":   {"color": (255, 165, 50),  "hp": 95,  "radius": 38, "mass": 1.0,
                   "speed": 140, "armed": True,
                   "fire_rate": 1.6, "bullet_speed": 400, "bullet_damage": 2,
                   "fire_type": "burst", "burst_count": 8, "burst_interval": 0.06,
                   "impact": "normal", "fire_range": 270, "bullet_radius": 3},
    "Tank":       {"color": (170, 170, 175), "hp": 150, "radius": 76, "mass": 3.5,
                   "speed": 160, "armed": False,
                   "collision_damage": 12, "knockback": 350},
    "Patlayıcı":  {"color": (240, 65, 65),   "hp": 85,  "radius": 42, "mass": 1.1,
                   "speed": 138, "armed": True,
                   "fire_rate": 2.2, "bullet_speed": 340, "bullet_damage": 22,
                   "fire_type": "single", "impact": "explosive", "explosion_radius": 80,
                   "fire_range": 290, "bullet_radius": 7},
    "Hızlı Tetik":{"color": (100, 210, 255), "hp": 80,  "radius": 28, "mass": 0.8,
                   "speed": 160, "armed": True,
                   "fire_rate": 0.3, "bullet_speed": 450, "bullet_damage": 5,
                   "fire_type": "single", "impact": "normal", "fire_range": 260, "bullet_radius": 3},
    "Zehirli":    {"color": (80, 230, 80),   "hp": 95,  "radius": 40, "mass": 1.0,
                   "speed": 140, "armed": True,
                   "fire_rate": 1.2, "bullet_speed": 380, "bullet_damage": 5,
                   "fire_type": "single", "impact": "poison", "poison_dps": 4,
                   "poison_duration": 2.5, "fire_range": 280, "bullet_radius": 5},
    "Dondurucu":  {"color": (50, 100, 240),  "hp": 95,  "radius": 40, "mass": 1.0,
                   "speed": 138, "armed": True,
                   "fire_rate": 1.3, "bullet_speed": 380, "bullet_damage": 7,
                   "fire_type": "single", "impact": "freeze", "freeze_duration": 1.2,
                   "freeze_fire_rate_mult": 0.5, "freeze_bullet_speed_mult": 0.5,
                   "fire_range": 280, "bullet_radius": 5},
    "Vampir":     {"color": (150, 30, 150),  "hp": 100, "radius": 34, "mass": 0.9,
                   "speed": 175, "armed": False,
                   "collision_damage": 10, "lifesteal_ratio": 0.5},
    "Klonlayıcı": {"color": (255, 150, 190), "hp": 100, "radius": 38, "mass": 1.5,
                   "speed": 135, "armed": False,
                   "collision_damage": 15, "clone_interval": 1.3, "max_clones": 12},
    "Koruyucu":   {"color": (255, 220, 70),  "hp": 110, "radius": 46, "mass": 1.2,
                   "speed": 135, "armed": True,
                   "fire_rate": 2.0, "bullet_speed": 380, "bullet_damage": 8,
                   "fire_type": "single", "impact": "normal", "fire_range": 280,
                   "shield_interval": 3.0, "shield_duration": 1.5, "bullet_radius": 4},
    "Berserker":  {"color": (200, 40, 40),   "hp": 120, "radius": 46, "mass": 1.3,
                   "speed": 150, "armed": False},
    "Hayalet":    {"color": (220, 220, 240), "hp": 85,  "radius": 32, "mass": 0.8,
                   "speed": 155, "armed": True,
                   "fire_rate": 1.2, "bullet_speed": 400, "bullet_damage": 10,
                   "fire_type": "single", "impact": "normal", "fire_range": 280,
                   "invis_interval_min": 2.0, "invis_interval_max": 4.0,
                   "invis_duration": 2.0, "bullet_radius": 4},
    "Sismik":     {"color": (190, 120, 60),  "hp": 110, "radius": 56, "mass": 1.4,
                   "speed": 115, "armed": True,
                   "fire_rate": 2.8, "fire_type": "seismic",
                   "wave_damage": 15, "fire_range": 9999},
    "Avcı":       {"color": (50, 160, 50),   "hp": 90,  "radius": 38, "mass": 1.0,
                   "speed": 150, "armed": True,
                   "fire_rate": 2.2, "bullet_speed": 430, "bullet_damage": 8,
                   "fire_type": "shotgun", "shotgun_count": 5, "shotgun_spread": 8,
                   "impact": "normal", "fire_range": 300, "hunter": True, "bullet_radius": 3},
    "Şifacı":     {"color": (255, 130, 200), "hp": 100, "radius": 40, "mass": 1.0,
                   "speed": 130, "armed": True,
                   "fire_rate": 1.8, "bullet_speed": 360, "bullet_damage": 6,
                   "fire_type": "single", "impact": "normal", "fire_range": 300,
                   "healer": True, "heal_interval": 2.0, "heal_amount": 15,
                   "heal_bullet_speed": 320, "heal_fire_range": 500, "bullet_radius": 4},
    "Yıldırım":   {"color": (120, 200, 255), "hp": 85,  "radius": 34, "mass": 0.9,
                   "speed": 155, "armed": True,
                   "fire_rate": 0.8, "bullet_speed": 500, "bullet_damage": 8,
                   "fire_type": "single", "impact": "normal", "fire_range": 260,
                   "chain": True, "chain_range": 120, "chain_damage": 5, "chain_count": 3, "bullet_radius": 4},
    "Büyücü":     {"color": (200, 80, 255),  "hp": 90,  "radius": 38, "mass": 1.0,
                   "speed": 140, "armed": True,
                   "fire_rate": 1.4, "bullet_speed": 370, "bullet_damage": 6,
                   "fire_type": "single", "impact": "fire_zone", "fire_range": 290,
                   "sorcerer": True, "fire_zone_radius": 60, "fire_zone_dps": 8,
                   "fire_zone_duration": 3.0, "bullet_radius": 6},
    "Kaplan":     {"color": (255, 180, 50),  "hp": 80,  "radius": 40, "mass": 1.1,
                   "speed": 185, "armed": False,
                   "collision_damage": 5, "pounce": True,
                   "pounce_damage_mult": 3.0, "pounce_cooldown": 3.0,
                   "pounce_speed_mult": 10.0},
    # ── YENİ TOPLAR ──
    "Ruhçu":      {"color": (180, 100, 220), "hp": 95,  "radius": 36, "mass": 1.0,
                   "speed": 142, "armed": True,
                   "fire_rate": 1.6, "bullet_speed": 360, "bullet_damage": 0,
                   "fire_type": "single", "impact": "percent_hp",
                   "percent_hp_damage": 50, "percent_hp_kill_threshold": 3,
                   "fire_range": 290, "bullet_radius": 8},
    "Mıknatıs":   {"color": (200, 200, 210), "hp": 120, "radius": 44, "mass": 1.5,
                   "speed": 130, "armed": True,
                   "fire_rate": 2.0, "fire_type": "magnet_pull",
                   "magnet_range": 250, "magnet_strength": 1200, "magnet_damage": 8,
                   "magnet_crush_damage": 25, "magnet_crush_radius": 60,
                   "fire_range": 9999},
    "Kaleci":     {"color": (60, 180, 180),  "hp": 130, "radius": 50, "mass": 1.4,
                   "speed": 110, "armed": True,
                   "fire_rate": 1.8, "bullet_speed": 350, "bullet_damage": 6,
                   "fire_type": "single", "impact": "normal", "fire_range": 250,
                   "reflect_chance": 0.4, "bullet_radius": 4},
    "Gölge":      {"color": (60, 60, 80),    "hp": 75,  "radius": 30, "mass": 0.7,
                   "speed": 170, "armed": True,
                   "fire_rate": 1.0, "bullet_speed": 420, "bullet_damage": 12,
                   "fire_type": "single", "impact": "normal", "fire_range": 300,
                   "shadow_teleport_interval_min": 4.0, "shadow_teleport_interval_max": 6.0,
                   "bullet_radius": 4},
    "Yankı":      {"color": (255, 210, 130), "hp": 90,  "radius": 36, "mass": 1.0,
                   "speed": 145, "armed": True,
                   "fire_rate": 1.4, "bullet_speed": 400, "bullet_damage": 7,
                   "fire_type": "echo", "echo_count": 2, "echo_delay": 0.3,
                   "impact": "normal", "fire_range": 280, "bullet_radius": 4},
    "Taşıyıcı":  {"color": (150, 100, 60),  "hp": 140, "radius": 52, "mass": 2.0,
                   "speed": 105, "armed": False,
                   "collision_damage": 8, "aura_damage": 2, "aura_range": 80, "aura_slow": 0.7},
    "Bumerang":   {"color": (230, 130, 50),  "hp": 88,  "radius": 34, "mass": 0.9,
                   "speed": 150, "armed": True,
                   "fire_rate": 2.0, "bullet_speed": 380, "bullet_damage": 10,
                   "fire_type": "boomerang", "boomerang_return": True,
                   "impact": "normal", "fire_range": 300, "bullet_radius": 5},
    "Plazma":     {"color": (0, 255, 180),   "hp": 85,  "radius": 32, "mass": 0.9,
                   "speed": 155, "armed": True,
                   "fire_rate": 1.0, "bullet_speed": 300, "bullet_damage": 4,
                   "fire_type": "beam", "beam_duration": 0.5, "beam_dps": 25,
                   "beam_range": 220, "fire_range": 220},
    "Meteor":     {"color": (255, 80, 0),    "hp": 100, "radius": 42, "mass": 1.2,
                   "speed": 130, "armed": True,
                   "fire_rate": 3.5, "fire_type": "meteor",
                   "meteor_damage": 35, "meteor_radius": 70, "fire_range": 400, "bullet_radius": 10},
    "Parazit":    {"color": (160, 200, 50),  "hp": 80,  "radius": 30, "mass": 0.8,
                   "speed": 165, "armed": True,
                   "fire_rate": 1.5, "bullet_speed": 400, "bullet_damage": 4,
                   "fire_type": "single", "impact": "parasite",
                   "parasite_damage_amp": 1.3, "parasite_duration": 3.0,
                   "fire_range": 280, "bullet_radius": 4},
    "Kanca":      {"color": (180, 140, 100), "hp": 90,  "radius": 36, "mass": 1.0,
                   "speed": 148, "armed": True,
                   "fire_rate": 2.5, "bullet_speed": 500, "bullet_damage": 5,
                   "fire_type": "hook", "hook_pull_speed": 400,
                   "impact": "normal", "fire_range": 320, "bullet_radius": 6},
    "Sevgililer":  {"color": (255, 80, 120), "hp": 100, "radius": 36, "mass": 1.0,
                   "speed": 140, "armed": True,
                   "fire_rate": 1.5, "bullet_speed": 400, "bullet_damage": 7,
                   "fire_type": "single", "impact": "normal", "fire_range": 400,
                   "bullet_radius": 4, "lover": True,
                   "lover_back_hp": 80, "lover_back_radius": 28,
                   "lover_heal_amount": 5, "lover_heal_interval": 1.5,
                   "lover_back_color": (255, 160, 200), "lover_back_speed": 140},
    "Özel":       {"color": (255, 255, 255), "hp": 100, "radius": 36, "mass": 1.0,
                   "speed": 150, "armed": True,
                   "fire_rate": 1.0, "bullet_speed": 400, "bullet_damage": 10,
                   "fire_type": "single", "impact": "normal", "fire_range": 290, "bullet_radius": 4},
}

KLON_DEF = {"color": (255, 175, 205), "hp": 20, "radius": 28, "mass": 0.4,
            "speed": 180, "armed": False, "collision_damage": 8}

# ═══════════════════════════════════════════════════════════════
#  TYPE DESCRIPTIONS
# ═══════════════════════════════════════════════════════════════
TYPE_DESCRIPTIONS = {
    "Nişancı":     "Yüksek mermi hasarı, uzun menzil.\nTek atış, yavaş ama güçlü.",
    "Balistik":    "Takipçi mermiler atar.\nMermiler hedefe doğru yön değiştirir.",
    "Makineli":    "Rafal atış yapar (8 mermi).\nHızlı ama düşük hasar.",
    "Tank":        "Silahsız, çok yüksek HP.\nÇarpma hasarı + güçlü itme.",
    "Patlayıcı":   "Patlayıcı mermiler atar.\nGeniş alan hasarı verir.",
    "Hızlı Tetik": "Çok hızlı atış hızı.\nDüşük hasar ama sürekli ateş.",
    "Zehirli":     "Zehirli mermiler atar.\nZaman içinde ek hasar verir.",
    "Dondurucu":   "Dondurucu mermiler atar.\nHedefi yavaşlatır, ateş hızını\nve mermi hızını %50 düşürür.",
    "Vampir":      "Silahsız, çarpma ile savaşır.\nVerdiği hasarın yarısı kadar HP kazanır.",
    "Klonlayıcı":  "Klon toplar üretir.\nÖlünce tüm toplara 10 hasar verir.",
    "Koruyucu":    "Periyodik kalkan aktifleştirir.\nKalkan sırasında hasar almaz.",
    "Berserker":   "Silahsız, HP düştükçe güçlenir.\nDüşük HP = Yüksek hız ve hasar.",
    "Hayalet":     "2-4 sn aralıkla görünmez olur.\nGörünmezken hedef alınamaz.",
    "Sismik":      "Sismik dalga gönderir.\nEtraftaki herkese hasar verir.",
    "Avcı":        "Pompalı tüfek (5 mermi).\nDüşük HP'li hedefleri önceliklendirir.",
    "Şifacı":      "Kendini sürekli iyileştirir.\nTakım modunda dostlara şifa mermisi atar.",
    "Yıldırım":    "Zincir şimşek etkisi.\nMermi isabet edince yakınlara sıçrar.",
    "Büyücü":      "Ateş alanı oluşturur.\nMermi çarptığı yerde sürekli hasar.",
    "Kaplan":      "İlk vuruştan sonra atılma açılır.\nHedefin gideceği yeri hesaplar.\nMermi gibi 10x hızla uçar!",
    # ── YENİ TOPLAR ──
    "Ruhçu":       "Rakibin o anki canının %50'sini alır.\nCan 3'ün altına düşerse öldürür.\nRuhani güçle savaşır.",
    "Mıknatıs":    "Düşmanları güçlü çekimle yakalar.\nYakın düşmanlara artan hasar.\nMerkeze çekilenler ezilir!",
    "Kaleci":      "Gelen mermileri %40 şansla yansıtır.\nYüksek HP, savunmacı oyun tarzı.",
    "Gölge":       "4-6 sn aralıkla rastgele ışınlanır.\nYüksek hasar, düşük HP.",
    "Yankı":       "Ateş ettiğinde 2 ek kopya mermi\ngönderir. Ses dalgası etkisi.",
    "Taşıyıcı":   "Etrafında yavaşlatma aurası taşır.\nAuradaki düşmanlara sürekli hasar.",
    "Bumerang":    "Mermi gidip geri döner.\nHem giderken hem dönerken hasar verir.",
    "Plazma":      "Kısa mesafe enerji ışını atar.\nSürekli hasar veren lazer etkisi.",
    "Meteor":      "Gökyüzünden meteor düşürür.\nÇok yüksek alan hasarı, yavaş atış.",
    "Parazit":     "Vurulan hedef %30 daha fazla\nhasar alır (3 sn). Takım için ideal.",
    "Kanca":       "Kanca fırlatıp düşmanı çeker.\nYakına çekilmiş düşman savunmasız.",
    "Sevgililer":  "İki top birlikte savaşır.\nÖndeki saldırır, arkadaki iyileştirir.\nBiri ölürse diğeri güçlenir!",
    "Özel":        "Tamamen özelleştirilebilir top.\nTüm değerleri ayarlanabilir.",
}

# ═══════════════════════════════════════════════════════════════
#  TEAM COLORS
# ═══════════════════════════════════════════════════════════════
TEAM_COLORS = {
    1: (50, 100, 220),    # Mavi
    2: (220, 50, 50),     # Kırmızı
    3: (220, 150, 30),    # Turuncu
    4: (50, 180, 70),     # Yeşil
}
TEAM_NAMES = {1: "Mavi", 2: "Kırmızı", 3: "Turuncu", 4: "Yeşil"}

# ═══════════════════════════════════════════════════════════════
#  JSON BALANCE SYSTEM
# ═══════════════════════════════════════════════════════════════
def _load_json_overrides(filepath, target_defs, klon_def):
    if not os.path.exists(filepath):
        return
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return
    for type_name, vals in data.items():
        if type_name == "KLON":
            for k, v in vals.items():
                klon_def[k] = tuple(v) if k == "color" and isinstance(v, list) else v
        elif type_name in target_defs:
            for k, v in vals.items():
                target_defs[type_name][k] = tuple(v) if k == "color" and isinstance(v, list) else v

_load_json_overrides(os.path.join(EXE_DIR, "temel.json"), TYPE_DEFS, KLON_DEF)
_load_json_overrides(os.path.join(EXE_DIR, "edit.json"), TYPE_DEFS, KLON_DEF)

# ═══════════════════════════════════════════════════════════════
#  CUSTOM BALL FIELDS
# ═══════════════════════════════════════════════════════════════
CUSTOM_FIELDS = [
    # ── Temel Özellikler ──
    ("hp",                "HP",                    1,     9999,  100),
    ("radius",            "Top Boyutu",            10,    300,    36),
    ("speed",             "Hareket Hızı",          30,    500,   150),
    ("mass",              "Kütle",                 0.1,   8.0,   1.0),
    # ── Mermi Ayarları ──
    ("bullet_damage",     "Mermi Hasarı",          0,     500,   10),
    ("bullet_speed",      "Mermi Hızı",            50,    1200,  400),
    ("bullet_radius",     "Mermi Boyutu",          1,     25,    4),
    ("fire_rate",         "Atış Aralığı(s)",       0.05,  15.0,  1.0),
    ("fire_range",        "Menzil",                30,    1200,  290),
    # ── Rafal Ayarları ──
    ("burst_count",       "Rafal Sayısı",          0,     60,    5),
    ("burst_interval",    "Mermiler Arası(s)",     0.0,   0.5,   0.06),
    # ── Pompalı Ayarları ──
    ("shotgun_count",     "Saçma Sayısı",          0,     30,    5),
    ("shotgun_spread",    "Saçma Açısı(°)",        0,     45,    8),
    # ── Patlama Ayarları ──
    ("explosion_radius",  "Patlama Alanı",         0,     250,   80),
    # ── Zehir Ayarları ──
    ("poison_dps",        "Zehir DPS",             0,     50,    4),
    ("poison_duration",   "Zehir Süresi(s)",       0.0,   10.0,  2.5),
    # ── Dondurma Ayarları ──
    ("freeze_duration",   "Dondurma Süresi(s)",    0.0,   5.0,   1.2),
    # ── Yüzdelik Hasar ──
    ("percent_hp_damage", "Yüzdelik Hasar(%)",     0,     90,    50),
    ("percent_hp_kill_threshold", "Öldürme Eşiği(HP)", 0, 50, 3),
    # ── Parazit Ayarları ──
    ("parasite_damage_amp", "Parazit Hasar Çarpanı", 0.0, 3.0, 1.3),
    ("parasite_duration",   "Parazit Süresi(s)",   0.0,   10.0, 3.0),
    # ── Yakın Mesafe ──
    ("collision_damage",  "Çarpma Hasarı",         0,     100,   0),
    ("knockback",         "İtme Gücü",             0,     800,   0),
    ("lifesteal_ratio",   "Can Çalma",             0.0,   1.0,   0.0),
    # ── Kalkan ──
    ("shield_interval",   "Kalkan Bekleme(s)",     0.0,   20.0,  6.0),
    ("shield_duration",   "Kalkan Süresi(s)",      0.0,   5.0,   1.5),
    # ── Görünmezlik ──
    ("invis_interval_min", "Görünmezlik Min(s)",   0.0,   15.0,  3.0),
    ("invis_interval_max", "Görünmezlik Maks(s)",  0.0,   20.0,  5.0),
    ("invis_duration",    "Görünmezlik Süresi(s)", 0.0,   8.0,   2.0),
    # ── Klon ──
    ("clone_interval",    "Klon Aralığı(s)",       0.0,   10.0,  1.3),
    ("max_clones",        "Maks Klon",             0,     30,    12),
    # ── Şifacı ──
    ("heal_interval",     "İyileştirme Aralığı(s)",0.0,   10.0,  2.0),
    ("heal_amount",       "Şifa Miktarı",          0,     100,   15),
    ("heal_bullet_speed", "Şifa Mermi Hızı",       0,     800,   320),
    ("heal_fire_range",   "Şifa Menzili",          0,     600,   300),
    # ── Zincir Yıldırım ──
    ("chain_range",       "Zincir Menzili",        0,     300,   120),
    ("chain_damage",      "Zincir Hasarı",         0,     50,    5),
    ("chain_count",       "Zincir Sayısı",         0,     8,     3),
    # ── Büyücü Ateş Alanı ──
    ("fire_zone_radius",  "Ateş Alanı Boyutu",     0,     200,   60),
    ("fire_zone_dps",     "Ateş Alanı DPS",        0,     40,    8),
    ("fire_zone_duration","Ateş Alanı Süresi(s)",  0.0,   10.0,  3.0),
    # ── Atılma (Kaplan) ──
    ("pounce_damage_mult","Atılma Hasar Çarpanı",  0.0,   5.0,   2.0),
    ("pounce_cooldown",   "Atılma Bekleme(s)",     0.0,   10.0,  3.0),
    ("pounce_speed_mult", "Atılma Hız Çarpanı",    0.0,   15.0,  3.5),
    # ── Sismik Dalga ──
    ("wave_damage",       "Dalga Hasarı",          0,     80,    15),
    # ── Işın (Plazma) ──
    ("beam_dps",          "Işın DPS",              0,     100,   25),
    ("beam_duration",     "Işın Süresi(s)",        0.0,   3.0,   0.5),
    ("beam_range",        "Işın Menzili",          0,     400,   220),
    # ── Meteor ──
    ("meteor_damage",     "Meteor Hasarı",         0,     150,   35),
    ("meteor_radius",     "Meteor Alanı",          0,     200,   70),
    # ── Kanca ──
    ("hook_pull_speed",   "Kanca Çekme Hızı",      0,     800,   400),
    # ── Mıknatıs ──
    ("magnet_range",      "Çekim Menzili",         0,     500,   250),
    ("magnet_strength",   "Çekim Gücü",            0,     2000,  1200),
    ("magnet_damage",     "Çekim Hasarı",          0,     50,    8),
    ("magnet_crush_damage","Ezme Hasarı",          0,     100,   25),
    ("magnet_crush_radius","Ezme Yarıçapı",        0,     200,   60),
    # ── Yankı ──
    ("echo_count",        "Yankı Kopya Sayısı",    0,     6,     2),
    ("echo_delay",        "Yankı Gecikmesi(s)",    0.0,   2.0,   0.3),
    # ── Bumerang ──
    ("boomerang_return",  "Geri Dönüş",            0,     1,     1),
    # ── Aura (Taşıyıcı) ──
    ("aura_damage",       "Aura Hasarı",           0,     30,    2),
    ("aura_range",        "Aura Menzili",          0,     200,   80),
    ("aura_slow",         "Aura Yavaşlatma",       0.0,   1.0,   0.7),
    # ── Yansıtma (Kaleci) ──
    ("reflect_chance",    "Yansıtma Şansı",        0.0,   1.0,   0.35),
    # ── Gölge Işınlanma ──
    ("shadow_teleport_interval_min", "Işınlanma Min(s)", 0.0, 15.0, 4.0),
    ("shadow_teleport_interval_max", "Işınlanma Maks(s)", 0.0, 20.0, 6.0),
]

CUSTOM_ATTACKS = [
    "Tek (normal)", "Tek (patlayıcı)", "Tek (zehirli)", "Tek (dondurucu)",
    "Tek (yüzdelik)", "Tek (parazit)", "Takipçi", "Rafal", "Pompalı",
    "Sismik", "Bumerang", "Işın", "Meteor", "Kanca",
    "Yankı", "Mıknatıs", "Silahsız",
]

# Attack-type-specific fields: only visible when their attack type is selected
_ATK_SPECIFIC = {
    "burst_count": "Rafal", "burst_interval": "Rafal",
    "shotgun_count": "Pompalı", "shotgun_spread": "Pompalı",
    "explosion_radius": "Tek (patlayıcı)",
    "poison_dps": "Tek (zehirli)", "poison_duration": "Tek (zehirli)",
    "freeze_duration": "Tek (dondurucu)",
    "percent_hp_damage": "Tek (yüzdelik)", "percent_hp_kill_threshold": "Tek (yüzdelik)",
    "parasite_damage_amp": "Tek (parazit)", "parasite_duration": "Tek (parazit)",
    "wave_damage": "Sismik",
    "beam_dps": "Işın", "beam_duration": "Işın", "beam_range": "Işın",
    "meteor_damage": "Meteor", "meteor_radius": "Meteor",
    "hook_pull_speed": "Kanca",
    "magnet_range": "Mıknatıs", "magnet_strength": "Mıknatıs",
    "magnet_damage": "Mıknatıs", "magnet_crush_damage": "Mıknatıs",
    "magnet_crush_radius": "Mıknatıs",
    "echo_count": "Yankı", "echo_delay": "Yankı",
    "boomerang_return": "Bumerang",
}
# Fields only for armed attack types (hidden for Silahsız)
_ARMED_ONLY = {"bullet_damage", "bullet_speed", "bullet_radius", "fire_rate", "fire_range",
               "chain_range", "chain_damage", "chain_count",
               "fire_zone_radius", "fire_zone_dps", "fire_zone_duration",
               "heal_interval", "heal_amount", "heal_bullet_speed", "heal_fire_range"}
# Fields only for Silahsız (hidden for armed types)
_UNARMED_ONLY = {"pounce_damage_mult", "pounce_cooldown", "pounce_speed_mult",
                  "aura_damage", "aura_range", "aura_slow"}

def get_visible_custom_fields(atk):
    """Return list of CUSTOM_FIELDS entries visible for a given attack type."""
    armed = atk != "Silahsız"
    result = []
    for item in CUSTOM_FIELDS:
        key = item[0]
        if key in _ATK_SPECIFIC and _ATK_SPECIFIC[key] != atk:
            continue
        if key in _ARMED_ONLY and not armed:
            continue
        if key in _UNARMED_ONLY and armed:
            continue
        result.append(item)
    return result

# ═══════════════════════════════════════════════════════════════
#  STAT DISPLAY NAMES (for balance editor)
# ═══════════════════════════════════════════════════════════════
STAT_DISPLAY = {
    "hp": "HP", "radius": "Boyut", "mass": "Kütle (%)", "speed": "Hız",
    "armed": "Silahlı", "fire_rate": "Atış Aralığı(s)", "bullet_speed": "Mermi Hızı",
    "bullet_damage": "Mermi Hasarı", "fire_type": "Atış Türü", "impact": "Etki Türü",
    "fire_range": "Menzil", "bullet_radius": "Mermi Boyutu",
    "homing": "Takipçi", "burst_count": "Rafal Sayısı", "burst_interval": "Rafal Arası(s)",
    "explosion_radius": "Patlama Alanı", "poison_dps": "Zehir DPS", "poison_duration": "Zehir Süresi(s)",
    "freeze_duration": "Dondurma Süresi(s)", "freeze_fire_rate_mult": "Don Ateş Yavaşlatma",
    "freeze_bullet_speed_mult": "Don Mermi Yavaşlatma",
    "collision_damage": "Çarpma Hasarı", "knockback": "İtme Gücü",
    "lifesteal_ratio": "Can Çalma (%)", "clone_interval": "Klon Aralığı(s)",
    "max_clones": "Maks Klon", "shield_interval": "Kalkan Aralığı(s)",
    "shield_duration": "Kalkan Süresi(s)", "invis_interval_min": "Görünmezlik Min(s)",
    "invis_interval_max": "Görünmezlik Maks(s)", "invis_duration": "Görünmezlik Süresi(s)",
    "wave_damage": "Dalga Hasarı", "shotgun_count": "Saçma Sayısı",
    "shotgun_spread": "Saçma Açısı", "hunter": "Avcı Modu",
    "healer": "Şifacı", "heal_interval": "İyileştirme Aralığı(s)", "heal_amount": "Şifa Miktarı",
    "heal_bullet_speed": "Şifa Mermi Hızı", "heal_fire_range": "Şifa Menzili",
    "chain": "Zincir", "chain_range": "Zincir Menzili", "chain_damage": "Zincir Hasarı",
    "chain_count": "Zincir Sayısı", "sorcerer": "Büyücü",
    "fire_zone_radius": "Ateş Alanı", "fire_zone_dps": "Ateş DPS",
    "fire_zone_duration": "Ateş Süresi(s)", "pounce": "Atılma",
    "pounce_damage_mult": "Atılma Hasar Çarpanı", "pounce_cooldown": "Atılma Bekleme(s)",
    "pounce_speed_mult": "Atılma Hız Çarpanı",
    "percent_hp_damage": "Yüzdelik Hasar (%)", "percent_hp_kill_threshold": "Öldürme Eşiği(HP)",
    "magnet_range": "Çekim Menzili", "magnet_strength": "Çekim Gücü", "magnet_damage": "Çekim Hasarı",
    "magnet_crush_damage": "Ezme Hasarı", "magnet_crush_radius": "Ezme Yarıçapı",
    "reflect_chance": "Yansıtma Şansı (%)",
    "shadow_teleport_interval_min": "Işınlanma Min(s)", "shadow_teleport_interval_max": "Işınlanma Maks(s)",
    "echo_count": "Yankı Kopya", "echo_delay": "Yankı Gecikmesi(s)",
    "aura_damage": "Aura Hasarı", "aura_range": "Aura Menzili", "aura_slow": "Aura Yavaşlatma (%)",
    "boomerang_return": "Geri Dönüş", "beam_duration": "Işın Süresi(s)",
    "beam_dps": "Işın DPS", "beam_range": "Işın Menzili",
    "meteor_damage": "Meteor Hasarı", "meteor_radius": "Meteor Alanı",
    "parasite_damage_amp": "Parazit Hasar Artışı (%)", "parasite_duration": "Parazit Süresi(s)",
    "hook_pull_speed": "Kanca Çekme Hızı",
    "color": "Renk",
}

def format_stat_value(key, value):
    """Display stat values in a user-friendly way (e.g., mass 1.0 → %100)."""
    if key == "mass":
        return f"%{int(value * 100)}"
    if key in ("lifesteal_ratio", "reflect_chance"):
        return f"%{int(value * 100)}"
    if key in ("aura_slow",):
        return f"%{int(value * 100)}"
    if key in ("freeze_fire_rate_mult", "freeze_bullet_speed_mult"):
        return f"%{int(value * 100)}"
    if key in ("parasite_damage_amp",):
        return f"%{int(value * 100)}"
    if key == "armed":
        return "Evet" if value else "Hayır"
    if key in ("homing", "hunter", "healer", "chain", "sorcerer", "pounce", "boomerang_return"):
        return "Evet" if value else "Hayır"
    if key == "color":
        if isinstance(value, (list, tuple)):
            return f"({value[0]}, {value[1]}, {value[2]})"
        return str(value)
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)

# ═══════════════════════════════════════════════════════════════
#  HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════
def dist(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)

def text_color_for(bg):
    return BLACK if (0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]) > 140 else WHITE

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def draw_text_centered(surf, text, font, color, cx, cy):
    r = font.render(text, True, color)
    surf.blit(r, (cx - r.get_width() // 2, cy - r.get_height() // 2))

def in_arena(x, y, r=0):
    return dist(x, y, ARENA_CX, ARENA_CY) + r <= ARENA_RADIUS

def dim_color(c, factor=0.4):
    return (int(c[0] * factor), int(c[1] * factor), int(c[2] * factor))

def bright_color(c, amount=60):
    return (min(255, c[0] + amount), min(255, c[1] + amount), min(255, c[2] + amount))

def lerp_color(c1, c2, t):
    t = clamp(t, 0, 1)
    return (int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t))

def draw_rounded_rect(surf, color, rect, radius=8, width=0):
    pygame.draw.rect(surf, color, rect, width, border_radius=radius)

def draw_button(surf, x, y, w, h, text, color=BTN_CLR, font_size=16,
                hover_color=BTN_HOV, text_color=WHITE, border_color=None):
    mx, my_pos = pygame.mouse.get_pos()
    rect = pygame.Rect(x, y, w, h)
    hov = rect.collidepoint(mx, my_pos)
    c = hover_color if hov else color
    draw_rounded_rect(surf, c, rect, 8)
    if border_color:
        draw_rounded_rect(surf, border_color, rect, 8, 2)
    draw_text_centered(surf, text, get_font(font_size), text_color, rect.centerx, rect.centery)
    return hov


# ═══════════════════════════════════════════════════════════════
#  PARTICLE SYSTEM
# ═══════════════════════════════════════════════════════════════
class Particle:
    __slots__ = ('x', 'y', 'vx', 'vy', 'color', 'life', 'max_life', 'max_size', 'alive')

    def __init__(self, x, y, color, speed_range=(60, 220), life_range=(0.3, 0.6), size=4):
        a = random.uniform(0, math.pi * 2)
        s = random.uniform(*speed_range)
        self.x, self.y = x, y
        self.vx = math.cos(a) * s
        self.vy = math.sin(a) * s
        self.color = color
        self.life = random.uniform(*life_range)
        self.max_life = self.life
        self.max_size = size
        self.alive = True

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.97
        self.vy *= 0.97
        self.life -= dt
        if self.life <= 0:
            self.alive = False

    def draw(self, surf):
        t = max(0, self.life / self.max_life)
        r = max(1, int(self.max_size * t))
        c = self.color
        bright = (min(255, int(c[0] + (255 - c[0]) * (1 - t) * 0.5)),
                  min(255, int(c[1] + (255 - c[1]) * (1 - t) * 0.5)),
                  min(255, int(c[2] + (255 - c[2]) * (1 - t) * 0.5)))
        pygame.draw.circle(surf, bright, (int(self.x), int(self.y)), r)


def spawn_particles(particles, x, y, color, count=20, speed=(60, 220), life=(0.3, 0.6), size=4):
    for _ in range(count):
        particles.append(Particle(x, y, color, speed, life, size))


class DirectionalParticle(Particle):
    """Particle that moves in a specific direction (for muzzle flash, trails, etc.)."""
    def __init__(self, x, y, angle, color, speed_range=(80, 180), life_range=(0.15, 0.35), size=3):
        spread = random.uniform(-0.3, 0.3)
        a = angle + spread
        s = random.uniform(*speed_range)
        self.x, self.y = x, y
        self.vx = math.cos(a) * s
        self.vy = math.sin(a) * s
        self.color = color
        self.life = random.uniform(*life_range)
        self.max_life = self.life
        self.max_size = size
        self.alive = True


# ═══════════════════════════════════════════════════════════════
#  EXPLOSION RING
# ═══════════════════════════════════════════════════════════════
class ExplosionRing:
    def __init__(self, x, y, max_radius, color=(255, 140, 40)):
        self.x, self.y = x, y
        self.cur = 0
        self.max_r = max_radius
        self.color = color
        self.alive = True

    def update(self, dt):
        self.cur += dt * 400
        if self.cur >= self.max_r:
            self.alive = False

    def draw(self, surf):
        t = max(0, 1 - self.cur / self.max_r)
        w = max(1, int(4 * t))
        if self.cur > 2:
            pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), int(self.cur), w)


# ═══════════════════════════════════════════════════════════════
#  CHAIN BOLT (Lightning visual)
# ═══════════════════════════════════════════════════════════════
class ChainBolt:
    def __init__(self, x1, y1, x2, y2, duration=0.35, color=(120, 200, 255)):
        self.x1, self.y1 = x1, y1
        self.x2, self.y2 = x2, y2
        self.duration = duration
        self.max_duration = duration
        self.alive = True
        self.color = color
        self.segments = self._gen_segments()

    def _gen_segments(self):
        pts = [(self.x1, self.y1)]
        n = random.randint(4, 7)
        for i in range(1, n):
            t = i / n
            mx = self.x1 + (self.x2 - self.x1) * t + random.uniform(-14, 14)
            my = self.y1 + (self.y2 - self.y1) * t + random.uniform(-14, 14)
            pts.append((mx, my))
        pts.append((self.x2, self.y2))
        return pts

    def update(self, dt):
        self.duration -= dt
        if self.duration <= 0:
            self.alive = False

    def draw(self, surf):
        t = max(0, self.duration / self.max_duration)
        w = max(1, int(3 * t))
        glow_c = dim_color(self.color, 0.5)
        for i in range(len(self.segments) - 1):
            p1 = (int(self.segments[i][0]), int(self.segments[i][1]))
            p2 = (int(self.segments[i + 1][0]), int(self.segments[i + 1][1]))
            pygame.draw.line(surf, glow_c, p1, p2, w + 2)
            pygame.draw.line(surf, self.color, p1, p2, w)
        if t > 0.5:
            r = int(8 * t)
            glow = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*self.color, int(110 * t)), (r, r), r)
            surf.blit(glow, (int(self.x2) - r, int(self.y2) - r))


# ═══════════════════════════════════════════════════════════════
#  BEAM (Plazma laser visual)
# ═══════════════════════════════════════════════════════════════
class Beam:
    def __init__(self, owner, target, dps, duration, color=(0, 255, 180)):
        self.owner = owner
        self.target = target
        self.dps = dps
        self.duration = duration
        self.max_duration = duration
        self.color = color
        self.alive = True

    def update(self, dt, particles):
        self.duration -= dt
        if self.duration <= 0 or not self.owner.alive:
            self.alive = False
            return
        if self.target and self.target.alive:
            self.target.take_damage(self.dps * dt)
            if random.random() < 0.25:
                spawn_particles(particles, self.target.x, self.target.y, self.color, 2,
                                (15, 40), (0.08, 0.15), 2)
        else:
            self.alive = False

    def draw(self, surf):
        if not self.owner.alive or not self.target or not self.target.alive:
            return
        t = max(0, self.duration / self.max_duration)
        w = max(2, int(6 * t))
        ox, oy = int(self.owner.x), int(self.owner.y)
        tx, ty = int(self.target.x), int(self.target.y)
        glow_c = dim_color(self.color, 0.4)
        pygame.draw.line(surf, glow_c, (ox, oy), (tx, ty), w + 3)
        pygame.draw.line(surf, self.color, (ox, oy), (tx, ty), w)
        core = bright_color(self.color, 80)
        pygame.draw.line(surf, core, (ox, oy), (tx, ty), max(1, w // 2))


# ═══════════════════════════════════════════════════════════════
#  METEOR STRIKE (visual + delayed AoE)
# ═══════════════════════════════════════════════════════════════
class MeteorStrike:
    def __init__(self, x, y, radius, damage, owner_team, delay=0.6):
        self.x, self.y = x, y
        self.radius = radius
        self.damage = damage
        self.owner_team = owner_team
        self.delay = delay
        self.max_delay = delay
        self.exploded = False
        self.alive = True
        self.ring_timer = 0

    def update(self, dt, balls, particles, explosion_rings):
        self.delay -= dt
        self.ring_timer += dt * 6
        if self.delay <= 0 and not self.exploded:
            self.exploded = True
            explosion_rings.append(ExplosionRing(self.x, self.y, self.radius, (255, 100, 0)))
            spawn_particles(particles, self.x, self.y, (255, 120, 20), 30,
                            (60, 250), (0.3, 0.6), 6)
            play_snd(SND_HIT)
            for b in balls:
                if not b.alive or b.team_id == self.owner_team:
                    continue
                if dist(b.x, b.y, self.x, self.y) <= self.radius + b.radius:
                    b.take_damage(self.damage)
            self.alive = False

    def draw(self, surf):
        if self.exploded:
            return
        t = 1 - max(0, self.delay / self.max_delay)
        # Warning circle
        warning_r = int(self.radius * t)
        if warning_r > 3:
            ws = pygame.Surface((self.radius * 2 + 4, self.radius * 2 + 4), pygame.SRCALPHA)
            alpha = int(40 + 60 * t)
            pygame.draw.circle(ws, (255, 80, 0, alpha),
                               (self.radius + 2, self.radius + 2), warning_r)
            surf.blit(ws, (int(self.x) - self.radius - 2, int(self.y) - self.radius - 2))
        # Pulsing ring
        pulse_r = self.radius + int(math.sin(self.ring_timer) * 5)
        pygame.draw.circle(surf, (255, 120, 0), (int(self.x), int(self.y)), pulse_r, 2)
        # Center crosshair
        cx, cy = int(self.x), int(self.y)
        pygame.draw.line(surf, (255, 160, 0), (cx - 8, cy), (cx + 8, cy), 1)
        pygame.draw.line(surf, (255, 160, 0), (cx, cy - 8), (cx, cy + 8), 1)


# ═══════════════════════════════════════════════════════════════
#  SEISMIC WAVE
# ═══════════════════════════════════════════════════════════════
class SeismicWave:
    def __init__(self, x, y, owner_team, damage=10):
        self.x, self.y = x, y
        self.cur_radius = 0
        self.max_radius = 250
        self.speed = 180
        self.damage = damage
        self.owner_team = owner_team
        self.hit_ids = set()
        self.alive = True
        self.owner_ball = None

    def update(self, dt, balls, particles):
        self.cur_radius += self.speed * dt
        if self.cur_radius >= self.max_radius:
            self.alive = False
            return
        for b in balls:
            if b.team_id == self.owner_team or not b.alive:
                continue
            if id(b) in self.hit_ids:
                continue
            d = dist(b.x, b.y, self.x, self.y)
            if d <= self.cur_radius + b.radius:
                b.take_damage(self.damage)
                self.hit_ids.add(id(b))
                play_snd(SND_HIT)
                spawn_particles(particles, b.x, b.y, (180, 120, 60), 5, (30, 80), (0.15, 0.3), 3)

    def draw(self, surf):
        t = max(0, 1 - self.cur_radius / self.max_radius)
        w = max(1, int(4 * t))
        if self.cur_radius > 2:
            pygame.draw.circle(surf, (180, 120, 60), (int(self.x), int(self.y)),
                               int(self.cur_radius), w)


# ═══════════════════════════════════════════════════════════════
#  FIRE ZONE (Büyücü AoE)
# ═══════════════════════════════════════════════════════════════
class FireZone:
    def __init__(self, x, y, radius, dps, duration, owner_team):
        self.x, self.y = x, y
        self.radius = radius
        self.dps = dps
        self.duration = duration
        self.max_duration = duration
        self.owner_team = owner_team
        self.alive = True
        self.pulse = 0

    def update(self, dt, balls, particles):
        self.duration -= dt
        self.pulse += dt * 4
        if self.duration <= 0:
            self.alive = False
            return
        for b in balls:
            if not b.alive or b.team_id == self.owner_team:
                continue
            d = dist(b.x, b.y, self.x, self.y)
            if d < self.radius + b.radius:
                b.take_damage(self.dps * dt)
                if random.random() < 0.15:
                    spawn_particles(particles, b.x, b.y, (255, 100, 30), 2,
                                    (20, 50), (0.1, 0.2), 2)

    def draw(self, surf):
        t = max(0, self.duration / self.max_duration)
        pulse_r = self.radius + int(math.sin(self.pulse) * 5)
        # Outer glow
        glow_surf = pygame.Surface((pulse_r * 2 + 8, pulse_r * 2 + 8), pygame.SRCALPHA)
        alpha = int(40 * t)
        pygame.draw.circle(glow_surf, (255, 80, 20, alpha),
                           (pulse_r + 4, pulse_r + 4), pulse_r + 4)
        surf.blit(glow_surf, (int(self.x) - pulse_r - 4, int(self.y) - pulse_r - 4))
        # Inner
        zone_surf = pygame.Surface((pulse_r * 2, pulse_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(zone_surf, (255, 120, 30, int(60 * t)), (pulse_r, pulse_r), pulse_r)
        pygame.draw.circle(zone_surf, (255, 60, 10, int(80 * t)),
                           (pulse_r, pulse_r), int(pulse_r * 0.6))
        surf.blit(zone_surf, (int(self.x) - pulse_r, int(self.y) - pulse_r))
        pygame.draw.circle(surf, (255, 140, 40), (int(self.x), int(self.y)), pulse_r, max(1, int(2 * t)))


# ═══════════════════════════════════════════════════════════════
#  MAGNET PULL (Mıknatıs visual)
# ═══════════════════════════════════════════════════════════════
class MagnetPulse:
    def __init__(self, x, y, radius, owner_team, strength, damage,
                 crush_damage=25, crush_radius=60):
        self.x, self.y = x, y
        self.radius = radius
        self.owner_team = owner_team
        self.strength = strength
        self.damage = damage
        self.crush_damage = crush_damage
        self.crush_radius = crush_radius
        self.duration = 1.5
        self.max_duration = 1.5
        self.alive = True
        self.owner_ball = None
        self.crush_hit = set()  # track crush-damaged balls

    def update(self, dt, balls, particles):
        self.duration -= dt
        if self.duration <= 0:
            self.alive = False
            return
        if self.owner_ball and self.owner_ball.alive:
            self.x, self.y = self.owner_ball.x, self.owner_ball.y
        t = 1.0 - (self.duration / self.max_duration)  # 0->1 over lifetime
        for b in balls:
            if not b.alive or b.team_id == self.owner_team:
                continue
            d = dist(b.x, b.y, self.x, self.y)
            if d < self.radius + b.radius and d > 1:
                dx = self.x - b.x
                dy = self.y - b.y
                # Pull escalates over time (ramps up to 2x)
                ramp = 1.0 + t
                pull = self.strength * ramp * dt * (1.0 + 0.8 * (1.0 - d / self.radius)) / max(d, 15)
                b.vx += dx * pull
                b.vy += dy * pull
                # Continuous damage increases as target is closer
                close_mult = 1.0 + 2.0 * max(0, 1.0 - d / (self.radius * 0.5))
                b.take_damage(self.damage * close_mult * dt)
                if random.random() < 0.12:
                    spawn_particles(particles, b.x, b.y, (120, 160, 255), 2,
                                    (15, 40), (0.1, 0.25), 3)
                # Crush damage: burst when enemy is very close to center
                if d < self.crush_radius and b.uid not in self.crush_hit:
                    self.crush_hit.add(b.uid)
                    b.take_damage(self.crush_damage)
                    spawn_particles(particles, b.x, b.y, (200, 200, 255), 20,
                                    (60, 180), (0.2, 0.4), 5)
                    spawn_particles(particles, b.x, b.y, (255, 255, 255), 10,
                                    (30, 80), (0.1, 0.2), 3)

    def draw(self, surf):
        t = max(0, self.duration / self.max_duration)
        r = int(self.radius * t)
        if r > 3:
            ws = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(ws, (140, 160, 255, int(35 * t)), (r + 2, r + 2), r)
            surf.blit(ws, (int(self.x) - r - 2, int(self.y) - r - 2))
            # Inner crush zone indicator
            cr = int(self.crush_radius * t)
            if cr > 2:
                pygame.draw.circle(ws, (200, 200, 255, int(20 * t)), (r + 2, r + 2), cr)
        # Spiral rings effect
        phase = (1.0 - t) * math.pi * 4
        for i in range(3):
            ang = phase + i * math.pi * 2 / 3
            ring_r = int(r * (0.3 + 0.7 * t))
            if ring_r > 2:
                px = int(self.x + math.cos(ang) * ring_r * 0.6)
                py = int(self.y + math.sin(ang) * ring_r * 0.6)
                pygame.draw.circle(surf, (180, 190, 255), (px, py), max(2, int(3 * t)))
        pygame.draw.circle(surf, (200, 210, 255), (int(self.x), int(self.y)), r, max(1, int(2 * t)))


# ═══════════════════════════════════════════════════════════════
#  HOOK (Kanca visual)
# ═══════════════════════════════════════════════════════════════
class HookProjectile:
    def __init__(self, owner, target, speed, damage, color=(180, 140, 100)):
        self.owner = owner
        self.target = target
        self.speed = speed
        self.damage = damage
        self.color = color
        self.alive = True
        self.state = "flying"  # flying -> pulling -> done
        self.x, self.y = owner.x, owner.y
        self.pull_timer = 0
        # Use predict_aim for lead targeting
        self.vx, self.vy = predict_aim(owner.x, owner.y, speed, target)

    def update(self, dt, particles):
        if not self.owner.alive:
            self.alive = False
            return
        if self.state == "flying":
            self.x += self.vx * dt
            self.y += self.vy * dt
            if self.target and self.target.alive:
                d = dist(self.x, self.y, self.target.x, self.target.y)
                if d < self.target.radius + 8:
                    self.target.take_damage(self.damage)
                    self.state = "pulling"
                    self.pull_timer = 0.5
                    play_snd(SND_HIT)
                    spawn_particles(particles, self.target.x, self.target.y, self.color, 6,
                                    (30, 80), (0.1, 0.2), 3)
            else:
                self.alive = False
            # Timeout
            if dist(self.x, self.y, self.owner.x, self.owner.y) > 500:
                self.alive = False
        elif self.state == "pulling":
            self.pull_timer -= dt
            if self.target and self.target.alive:
                dx = self.owner.x - self.target.x
                dy = self.owner.y - self.target.y
                d = math.hypot(dx, dy)
                if d > self.owner.radius + self.target.radius + 5:
                    pull_speed = 500
                    self.target.vx = (dx / d) * pull_speed
                    self.target.vy = (dy / d) * pull_speed
                else:
                    # Deal collision damage when target reaches owner
                    self.target.take_damage(self.damage)
                    spawn_particles(particles, self.target.x, self.target.y,
                                    self.color, 10, (40, 120), (0.15, 0.3), 4)
                    play_snd(SND_HIT)
                    self.alive = False
            if self.pull_timer <= 0:
                self.alive = False

    def draw(self, surf):
        ox, oy = int(self.owner.x), int(self.owner.y)
        if self.state == "flying":
            hx, hy = int(self.x), int(self.y)
        elif self.target and self.target.alive:
            hx, hy = int(self.target.x), int(self.target.y)
        else:
            return
        pygame.draw.line(surf, dim_color(self.color, 0.6), (ox, oy), (hx, hy), 2)
        pygame.draw.line(surf, self.color, (ox, oy), (hx, hy), 1)
        pygame.draw.circle(surf, bright_color(self.color, 40), (hx, hy), 5)


# ═══════════════════════════════════════════════════════════════
#  PREDICTIVE AIM
# ═══════════════════════════════════════════════════════════════
def predict_aim(shooter_x, shooter_y, bullet_speed, target):
    """3-pass iterative predictive aiming with adaptive accuracy.
    Predicts where the target will be when the bullet arrives,
    accounting for target velocity. Accuracy scales with distance
    and bullet speed — faster bullets and closer targets are more accurate."""
    tx, ty = target.x, target.y
    tvx, tvy = target.vx, target.vy
    dx = tx - shooter_x
    dy = ty - shooter_y
    d = math.hypot(dx, dy)
    if d < 1 or bullet_speed < 1:
        return dx, dy
    # 3-pass iterative intercept estimation
    t_est = d / bullet_speed
    pred_x, pred_y = tx, ty
    for _ in range(3):
        pred_x = tx + tvx * t_est
        pred_y = ty + tvy * t_est
        # Clamp prediction inside arena to avoid shooting at walls
        pd = math.hypot(pred_x - ARENA_CX, pred_y - ARENA_CY)
        if pd > ARENA_RADIUS - target.radius:
            if pd > 0:
                pred_x = ARENA_CX + (pred_x - ARENA_CX) / pd * (ARENA_RADIUS - target.radius)
                pred_y = ARENA_CY + (pred_y - ARENA_CY) / pd * (ARENA_RADIUS - target.radius)
        dx2 = pred_x - shooter_x
        dy2 = pred_y - shooter_y
        d2 = math.hypot(dx2, dy2)
        if d2 > 0:
            t_est = d2 / bullet_speed
    # Adaptive inaccuracy: closer + faster bullet = lower spread
    dist_factor = clamp(d / 400.0, 0.3, 1.5)         # far = more spread
    speed_factor = clamp(350.0 / bullet_speed, 0.5, 1.5)  # slow bullet = more spread
    base_spread = 0.03  # ~1.7 degrees base
    spread = base_spread * dist_factor * speed_factor
    inaccuracy = random.gauss(0, spread)
    cos_a = math.cos(inaccuracy)
    sin_a = math.sin(inaccuracy)
    aim_x = pred_x - shooter_x
    aim_y = pred_y - shooter_y
    aim_d = math.hypot(aim_x, aim_y)
    if aim_d < 1:
        aim_d = 1
    ux = aim_x / aim_d
    uy = aim_y / aim_d
    fx = ux * cos_a - uy * sin_a
    fy = ux * sin_a + uy * cos_a
    return fx * bullet_speed, fy * bullet_speed


# ═══════════════════════════════════════════════════════════════
#  BULLET
# ═══════════════════════════════════════════════════════════════
class Bullet:
    def __init__(self, x, y, vx, vy, damage, owner_team, impact="normal",
                 color=(255, 255, 255), homing=False, target=None, extra=None,
                 radius=4, is_boomerang=False, origin_x=0, origin_y=0):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = float(vx), float(vy)
        self.damage = damage
        self.owner_team = owner_team
        self.impact = impact
        self.color = color
        self.homing = homing
        self.target = target
        self.extra = extra or {}
        self.radius = radius
        self.alive = True
        self.age = 0
        self.trail = []
        self.is_boomerang = is_boomerang
        self.boomerang_phase = "out"  # out -> returning
        self.origin_x = origin_x
        self.origin_y = origin_y
        self.boomerang_dist = 0
        self.boomerang_max_dist = 280
        self.hit_ids = set()

    def update(self, dt, balls, particles):
        self.age += dt
        if self.age > 6:
            self.alive = False
            return

        if self.homing and self.target:
            if not self.target.alive:
                self.target = None
            else:
                spd = math.hypot(self.vx, self.vy)
                if spd < 1:
                    spd = 200
                dx = self.target.x - self.x
                dy = self.target.y - self.y
                d = math.hypot(dx, dy)
                if d > 0:
                    desired_vx = (dx / d) * spd
                    desired_vy = (dy / d) * spd
                    self.vx += (desired_vx - self.vx) * 6.0 * dt
                    self.vy += (desired_vy - self.vy) * 6.0 * dt

        # Boomerang logic
        if self.is_boomerang:
            self.boomerang_dist += math.hypot(self.vx * dt, self.vy * dt)
            if self.boomerang_phase == "out" and self.boomerang_dist >= self.boomerang_max_dist:
                self.boomerang_phase = "returning"
                self.hit_ids.clear()
            if self.boomerang_phase == "returning":
                owner = self.extra.get("owner_ball")
                if owner and owner.alive:
                    dx = owner.x - self.x
                    dy = owner.y - self.y
                    d = math.hypot(dx, dy)
                    spd = math.hypot(self.vx, self.vy)
                    if d > owner.radius:
                        self.vx = (dx / d) * spd
                        self.vy = (dy / d) * spd
                    else:
                        self.alive = False
                        return
                else:
                    self.alive = False
                    return

        self.x += self.vx * dt
        self.y += self.vy * dt

        # Trail
        self.trail.append((self.x, self.y))
        if len(self.trail) > 8:
            self.trail.pop(0)

        if random.random() < 0.25:
            particles.append(Particle(self.x, self.y, self.color, (10, 40), (0.08, 0.18), 2))

        # Arena edge collision
        if dist(self.x, self.y, ARENA_CX, ARENA_CY) + self.radius > ARENA_RADIUS:
            self.alive = False
            spawn_particles(particles, self.x, self.y, self.color, 6, (30, 100),
                            (0.15, 0.3), 3)
            play_snd(SND_HIT)

    def draw(self, surf):
        for i, (tx, ty) in enumerate(self.trail):
            t = (i + 1) / max(len(self.trail), 1)
            r = max(1, int(self.radius * t * 0.5))
            faded = dim_color(self.color, 0.3 + 0.4 * t)
            pygame.draw.circle(surf, faded, (int(tx), int(ty)), r)
        ix, iy = int(self.x), int(self.y)
        if self.is_boomerang:
            # Spinning boomerang visual - arc with spin
            spin = self.age * 12  # fast spin
            for k in range(3):
                a = spin + k * (2 * math.pi / 3)
                px = ix + int(math.cos(a) * (self.radius + 3))
                py = iy + int(math.sin(a) * (self.radius + 3))
                pygame.draw.circle(surf, (255, 200, 100), (px, py), max(2, self.radius // 2))
            pygame.draw.circle(surf, self.color, (ix, iy), self.radius)
            # Glow ring
            pygame.draw.circle(surf, bright_color(self.color, 60), (ix, iy), self.radius + 4, 2)
            if self.boomerang_phase == "returning":
                pygame.draw.circle(surf, (255, 255, 150), (ix, iy), self.radius + 6, 1)
        else:
            pygame.draw.circle(surf, self.color, (ix, iy), self.radius)
        # Glow for special bullets
        if self.homing:
            pygame.draw.circle(surf, bright_color(self.color), (ix, iy), self.radius + 2, 1)
        if self.impact == "percent_hp":
            pygame.draw.circle(surf, (220, 150, 255), (ix, iy), self.radius + 3, 1)


# ═══════════════════════════════════════════════════════════════
#  BALL
# ═══════════════════════════════════════════════════════════════
class Ball:
    _next_id = 0
    _angle_counter = 0

    def __init__(self, type_name, hp, team_id, is_clone=False, parent_type=None):
        Ball._next_id += 1
        self.uid = Ball._next_id
        self.team_id = team_id
        self.is_clone = is_clone
        self.parent_type = parent_type or type_name
        self.type_name = type_name
        self.alive = True
        self.parent_uid = None

        if is_clone:
            d = KLON_DEF
            self.display_name = "Klon"
        else:
            d = TYPE_DEFS.get(type_name, TYPE_DEFS["Özel"])
            self.display_name = type_name

        self.color = d["color"]
        self.radius = d["radius"]
        self.mass = d.get("mass", 1.0)
        self.base_speed = d.get("speed", 150)
        self.armed = d.get("armed", False)
        self.hp = float(hp)
        self.max_hp = float(hp)
        self.defs = d

        self.x, self.y = float(ARENA_CX), float(ARENA_CY)
        self.vx, self.vy = 0.0, 0.0

        self.fire_cooldown = random.uniform(0.2, 0.8)
        self.burst_queue = 0
        self.burst_timer = 0
        self.burst_target = None

        # Status effects
        self.poison_timer = 0
        self.poison_dps = 0
        self.freeze_timer = 0
        self.freeze_slow = 0.35
        self.parasite_timer = 0
        self.parasite_amp = 1.0

        # Shield (Koruyucu)
        self.shield_timer = 0
        self.shield_active = False
        self.shield_cd = d.get("shield_interval", 0)

        # Invisibility (Hayalet) - randomized interval
        self.invis_timer = 0
        self.invisible = False
        self.invis_cd = random.uniform(d.get("invis_interval_min", 3.0), d.get("invis_interval_max", 5.0))

        # Clone (Klonlayıcı)
        self.clone_timer = d.get("clone_interval", 0) if not is_clone else 0
        self.can_clone = ((type_name == "Klonlayıcı" or d.get("clone_interval", 0) > 0) and not is_clone)

        # Healer (Şifacı)
        self.heal_timer = d.get("heal_interval", 0) if not is_clone else 0

        # Kaplan pounce - starts inactive until first hit
        self.pounce_target = None
        self.pounce_state = "inactive"  # inactive -> idle -> leaping -> cooldown
        self.pounce_cooldown_timer = 0
        self.pounce_cd = d.get("pounce_cooldown", 3.0)
        self.pounce_damage_mult = d.get("pounce_damage_mult", 2.0)
        self.pounce_activated = False  # becomes True after first hit

        # Shadow teleport (Gölge)
        self.shadow_tp_cd = random.uniform(
            d.get("shadow_teleport_interval_min", 4.0),
            d.get("shadow_teleport_interval_max", 6.0))

        # Beam (Plazma)
        self.beam_target = None

        # Echo delayed shots (Yankı)
        self.echo_queue = []

        # Sevgililer (Lover) pair system
        self.lover_partner = None      # reference to the other ball in the pair
        self.is_lover_back = False     # True if this is the healer back ball
        self.lover_heal_timer = d.get("lover_heal_interval", 1.5)
        self.lover_pair_id = None      # shared id to identify the pair
        self._lover_buff_applied = False  # track if partner-death buff was applied

        # Zamanı (Time) aura
        self.time_aura_pulse = 0

        # Collision internals
        self.collision_cds = {}
        self.death_processed = False
        self.clone_damage_mult = 1.0
        self.kills = 0
        self.total_damage_dealt = 0

        # Evolution
        self.base_radius = d["radius"]
        self.evo_size = 1.0
        self.evo_damage = 1.0
        self.evo_speed = 1.0
        self.evolution_enabled_ref = False

        # Melee chase state: "chase" or "cooldown"
        self.melee_state = "chase"
        self.melee_cooldown_timer = 0.0

        # Tank chase AI
        self.tank_chase_target = None
        self.tank_chase_cd = 0.0

        # Aura animation
        self.aura_pulse = 0

    def give_random_velocity(self):
        Ball._angle_counter += 1
        a = (Ball._angle_counter * 2.399) % (math.pi * 2)
        a += random.uniform(-0.15, 0.15)
        spd = self.base_speed * random.uniform(0.85, 1.0)
        self.vx = math.cos(a) * spd
        self.vy = math.sin(a) * spd

    def find_target(self, balls):
        best = None
        best_val = float("inf")
        is_hunter = self.defs.get("hunter", False)
        for b in balls:
            if b.team_id == self.team_id or not b.alive:
                continue
            if b.invisible:
                continue
            if is_hunter:
                if b.hp < best_val:
                    best_val = b.hp
                    best = b
            else:
                d = dist(self.x, self.y, b.x, b.y)
                if d < best_val:
                    best_val = d
                    best = b
        return best

    def update(self, dt, balls, bullets, waves, particles, new_balls, explosion_rings,
               fire_zones, beams, meteors, hooks, magnet_pulses, chain_bolts):
        if not self.alive:
            return

        # Collision cooldowns
        for k in list(self.collision_cds):
            self.collision_cds[k] -= dt
            if self.collision_cds[k] <= 0:
                del self.collision_cds[k]

        # Poison
        if self.poison_timer > 0:
            self.poison_timer -= dt
            self.take_damage(self.poison_dps * dt, bypass_shield=False)
            if self.poison_timer <= 0:
                self.poison_timer = 0

        # Freeze
        if self.freeze_timer > 0:
            self.freeze_timer -= dt
            if self.freeze_timer <= 0:
                self.freeze_timer = 0

        # Parasite
        if self.parasite_timer > 0:
            self.parasite_timer -= dt
            if self.parasite_timer <= 0:
                self.parasite_timer = 0
                self.parasite_amp = 1.0

        # Shield (Koruyucu)
        if self.defs.get("shield_interval", 0) > 0 and not self.is_clone:
            self.shield_cd -= dt
            if self.shield_cd <= 0 and not self.shield_active:
                self.shield_active = True
                self.shield_timer = self.defs["shield_duration"]
                self.shield_cd = self.defs["shield_interval"]
                # Shield activation burst
                for ang in range(0, 360, 20):
                    rad = math.radians(ang)
                    px = self.x + math.cos(rad) * (self.radius + 10)
                    py = self.y + math.sin(rad) * (self.radius + 10)
                    spawn_particles(particles, px, py, (80, 200, 255), 2, (30, 80), (0.2, 0.4), 4)
                spawn_particles(particles, self.x, self.y, (100, 220, 255), 12, (20, 60), (0.15, 0.3), 3)
            if self.shield_active:
                self.shield_timer -= dt
                # Ongoing shield shimmer
                if random.random() < 0.3:
                    ang = random.uniform(0, math.pi * 2)
                    px = self.x + math.cos(ang) * (self.radius + 8)
                    py = self.y + math.sin(ang) * (self.radius + 8)
                    spawn_particles(particles, px, py, (100, 200, 255), 1, (15, 40), (0.1, 0.2), 2)
                if self.shield_timer <= 0:
                    self.shield_active = False
                    # Shield break particles
                    spawn_particles(particles, self.x, self.y, (80, 180, 240), 15, (40, 120), (0.2, 0.4), 4)

        # Invisibility (Hayalet) - randomized interval
        if self.defs.get("invis_duration", 0) > 0 and not self.is_clone:
            self.invis_cd -= dt
            if self.invis_cd <= 0 and not self.invisible:
                self.invisible = True
                self.invis_timer = self.defs.get("invis_duration", 2.0)
                self.invis_cd = random.uniform(
                    self.defs.get("invis_interval_min", 2.0),
                    self.defs.get("invis_interval_max", 4.0))
                # Vanish smoke puff
                spawn_particles(particles, self.x, self.y, (150, 150, 180), 20, (40, 120), (0.3, 0.5), 5)
                spawn_particles(particles, self.x, self.y, (80, 80, 120), 10, (20, 60), (0.2, 0.4), 3)
            if self.invisible:
                self.invis_timer -= dt
                # Faint shimmer trail while invisible
                if random.random() < 0.15:
                    spawn_particles(particles, self.x + random.uniform(-10, 10),
                                    self.y + random.uniform(-10, 10),
                                    (180, 180, 220), 1, (10, 30), (0.1, 0.2), 2)
                if self.invis_timer <= 0:
                    self.invisible = False
                    # Reappear particles
                    spawn_particles(particles, self.x, self.y, (200, 200, 240), 15, (30, 90), (0.2, 0.4), 4)

        # Clone (Klonlayıcı)
        if self.can_clone:
            self.clone_timer -= dt
            if self.clone_timer <= 0:
                self.clone_timer = self.defs.get("clone_interval", 1.3)
                max_cl = self.defs.get("max_clones", 12)
                current_clones = sum(1 for ob in balls if ob.alive and ob.is_clone and ob.parent_uid == self.uid)
                current_clones += sum(1 for ob in new_balls if ob.is_clone and ob.parent_uid == self.uid)
                if current_clones < max_cl:
                    a = random.uniform(0, math.pi * 2)
                    off = self.radius + KLON_DEF["radius"] + 5
                    cx = self.x + math.cos(a) * off
                    cy = self.y + math.sin(a) * off
                    clone = Ball("Klonlayıcı", KLON_DEF["hp"], self.team_id,
                                 is_clone=True, parent_type=self.type_name)
                    clone.parent_uid = self.uid
                    clone.x, clone.y = cx, cy
                    cd = dist(clone.x, clone.y, ARENA_CX, ARENA_CY)
                    if cd + clone.radius > ARENA_RADIUS:
                        if cd > 0:
                            clone.x = ARENA_CX + (clone.x - ARENA_CX) / cd * (ARENA_RADIUS - clone.radius - 2)
                            clone.y = ARENA_CY + (clone.y - ARENA_CY) / cd * (ARENA_RADIUS - clone.radius - 2)
                    clone.give_random_velocity()
                    new_balls.append(clone)
                    # Clone spawn particles - poof effect
                    spawn_particles(particles, cx, cy, (255, 175, 205), 15, (40, 120), (0.2, 0.4), 5)
                    spawn_particles(particles, cx, cy, (255, 220, 240), 8, (20, 60), (0.1, 0.25), 3)

        # Şifacı healing
        if self.defs.get("healer") and not self.is_clone:
            if self.hp < self.max_hp:
                self.hp = min(self.max_hp, self.hp + 2.0 * dt)
            self.heal_timer -= dt
            if self.heal_timer <= 0:
                self.heal_timer = self.defs.get("heal_interval", 2.0)
                # In team mode: fire heal bullet at most injured ally
                best_ally = None
                best_missing = 0
                for b in balls:
                    if b.team_id == self.team_id and b.alive and b.uid != self.uid:
                        missing = b.max_hp - b.hp
                        if missing > best_missing:
                            best_missing = missing
                            best_ally = b
                if best_ally and best_missing > 0:
                    heal_range = self.defs.get("heal_fire_range", 300)
                    d2 = dist(self.x, self.y, best_ally.x, best_ally.y)
                    if d2 <= heal_range:
                        heal_spd = self.defs.get("heal_bullet_speed", 320)
                        dx = best_ally.x - self.x
                        dy = best_ally.y - self.y
                        dd = math.hypot(dx, dy)
                        if dd > 0:
                            vx = (dx / dd) * heal_spd
                            vy = (dy / dd) * heal_spd
                        else:
                            vx, vy = heal_spd, 0
                        heal_amount = self.defs.get("heal_amount", 15)
                        hb = Bullet(self.x, self.y, vx, vy, heal_amount, self.team_id,
                                    impact="heal", color=(100, 255, 150), homing=True,
                                    target=best_ally, radius=5)
                        hb.extra = {"owner_ball": self, "heal": True}
                        bullets.append(hb)
                        spawn_particles(particles, self.x, self.y, (255, 180, 220), 5, (20, 50), (0.1, 0.2), 3)
                        play_snd(SND_ATTACK)

        # Sevgililer (Lover) back ball: follow front and heal it
        if self.is_lover_back and self.lover_partner:
            partner = self.lover_partner
            if partner.alive:
                # Follow behind partner (stay ~60px behind its movement direction)
                follow_dist = 60
                spd_p = math.hypot(partner.vx, partner.vy)
                if spd_p > 1:
                    behind_x = partner.x - (partner.vx / spd_p) * follow_dist
                    behind_y = partner.y - (partner.vy / spd_p) * follow_dist
                else:
                    behind_x = partner.x - follow_dist
                    behind_y = partner.y
                dx_f = behind_x - self.x
                dy_f = behind_y - self.y
                df = math.hypot(dx_f, dy_f)
                if df > 5:
                    steer = 5.0 * dt
                    desired_vx = (dx_f / df) * self.base_speed
                    desired_vy = (dy_f / df) * self.base_speed
                    self.vx += (desired_vx - self.vx) * steer
                    self.vy += (desired_vy - self.vy) * steer

                # Fire heal bullet ONLY at partner
                self.lover_heal_timer -= dt
                if self.lover_heal_timer <= 0:
                    self.lover_heal_timer = self.defs.get("lover_heal_interval", 1.5)
                    if partner.hp < partner.max_hp:
                        heal_spd = 320
                        ddx = partner.x - self.x
                        ddy = partner.y - self.y
                        dd = math.hypot(ddx, ddy)
                        if dd > 0:
                            hvx = (ddx / dd) * heal_spd
                            hvy = (ddy / dd) * heal_spd
                        else:
                            hvx, hvy = heal_spd, 0
                        heal_amt = self.defs.get("lover_heal_amount", 5)
                        hb = Bullet(self.x, self.y, hvx, hvy, heal_amt, self.team_id,
                                    impact="heal", color=(255, 150, 200), homing=True,
                                    target=partner, radius=4)
                        hb.extra = {"owner_ball": self, "heal": True}
                        bullets.append(hb)
                        spawn_particles(particles, self.x, self.y, (255, 180, 220), 4, (15, 40), (0.1, 0.2), 3)

        # Sevgililer: partner death buffs
        if self.lover_partner and not self.lover_partner.alive and not getattr(self, '_lover_buff_applied', False):
            self._lover_buff_applied = True
            partner = self.lover_partner
            if self.is_lover_back:
                # Front died → back HP doubles, becomes armed fighter + self-heal
                self.hp = self.hp * 2
                self.max_hp = self.hp
                self.armed = True
                self.defs = dict(self.defs)
                self.defs["armed"] = True
                self.defs["bullet_damage"] = 5
                self.defs["fire_rate"] = 1.5
                self.defs["bullet_speed"] = 400
                self.defs["fire_range"] = 400
                self.defs["bullet_radius"] = 4
                self.defs["fire_type"] = "single"
                self.defs["impact"] = "normal"
                self.defs["collision_damage"] = 3
                self.display_name = "Sevgili♡!"
            else:
                # Back died → front damage x2, fire_rate x0.5, HP halved
                self.hp = max(1, self.hp / 2)
                self.max_hp = max(1, self.max_hp / 2)
                self.defs = dict(self.defs)  # copy to avoid mutating shared dict
                self.defs["bullet_damage"] = self.defs.get("bullet_damage", 7) * 2
                self.defs["fire_rate"] = self.defs.get("fire_rate", 1.5) * 0.5
            spawn_particles(particles, self.x, self.y, (255, 60, 100), 30, (60, 200), (0.3, 0.6), 6)

        # Sevgililer back ball: self-heal when front is dead
        if self.is_lover_back and self.lover_partner and not self.lover_partner.alive:
            if self.hp < self.max_hp:
                self.hp = min(self.max_hp, self.hp + 3.0 * dt)

        # Kaplan pounce - activates after first hit, then 1s delay
        if self.defs.get("pounce") and not self.is_clone:
            if self.pounce_state == "inactive":
                pass  # Wait for first collision hit to activate
            elif self.pounce_state == "idle":
                self.pounce_cooldown_timer -= dt
                if self.pounce_cooldown_timer <= 0:
                    target = self.find_target(balls)
                    if target:
                        self.pounce_target = target
                        # Predictive aim: calculate where target will be
                        leap_speed = self.base_speed * max(10.0, self.defs.get("pounce_speed_mult", 10.0))
                        vx_aim, vy_aim = predict_aim(self.x, self.y, leap_speed, target)
                        self.vx = vx_aim
                        self.vy = vy_aim
                        self.pounce_state = "leaping"
            elif self.pounce_state == "leaping":
                if self.pounce_target and self.pounce_target.alive:
                    dx = self.pounce_target.x - self.x
                    dy = self.pounce_target.y - self.y
                    d2 = math.hypot(dx, dy)
                    # Intense dash trail particles
                    spawn_particles(particles, self.x, self.y, (255, 200, 80), 6, (50, 150), (0.1, 0.2), 5)
                    spawn_particles(particles, self.x, self.y, (255, 120, 20), 4, (30, 80), (0.05, 0.15), 4)
                    if d2 < self.radius + self.pounce_target.radius + 5:
                        dmg = int(self.defs.get("collision_damage", 5) * self.pounce_damage_mult * self.evo_damage)
                        self.pounce_target.take_damage(dmg)
                        play_snd(SND_ATTACK)
                        play_snd(SND_HIT)
                        # Enhanced pounce impact particles
                        spawn_particles(particles, self.pounce_target.x, self.pounce_target.y,
                                        (255, 200, 50), 25, (80, 250), (0.3, 0.6), 6)
                        spawn_particles(particles, self.pounce_target.x, self.pounce_target.y,
                                        (255, 120, 20), 15, (40, 120), (0.2, 0.4), 4)
                        self.total_damage_dealt += dmg
                        if self.evolution_enabled_ref:
                            self.evolve()
                        # Bounce back from target
                        bx = self.x - self.pounce_target.x
                        by = self.y - self.pounce_target.y
                        bd = math.hypot(bx, by)
                        if bd > 0:
                            bounce_spd = self.base_speed * 2.0
                            self.vx = (bx / bd) * bounce_spd
                            self.vy = (by / bd) * bounce_spd
                        self.pounce_state = "cooldown"
                        self.pounce_cooldown_timer = self.pounce_cd
                        self.pounce_target = None
                    else:
                        # Keep dashing - don't redirect, maintain ballistic trajectory
                        # If too far away (missed), go to cooldown
                        spd = math.hypot(self.vx, self.vy)
                        if spd < self.base_speed * 2.0:
                            # Lost momentum, end dash
                            self.pounce_state = "cooldown"
                            self.pounce_cooldown_timer = self.pounce_cd
                            self.pounce_target = None
                else:
                    self.pounce_state = "cooldown"
                    self.pounce_cooldown_timer = self.pounce_cd
                    self.pounce_target = None
            elif self.pounce_state == "cooldown":
                self.pounce_cooldown_timer -= dt
                if self.pounce_cooldown_timer <= 0:
                    self.pounce_state = "idle"

        # Shadow teleport (Gölge)
        if self.defs.get("shadow_teleport_interval_min", 0) > 0 and not self.is_clone:
            self.shadow_tp_cd -= dt
            if self.shadow_tp_cd <= 0:
                self.shadow_tp_cd = random.uniform(
                    self.defs.get("shadow_teleport_interval_min", 4.0),
                    self.defs.get("shadow_teleport_interval_max", 6.0))
                # Teleport to random position in arena
                spawn_particles(particles, self.x, self.y, self.color, 25, (60, 180), (0.3, 0.6), 5)
                spawn_particles(particles, self.x, self.y, (60, 30, 120), 15, (30, 100), (0.2, 0.4), 4)
                for _ in range(20):
                    a = random.uniform(0, math.pi * 2)
                    r = random.uniform(50, ARENA_RADIUS - self.radius - 10)
                    nx = ARENA_CX + math.cos(a) * r
                    ny = ARENA_CY + math.sin(a) * r
                    if in_arena(nx, ny, self.radius):
                        self.x, self.y = nx, ny
                        break
                spawn_particles(particles, self.x, self.y, (120, 80, 200), 25, (60, 180), (0.3, 0.6), 5)
                spawn_particles(particles, self.x, self.y, (200, 150, 255), 10, (20, 60), (0.15, 0.3), 3)

        # Taşıyıcı aura
        if self.defs.get("aura_range", 0) > 0 and not self.is_clone:
            self.aura_pulse += dt * 3
            aura_range = self.defs.get("aura_range", 80)
            aura_dmg = self.defs.get("aura_damage", 2)
            aura_slow = self.defs.get("aura_slow", 0.7)
            # Aura pulsing ring particles
            if random.random() < 0.4:
                ang = random.uniform(0, math.pi * 2)
                px = self.x + math.cos(ang) * aura_range
                py = self.y + math.sin(ang) * aura_range
                spawn_particles(particles, px, py, (255, 100, 60), 1, (10, 30), (0.15, 0.3), 3)
            for b in balls:
                if not b.alive or b.team_id == self.team_id:
                    continue
                d = dist(self.x, self.y, b.x, b.y)
                if d < aura_range + b.radius:
                    b.take_damage(aura_dmg * dt)
                    # Damage tick particles on affected enemies
                    if random.random() < 0.2:
                        spawn_particles(particles, b.x, b.y, (255, 80, 40), 3, (20, 60), (0.1, 0.2), 3)
                    # Apply slow
                    spd = math.hypot(b.vx, b.vy)
                    max_spd = b.base_speed * aura_slow
                    if spd > max_spd and spd > 0:
                        b.vx = b.vx / spd * max_spd
                        b.vy = b.vy / spd * max_spd

        # Echo delayed shots (Yankı)
        new_echo = []
        for echo in self.echo_queue:
            echo["delay"] -= dt
            if echo["delay"] <= 0:
                target = echo.get("target")
                if target and target.alive:
                    bs = self.defs.get("bullet_speed", 400)
                    vx, vy = predict_aim(self.x, self.y, bs, target)
                    bul_r = self.defs.get("bullet_radius", 4)
                    bul = Bullet(self.x, self.y, vx, vy,
                                 int(self.defs.get("bullet_damage", 7) * self.evo_damage),
                                 self.team_id, self.defs.get("impact", "normal"),
                                 self.color, radius=bul_r, extra={"owner_ball": self})
                    bullets.append(bul)
            else:
                new_echo.append(echo)
        self.echo_queue = new_echo

        # Melee chase AI (skip lover back ball — it follows its partner)
        if not self.defs.get("armed", True) and not self.is_clone and not self.is_lover_back:
            if not self.defs.get("pounce") or self.pounce_state not in ("leaping",):
                if self.melee_state == "cooldown":
                    self.melee_cooldown_timer -= dt
                    if self.melee_cooldown_timer <= 0:
                        self.melee_state = "chase"
                if self.melee_state == "chase":
                    self.tank_chase_cd -= dt
                    if self.tank_chase_cd <= 0:
                        target = self.find_target(balls)
                        self.tank_chase_target = target
                        if target:
                            dx = target.x - self.x
                            dy = target.y - self.y
                            d_t = math.hypot(dx, dy)
                            if d_t > 0:
                                chase_speed = self.base_speed * 1.3
                                desired_vx = (dx / d_t) * chase_speed
                                desired_vy = (dy / d_t) * chase_speed
                                steer = 4.0 * dt
                                self.vx += (desired_vx - self.vx) * steer
                                self.vy += (desired_vy - self.vy) * steer

        # Physics movement
        speed_mult = self.freeze_slow if self.freeze_timer > 0 else 1.0
        max_spd = self.base_speed * speed_mult

        if self.type_name == "Berserker" and not self.is_clone:
            hp_ratio = clamp((self.hp - 20) / 80, 0, 1)
            max_spd = (150 + 250 * (1 - hp_ratio)) * speed_mult

        spd = math.hypot(self.vx, self.vy)
        min_spd = max_spd * 0.5
        if spd < min_spd and spd > 0:
            factor = min_spd / spd
            self.vx *= factor * 0.98
            self.vy *= factor * 0.98
        elif spd < 1.0:
            a = random.uniform(0, math.pi * 2)
            self.vx = math.cos(a) * min_spd
            self.vy = math.sin(a) * min_spd

        spd = math.hypot(self.vx, self.vy)
        # Don't clamp speed during Kaplan pounce dash
        if not (self.defs.get("pounce") and self.pounce_state == "leaping"):
            if spd > max_spd * 1.5:
                self.vx = self.vx / spd * max_spd * 1.5
                self.vy = self.vy / spd * max_spd * 1.5

        self.x += self.vx * dt
        self.y += self.vy * dt

        # Arena bounce
        da = dist(self.x, self.y, ARENA_CX, ARENA_CY)
        if da + self.radius > ARENA_RADIUS:
            if da > 0:
                nx = (self.x - ARENA_CX) / da
                ny = (self.y - ARENA_CY) / da
                self.x = ARENA_CX + nx * (ARENA_RADIUS - self.radius)
                self.y = ARENA_CY + ny * (ARENA_RADIUS - self.radius)
                dot2 = self.vx * nx + self.vy * ny
                if dot2 > 0:
                    self.vx -= 2 * dot2 * nx
                    self.vy -= 2 * dot2 * ny

        # ── Firing ──
        if self.armed and not self.is_clone:
            target = self.find_target(balls)
            # Freeze affects fire rate
            fire_rate_mult = 1.0
            if self.freeze_timer > 0:
                fire_rate_mult = self.defs.get("freeze_fire_rate_mult", 0.5)
                fire_rate_mult = 1.0 / fire_rate_mult  # slower = bigger cooldown

            self.fire_cooldown -= dt

            if self.burst_queue > 0:
                self.burst_timer -= dt
                if self.burst_timer <= 0:
                    bt = self.burst_target if self.burst_target and self.burst_target.alive else target
                    self._fire_one(bt, bullets, waves, explosion_rings, particles,
                                   fire_zones, beams, meteors, hooks, magnet_pulses, chain_bolts, balls)
                    self.burst_queue -= 1
                    self.burst_timer = self.defs.get("burst_interval", 0.05)
                    if self.burst_queue <= 0:
                        self.fire_cooldown = self.defs.get("fire_rate", 1.0) * fire_rate_mult
            elif self.fire_cooldown <= 0 and target:
                d2 = dist(self.x, self.y, target.x, target.y)
                fr = self.defs.get("fire_range", 290)
                ft = self.defs.get("fire_type", "single")
                if d2 <= fr or ft in ("seismic", "magnet_pull", "meteor"):
                    if ft == "burst":
                        self.burst_queue = self.defs.get("burst_count", 5)
                        self.burst_timer = 0
                        self.burst_target = target
                    elif ft == "seismic":
                        w = SeismicWave(self.x, self.y, self.team_id,
                                        self.defs.get("wave_damage", 10))
                        w.owner_ball = self
                        waves.append(w)
                        # Ground shockwave particles
                        spawn_particles(particles, self.x, self.y, self.color, 25, (100, 300), (0.3, 0.6), 5)
                        for ang in range(0, 360, 30):
                            rad = math.radians(ang)
                            px = self.x + math.cos(rad) * self.radius * 1.5
                            py = self.y + math.sin(rad) * self.radius * 1.5
                            spawn_particles(particles, px, py, (180, 140, 80), 3, (40, 100), (0.2, 0.4), 4)
                        self.fire_cooldown = self.defs.get("fire_rate", 3.0) * fire_rate_mult
                        play_snd(SND_ATTACK)
                    elif ft == "shotgun":
                        self._fire_shotgun(target, bullets, particles)
                        self.fire_cooldown = self.defs.get("fire_rate", 2.5) * fire_rate_mult
                    elif ft == "magnet_pull":
                        mp = MagnetPulse(self.x, self.y, self.defs.get("magnet_range", 250),
                                         self.team_id, self.defs.get("magnet_strength", 1200),
                                         self.defs.get("magnet_damage", 8),
                                         self.defs.get("magnet_crush_damage", 25),
                                         self.defs.get("magnet_crush_radius", 60))
                        mp.owner_ball = self
                        magnet_pulses.append(mp)
                        # Magnetic pull ring particles
                        mr = self.defs.get("magnet_range", 200)
                        for ang in range(0, 360, 15):
                            rad = math.radians(ang)
                            px = self.x + math.cos(rad) * mr
                            py = self.y + math.sin(rad) * mr
                            spawn_particles(particles, px, py, (80, 180, 255), 2, (60, 150), (0.3, 0.5), 4)
                        spawn_particles(particles, self.x, self.y, (60, 140, 220), 15, (30, 80), (0.2, 0.4), 5)
                        self.fire_cooldown = self.defs.get("fire_rate", 2.5) * fire_rate_mult
                        play_snd(SND_ATTACK)
                    elif ft == "beam":
                        if target and target.alive:
                            d_to_target = dist(self.x, self.y, target.x, target.y)
                            beam_range = self.defs.get("beam_range", 220)
                            if d_to_target <= beam_range + target.radius:
                                bm = Beam(self, target, self.defs.get("beam_dps", 25),
                                          self.defs.get("beam_duration", 0.5), self.color)
                                beams.append(bm)
                                # Beam firing particles at source and along beam path
                                spawn_particles(particles, self.x, self.y, self.color, 12, (40, 120), (0.15, 0.3), 4)
                                spawn_particles(particles, target.x, target.y, (200, 100, 255), 10, (30, 90), (0.1, 0.25), 3)
                                mid_x = (self.x + target.x) / 2
                                mid_y = (self.y + target.y) / 2
                                spawn_particles(particles, mid_x, mid_y, self.color, 8, (20, 60), (0.1, 0.2), 3)
                                self.fire_cooldown = self.defs.get("fire_rate", 1.0) * fire_rate_mult
                                play_snd(SND_ATTACK)
                    elif ft == "meteor":
                        # Predict where target will be when meteor lands
                        meteor_delay = 0.6  # approximate meteor fall time
                        tx = target.x + target.vx * meteor_delay
                        ty = target.y + target.vy * meteor_delay
                        # Clamp predicted position inside arena
                        pd = math.hypot(tx - ARENA_CX, ty - ARENA_CY)
                        if pd > ARENA_RADIUS - 10:
                            if pd > 0:
                                tx = ARENA_CX + (tx - ARENA_CX) / pd * (ARENA_RADIUS - 10)
                                ty = ARENA_CY + (ty - ARENA_CY) / pd * (ARENA_RADIUS - 10)
                        ms = MeteorStrike(tx, ty, self.defs.get("meteor_radius", 70),
                                          int(self.defs.get("meteor_damage", 35) * self.evo_damage),
                                          self.team_id)
                        meteors.append(ms)
                        # Meteor trail particles from sky
                        spawn_particles(particles, tx, ty - 40, (255, 120, 30), 20, (80, 200), (0.3, 0.6), 6)
                        spawn_particles(particles, tx, ty, (255, 200, 50), 15, (60, 160), (0.2, 0.5), 5)
                        mr = self.defs.get("meteor_radius", 70)
                        for ang in range(0, 360, 20):
                            rad = math.radians(ang)
                            px = tx + math.cos(rad) * mr * 0.7
                            py = ty + math.sin(rad) * mr * 0.7
                            spawn_particles(particles, px, py, (255, 80, 20), 3, (30, 80), (0.15, 0.35), 4)
                        self.fire_cooldown = self.defs.get("fire_rate", 3.5) * fire_rate_mult
                        play_snd(SND_ATTACK)
                    elif ft == "hook":
                        if target and target.alive:
                            hp = HookProjectile(self, target, self.defs.get("hook_pull_speed", 400),
                                                int(self.defs.get("bullet_damage", 5) * self.evo_damage),
                                                self.color)
                            hooks.append(hp)
                            # Hook launch particles
                            spawn_particles(particles, self.x, self.y, self.color, 10, (40, 120), (0.15, 0.3), 4)
                            spawn_particles(particles, target.x, target.y, (255, 200, 100), 8, (30, 80), (0.1, 0.25), 3)
                            self.fire_cooldown = self.defs.get("fire_rate", 2.5) * fire_rate_mult
                            play_snd(SND_ATTACK)
                    elif ft == "echo":
                        self._fire_one(target, bullets, waves, explosion_rings, particles,
                                        fire_zones, beams, meteors, hooks, magnet_pulses, chain_bolts, balls)
                        echo_count = self.defs.get("echo_count", 2)
                        echo_delay = self.defs.get("echo_delay", 0.3)
                        for i in range(echo_count):
                            self.echo_queue.append({"delay": echo_delay * (i + 1), "target": target})
                        self.fire_cooldown = self.defs.get("fire_rate", 1.4) * fire_rate_mult
                    elif ft == "boomerang":
                        self._fire_boomerang(target, bullets, particles)
                        self.fire_cooldown = self.defs.get("fire_rate", 2.0) * fire_rate_mult
                    else:
                        self._fire_one(target, bullets, waves, explosion_rings, particles,
                                        fire_zones, beams, meteors, hooks, magnet_pulses, chain_bolts, balls)
                        self.fire_cooldown = self.defs.get("fire_rate", 1.0) * fire_rate_mult

    def _fire_shotgun(self, target, bullets, particles):
        if not target or not target.alive:
            return
        bs = self.defs.get("bullet_speed", 450)
        base_vx, base_vy = predict_aim(self.x, self.y, bs, target)
        count = self.defs.get("shotgun_count", 5)
        spread_deg = self.defs.get("shotgun_spread", 8)
        bul_r = self.defs.get("bullet_radius", 3)
        play_snd(SND_ATTACK)
        spawn_particles(particles, self.x, self.y, self.color, 4, (40, 100), (0.1, 0.2), 3)
        for i in range(count):
            offset_deg = -spread_deg * (count - 1) / 2 + spread_deg * i
            a = math.radians(offset_deg) + random.uniform(-0.02, 0.02)
            cos_a, sin_a = math.cos(a), math.sin(a)
            vx = base_vx * cos_a - base_vy * sin_a
            vy = base_vx * sin_a + base_vy * cos_a
            impact = self.defs.get("impact", "normal")
            bul_dmg = int(self.defs.get("bullet_damage", 5) * self.evo_damage)
            b = Bullet(self.x, self.y, vx, vy, bul_dmg,
                       self.team_id, impact, self.color, radius=bul_r,
                       extra={"owner_ball": self})
            bullets.append(b)

    def _fire_boomerang(self, target, bullets, particles):
        if not target or not target.alive:
            return
        bs = self.defs.get("bullet_speed", 380)
        vx, vy = predict_aim(self.x, self.y, bs, target)
        bul_r = self.defs.get("bullet_radius", 5)
        bul_dmg = int(self.defs.get("bullet_damage", 10) * self.evo_damage)
        b = Bullet(self.x, self.y, vx, vy, bul_dmg, self.team_id,
                   self.defs.get("impact", "normal"), self.color, radius=bul_r,
                   is_boomerang=True, origin_x=self.x, origin_y=self.y,
                   extra={"owner_ball": self})
        bullets.append(b)
        play_snd(SND_ATTACK)
        spawn_particles(particles, self.x, self.y, self.color, 3, (30, 80), (0.08, 0.15), 2)

    def _fire_one(self, target, bullets, waves, explosion_rings, particles,
                  fire_zones, beams, meteors, hooks, magnet_pulses, chain_bolts, balls):
        if not target or not target.alive:
            return
        bs = self.defs.get("bullet_speed", 400)
        # Freeze slows bullet speed
        if self.freeze_timer > 0:
            bs = int(bs * self.defs.get("freeze_bullet_speed_mult", 0.5))
        vx, vy = predict_aim(self.x, self.y, bs, target)
        if self.burst_queue > 0:
            spread = 0.18
            a = random.uniform(-spread, spread)
            cos_a, sin_a = math.cos(a), math.sin(a)
            vx, vy = vx * cos_a - vy * sin_a, vx * sin_a + vy * cos_a

        homing = self.defs.get("homing", False)
        impact = self.defs.get("impact", "normal")
        if self.defs.get("sorcerer"):
            impact = "fire_zone"
        extra = {"owner_ball": self}
        if impact == "explosive":
            extra["explosion_radius"] = self.defs.get("explosion_radius", 80)
        if impact == "poison":
            extra["poison_dps"] = self.defs.get("poison_dps", 4)
            extra["poison_duration"] = self.defs.get("poison_duration", 2.5)
        if impact == "freeze":
            extra["freeze_duration"] = self.defs.get("freeze_duration", 1.2)
        if impact == "fire_zone":
            extra["fire_zone_radius"] = self.defs.get("fire_zone_radius", 60)
            extra["fire_zone_dps"] = self.defs.get("fire_zone_dps", 8)
            extra["fire_zone_duration"] = self.defs.get("fire_zone_duration", 3.0)
        if impact == "percent_hp":
            extra["percent_hp_damage"] = self.defs.get("percent_hp_damage", 50)
            extra["percent_hp_kill_threshold"] = self.defs.get("percent_hp_kill_threshold", 3)
        if impact == "parasite":
            extra["parasite_damage_amp"] = self.defs.get("parasite_damage_amp", 1.3)
            extra["parasite_duration"] = self.defs.get("parasite_duration", 3.0)

        bul_dmg = int(self.defs.get("bullet_damage", 10) * self.evo_damage)
        bul_color = (255, 120, 30) if impact == "fire_zone" else self.color
        bul_r = self.defs.get("bullet_radius", 4)
        b = Bullet(self.x, self.y, vx, vy, bul_dmg, self.team_id, impact, bul_color,
                   homing, target if homing else None, extra, radius=bul_r)
        bullets.append(b)
        play_snd(SND_ATTACK)
        # Muzzle flash particles
        fire_angle = math.atan2(vy, vx)
        for _ in range(3):
            particles.append(DirectionalParticle(self.x, self.y, fire_angle, self.color,
                                                  (40, 100), (0.06, 0.12), 2))

    def take_damage(self, amount, bypass_shield=False):
        if not self.alive:
            return 0
        if self.shield_active and not bypass_shield:
            return 0
        # Kaleci reflection handled separately in sim
        amount *= self.parasite_amp
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
        return amount

    def apply_poison(self, dps, dur):
        self.poison_dps = dps
        self.poison_timer = dur

    def apply_freeze(self, dur):
        self.freeze_timer = dur

    def apply_parasite(self, amp, dur):
        self.parasite_amp = amp
        self.parasite_timer = dur

    def evolve(self):
        if self.is_clone:
            return
        self.evo_size = min(1.5, self.evo_size + 0.005)
        self.evo_damage = min(1.5, self.evo_damage + 0.01)
        self.evo_speed = min(1.5, self.evo_speed + 0.01)
        self.radius = int(self.base_radius * self.evo_size)
        self.base_speed = self.defs.get("speed", 150) * self.evo_speed

    def draw(self, surf):
        if not self.alive:
            return
        ix, iy = int(self.x), int(self.y)

        # ── Aura ring (Taşıyıcı) ──
        if self.defs.get("aura_range", 0) > 0 and not self.is_clone:
            aura_r = self.defs.get("aura_range", 80)
            pulse = int(math.sin(self.aura_pulse) * 4)
            ar = aura_r + pulse
            aura_s = pygame.Surface((ar * 2 + 4, ar * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(aura_s, (150, 100, 60, 25), (ar + 2, ar + 2), ar)
            surf.blit(aura_s, (ix - ar - 2, iy - ar - 2))
            pygame.draw.circle(surf, (150, 100, 60), (ix, iy), ar, 1)

        # ── Status rings ──
        ring_offset = self.radius + 4
        if self.poison_timer > 0:
            pygame.draw.circle(surf, (0, 200, 0), (ix, iy), ring_offset, 2)
            ring_offset += 3
        if self.freeze_timer > 0:
            pygame.draw.circle(surf, (60, 120, 255), (ix, iy), ring_offset, 2)
            # Ice crystal particles
            if random.random() < 0.1:
                spawn_particles(surf if False else [], self.x, self.y, (150, 200, 255), 1,
                                (5, 15), (0.1, 0.2), 2)  # handled elsewhere
            ring_offset += 3
        if self.parasite_timer > 0:
            pygame.draw.circle(surf, (160, 200, 50), (ix, iy), ring_offset, 2)
            ring_offset += 3
        if self.shield_active:
            shield_s = pygame.Surface((ring_offset * 2 + 8, ring_offset * 2 + 8), pygame.SRCALPHA)
            pygame.draw.circle(shield_s, (255, 255, 120, 40), (ring_offset + 4, ring_offset + 4), ring_offset + 4)
            surf.blit(shield_s, (ix - ring_offset - 4, iy - ring_offset - 4))
            pygame.draw.circle(surf, (255, 255, 120), (ix, iy), ring_offset + 2, 2)
        if self.pounce_state == "leaping":
            pygame.draw.circle(surf, (255, 200, 50), (ix, iy), ring_offset + 2, 2)
            if self.pounce_target and self.pounce_target.alive:
                tx, ty = int(self.pounce_target.x), int(self.pounce_target.y)
                pygame.draw.line(surf, (255, 200, 50), (ix, iy), (tx, ty), 1)

        # ── Ball body ──
        if self.invisible:
            body = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(body, (*self.color, 45), (self.radius, self.radius), self.radius)
            surf.blit(body, (ix - self.radius, iy - self.radius))
        else:
            # Main circle with gradient-like highlight
            pygame.draw.circle(surf, self.color, (ix, iy), self.radius)
            hl = bright_color(self.color, 60)
            hl_x = ix - self.radius // 3
            hl_y = iy - self.radius // 3
            hl_r = max(2, self.radius // 3)
            pygame.draw.circle(surf, hl, (hl_x, hl_y), hl_r)
            # Border with type-specific style
            darker = dim_color(self.color, 0.55)
            pygame.draw.circle(surf, darker, (ix, iy), self.radius, 2)
            # Inner ring decoration for special types
            if self.type_name in ("Ruhçu", "Büyücü"):
                inner_c = bright_color(self.color, 30)
                pygame.draw.circle(surf, inner_c, (ix, iy), self.radius - 4, 1)

        # ── HP text inside ball ──
        font_size = max(9, self.radius - 8)
        font = get_font(font_size)
        tc = text_color_for(self.color)
        hp_str = str(int(self.hp))
        txt = font.render(hp_str, True, tc)
        if self.invisible:
            txt.set_alpha(50)
        surf.blit(txt, (ix - txt.get_width() // 2, iy - txt.get_height() // 2))

        # ── HP bar ──
        bw = self.radius * 2
        bh = 4
        bx = ix - self.radius
        by = iy + self.radius + 4
        hp_ratio = max(0, self.hp / self.max_hp)
        pygame.draw.rect(surf, (35, 35, 50), (bx, by, bw, bh), border_radius=2)
        if hp_ratio > 0.5:
            hpc = (40, 230, 80)
        elif hp_ratio > 0.25:
            hpc = (240, 220, 40)
        else:
            hpc = (230, 50, 50)
        pygame.draw.rect(surf, hpc, (bx, by, max(1, int(bw * hp_ratio)), bh), border_radius=2)

        # ── Name below HP bar ──
        nf = get_font(10)
        nt = nf.render(self.display_name, True, (180, 180, 190))
        surf.blit(nt, (ix - nt.get_width() // 2, by + bh + 2))


# ═══════════════════════════════════════════════════════════════
#  GAME
# ═══════════════════════════════════════════════════════════════
class Game:
    def __init__(self):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.state = "main_menu"
        self.time = 0.0
        self.speed_mult = 1.0

        # Menu configs
        self.configs = []           # [{"type": str, "hp_text": str}, ...]
        self.open_dropdown = -1
        self.focused_input = None   # (idx,"hp") | "random_count" | None
        self.scroll_y = 0
        self.random_count_text = "5"

        # Entity lists
        self.balls = []
        self.bullets = []
        self.waves = []
        self.particles = []
        self.explosion_rings = []
        self.fire_zones = []
        self.chain_bolts = []
        self.beams = []
        self.meteors = []
        self.hooks = []
        self.magnet_pulses = []
        self.winner_text = ""

        # Placement
        self.place_balls = []
        self.place_idx = 0
        self.dragging = False

        # Custom ball (Özel)
        # Basic fields use their defaults; special ability fields start at 0
        BASIC_KEYS = {"hp", "radius", "speed", "mass", "bullet_damage", "bullet_speed",
                       "bullet_radius", "fire_rate", "fire_range", "collision_damage",
                       "knockback", "lifesteal_ratio"}
        self.custom_values = {}
        for key, label, mn, mx, df in CUSTOM_FIELDS:
            if key in BASIC_KEYS:
                self.custom_values[key] = str(df)
            else:
                self.custom_values[key] = str(mn)
        self.custom_attack_idx = 0
        self.custom_color = [255, 255, 255]
        self.custom_focus = None
        self.show_custom_editor = False
        self.custom_scroll_y = 0

        # Evolution
        self.evolution_enabled = False

        # Teams
        self.team_mode = False
        self.team_count = 2
        self.team_assignments = {}
        self.show_team_setup = False

        # Shrink
        self.arena_shrink_enabled = False
        self.arena_shrink_speed = 5
        self.arena_original_radius = 0
        self.arena_min_ratio = 0.2

        # Info
        self.show_info_overlay = False
        self.info_type = ""

        # Arena size
        self.arena_size_pct = 100

        # Tournament
        self.tournament_active = False
        self.tournament_rounds = []
        self.t_round = 0
        self.t_match = 0
        self.t_configs = []
        self.t_champion = None
        self.t_setup_selected = -1
        self.t_setup_scroll = 0
        self.t_last_round = 0
        self.t_last_match = 0

        # Panel
        self.panel_scroll_y = 0
        self.paused = False
        self.sim_timer = 0.0

        # Balance editor
        self.balance_mode = False
        self.balance_type_idx = 0
        self.balance_scroll_y = 0
        self.balance_focus = None
        self.balance_edit_text = ""

        # Save/load layouts
        self.show_save_dialog = False
        self.save_name_text = ""
        self.show_load_dialog = False
        self.saved_layouts = []
        self.load_scroll_y = 0

    # ─────────── MAIN LOOP ───────────
    def run(self):
        global ARENA_CX, ARENA_CY, ARENA_RADIUS
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            if dt > 0.05:
                dt = 0.05
            keys = pygame.key.get_pressed()
            self.speed_mult = 2.0 if keys[pygame.K_SPACE] and self.state == "sim" else 1.0
            self.time += dt

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                    if self.state == "main_menu":
                        pygame.quit()
                        sys.exit()
                    elif self.state == "game_setup":
                        self.state = "main_menu"
                    elif self.state in ("placement", "sim", "gameover"):
                        self._reset_to_menu()
                    elif self.state.startswith("tournament"):
                        self._reset_to_menu()
                    elif self.state == "balance":
                        self.state = "main_menu"
                if ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
                    self._toggle_fullscreen()
                self._handle_event(ev)

            self._update(dt)
            self._draw()
            pygame.display.flip()

    def _reset_to_menu(self):
        global ARENA_CX, ARENA_CY, ARENA_RADIUS
        ARENA_CX = WIDTH // 2
        ARENA_CY = HEIGHT // 2
        ARENA_RADIUS = min(WIDTH, HEIGHT) // 2 - 60
        self.state = "main_menu"
        self.tournament_active = False
        self.balls.clear()
        self.bullets.clear()
        self.waves.clear()
        self.particles.clear()
        self.explosion_rings.clear()
        self.fire_zones.clear()
        self.chain_bolts.clear()
        self.beams.clear()
        self.meteors.clear()
        self.hooks.clear()
        self.magnet_pulses.clear()

    def _toggle_fullscreen(self):
        global WIDTH, HEIGHT, ARENA_CX, ARENA_CY, ARENA_RADIUS, screen
        if screen.get_flags() & pygame.FULLSCREEN:
            screen = pygame.display.set_mode((1280, 800), pygame.RESIZABLE)
        else:
            info = pygame.display.Info()
            screen = pygame.display.set_mode((info.current_w, info.current_h), pygame.FULLSCREEN)
        WIDTH, HEIGHT = screen.get_size()
        self.screen = screen
        if self.state == "sim":
            ARENA_CX = (WIDTH - PANEL_WIDTH) // 2
            ARENA_CY = HEIGHT // 2
            ARENA_RADIUS = min(WIDTH - PANEL_WIDTH, HEIGHT) // 2 - 60
        else:
            ARENA_CX = WIDTH // 2
            ARENA_CY = HEIGHT // 2
            ARENA_RADIUS = min(WIDTH, HEIGHT) // 2 - 60

    # ─────────── EVENT ROUTER ───────────
    def _handle_event(self, ev):
        if self.state == "main_menu":
            self._main_menu_event(ev)
        elif self.state == "game_setup":
            self._menu_event(ev)
        elif self.state == "placement":
            self._placement_event(ev)
        elif self.state == "sim":
            self._sim_event(ev)
        elif self.state == "gameover":
            self._gameover_event(ev)
        elif self.state == "balance":
            self._balance_event(ev)
        elif self.state == "tournament_setup":
            self._tournament_setup_event(ev)
        elif self.state == "tournament_bracket":
            self._tournament_bracket_event(ev)
        elif self.state == "tournament_match_result":
            self._tournament_result_event(ev)
        elif self.state == "tournament_over":
            self._tournament_over_event(ev)

    def _update(self, dt):
        if self.state == "sim":
            actual_dt = dt * self.speed_mult
            self.sim_timer += actual_dt
            self._sim_update(actual_dt)

    def _draw(self):
        self.screen.fill(BG)
        if self.state == "main_menu":
            self._main_menu_draw()
        elif self.state == "game_setup":
            self._menu_draw()
        elif self.state == "placement":
            self._placement_draw()
        elif self.state == "sim":
            self._sim_draw()
        elif self.state == "gameover":
            self._gameover_draw()
        elif self.state == "balance":
            self._balance_draw()
        elif self.state == "tournament_setup":
            self._tournament_setup_draw()
        elif self.state == "tournament_bracket":
            self._tournament_bracket_draw()
        elif self.state == "tournament_match_result":
            self._tournament_result_draw()
        elif self.state == "tournament_over":
            self._tournament_over_draw()

    # ═══════════════════════════════════════════════════════════════
    #  MAIN MENU (Ana Menü)
    # ═══════════════════════════════════════════════════════════════
    def _main_menu_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos
            cx, cy = WIDTH // 2, HEIGHT // 2
            btn_w, btn_h = 280, 56
            bx = cx - btn_w // 2

            # Başlat
            by = cy - 30
            if bx <= mx <= bx + btn_w and by <= my <= by + btn_h:
                self.state = "game_setup"
                return
            # Denge Ayarı
            by = cy + 50
            if bx <= mx <= bx + btn_w and by <= my <= by + btn_h:
                self.state = "balance"
                self.balance_type_idx = 0
                self.balance_scroll_y = 0
                self.balance_focus = None
                return
            # Çıkış
            by = cy + 130
            if bx <= mx <= bx + btn_w and by <= my <= by + btn_h:
                pygame.quit()
                sys.exit()

    def _main_menu_draw(self):
        cx, cy = WIDTH // 2, HEIGHT // 2

        # Animated background particles
        t = self.time
        for i in range(40):
            a = t * 0.15 + (i / 40) * math.pi * 2
            r = 200 + math.sin(t * 0.3 + i * 0.7) * 80
            px_pos = cx + int(math.cos(a) * r)
            py_pos = cy + int(math.sin(a) * r * 0.55)
            idx = i % len(TYPE_NAMES)
            c = TYPE_DEFS.get(TYPE_NAMES[idx], {}).get("color", (100, 100, 150))
            alpha_s = pygame.Surface((12, 12), pygame.SRCALPHA)
            sz = 4 + int(math.sin(t * 2 + i) * 2)
            pygame.draw.circle(alpha_s, (*c, 120), (6, 6), max(2, sz))
            self.screen.blit(alpha_s, (px_pos - 6, py_pos - 6))

        # Title
        tf = get_font(56)
        tt = tf.render("Ball of War II", True, NEON_CYAN)
        tx = cx - tt.get_width() // 2
        ty = cy - 160
        # Glow behind title
        gs = pygame.Surface((tt.get_width() + 40, tt.get_height() + 20), pygame.SRCALPHA)
        gs.fill((0, 180, 255, 15))
        self.screen.blit(gs, (tx - 20, ty - 10))
        self.screen.blit(tt, (tx, ty))

        # Subtitle
        sf = get_font(16)
        st = sf.render("Topların Savaşı", True, (120, 140, 180))
        self.screen.blit(st, (cx - st.get_width() // 2, ty + tt.get_height() + 5))

        # Buttons
        btn_w, btn_h = 280, 56
        bx = cx - btn_w // 2
        buttons = [
            (cy - 30, "BAŞLAT", (25, 110, 210), (40, 140, 255)),
            (cy + 50, "DENGE AYARI", (100, 80, 40), (140, 110, 55)),
            (cy + 130, "ÇIKIŞ", (120, 40, 40), (160, 55, 55)),
        ]
        mmx, mmy = pygame.mouse.get_pos()
        for by, label, col, hov_col in buttons:
            rect = pygame.Rect(bx, by, btn_w, btn_h)
            is_hov = rect.collidepoint(mmx, mmy)
            c = hov_col if is_hov else col
            # Button shadow
            shadow = pygame.Surface((btn_w + 4, btn_h + 4), pygame.SRCALPHA)
            shadow.fill((0, 0, 0, 40))
            self.screen.blit(shadow, (bx - 2, by + 2))
            # Button body
            pygame.draw.rect(self.screen, c, rect, border_radius=12)
            pygame.draw.rect(self.screen, bright_color(c, 30) if is_hov else (60, 60, 90),
                             rect, 2, border_radius=12)
            # Button text
            bf = get_font(22)
            bt = bf.render(label, True, WHITE)
            self.screen.blit(bt, (cx - bt.get_width() // 2, by + btn_h // 2 - bt.get_height() // 2))

        # Version
        vf = get_font(12)
        vt = vf.render("v2.0  |  F11: Tam Ekran  |  ESC: Çıkış", True, (70, 70, 100))
        self.screen.blit(vt, (cx - vt.get_width() // 2, HEIGHT - 30))

    # ─────────── GAME SETUP (Oyun Ayarları) ───────────
    def _menu_layout(self):
        title_y = 10
        circle_cy = 0   # unused now
        circle_r = 0     # unused now
        add_btn_y = 50
        rows_start = 95
        row_h = 44
        bot_y = HEIGHT - 140
        return title_y, circle_cy, circle_r, add_btn_y, rows_start, row_h, bot_y

    def _menu_event(self, ev):
        if ev.type not in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.KEYDOWN):
            return
        mx, my = pygame.mouse.get_pos()
        title_y, circle_cy, circle_r, add_y, rs_y, row_h, bot_y = self._menu_layout()

        # Info overlay close
        if self.show_info_overlay and ev.type == pygame.MOUSEBUTTONDOWN:
            self.show_info_overlay = False
            return

        # Team setup overlay
        if self.show_team_setup and ev.type == pygame.MOUSEBUTTONDOWN:
            self._team_setup_click(mx, my)
            return

        # Custom editor overlay
        if self.show_custom_editor:
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if ev.button in (4, 5):
                    self._custom_editor_scroll(ev)
                else:
                    self._custom_editor_click(mx, my)
                return
            if ev.type == pygame.KEYDOWN:
                self._custom_editor_key(ev)
                return

        # Save dialog
        if self.show_save_dialog and ev.type == pygame.MOUSEBUTTONDOWN:
            self._save_dialog_click(mx, my)
            return
        if self.show_save_dialog and ev.type == pygame.KEYDOWN:
            self._save_dialog_key(ev)
            return

        # Load dialog
        if self.show_load_dialog and ev.type == pygame.MOUSEBUTTONDOWN:
            self._load_dialog_click(mx, my)
            return
        if self.show_load_dialog and ev.type == pygame.MOUSEBUTTONDOWN and ev.button in (4, 5):
            return

        # Dropdown open
        if self.open_dropdown >= 0 and ev.type == pygame.MOUSEBUTTONDOWN:
            chosen = self._dropdown_click(mx, my)
            if chosen:
                old = self.configs[self.open_dropdown]["type"]
                self.configs[self.open_dropdown]["type"] = chosen
                old_hp = self.configs[self.open_dropdown]["hp_text"]
                new_def = TYPE_DEFS.get(chosen, TYPE_DEFS.get("Özel", {}))
                default_old_hp = str(TYPE_DEFS.get(old, {}).get("hp", 100))
                if old_hp == default_old_hp or old_hp == "":
                    self.configs[self.open_dropdown]["hp_text"] = str(new_def.get("hp", 100))
                if chosen == "Özel":
                    self.show_custom_editor = True
            self.open_dropdown = -1
            return

        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            cx = WIDTH // 2
            add_x = cx - 200

            # "Geri" button (top right)
            if WIDTH - 100 <= mx <= WIDTH - 20 and 12 <= my <= 44:
                self.state = "main_menu"
                return

            # "Top Ekle" button
            if add_x <= mx <= add_x + 140 and add_y <= my <= add_y + 32:
                first_type = TYPE_NAMES[0]
                self.configs.append({"type": first_type,
                                     "hp_text": str(TYPE_DEFS[first_type]["hp"])})
                return

            # "Rastgele Ekle" button
            rbx = add_x + 155
            if rbx <= mx <= rbx + 130 and add_y <= my <= add_y + 32:
                try:
                    n = max(1, min(50, int(self.random_count_text)))
                except ValueError:
                    n = 5
                choices = [t for t in TYPE_NAMES if t != "Özel"]
                for _ in range(n):
                    tn = random.choice(choices)
                    self.configs.append({"type": tn,
                                         "hp_text": str(TYPE_DEFS[tn]["hp"])})
                return

            # Random count input
            rcx = add_x + 295
            if rcx <= mx <= rcx + 42 and add_y <= my <= add_y + 32:
                self.focused_input = "random_count"
                return

            # "Her Birinden 1" button
            hbx = add_x + 350
            if hbx <= mx <= hbx + 130 and add_y <= my <= add_y + 32:
                for tn in TYPE_NAMES:
                    if tn != "Özel":
                        self.configs.append({"type": tn,
                                             "hp_text": str(TYPE_DEFS[tn]["hp"])})
                return

            # Config rows (scrolled)
            for i, cfg in enumerate(self.configs):
                ry = rs_y + i * row_h - self.scroll_y
                if ry + row_h < rs_y or ry > bot_y:
                    continue

                row_x = cx - 340
                dbx = row_x + 50

                # Type dropdown button (color dot + name)
                if dbx + 24 <= mx <= dbx + 204 and ry + 5 <= my <= ry + row_h - 5:
                    self.open_dropdown = i
                    return

                # HP input
                hx = dbx + 215
                if hx <= mx <= hx + 80 and ry + 5 <= my <= ry + row_h - 5:
                    self.focused_input = (i, "hp")
                    return

                # Info "?" button
                ibx = hx + 90
                if ibx <= mx <= ibx + 26 and ry + 5 <= my <= ry + row_h - 5:
                    self.info_type = cfg["type"]
                    self.show_info_overlay = True
                    return

                # "Düz" edit button (Özel only)
                if cfg["type"] == "Özel":
                    ebx = ibx + 32
                    if ebx <= mx <= ebx + 38 and ry + 5 <= my <= ry + row_h - 5:
                        self.show_custom_editor = True
                        return

                # "Sil" button
                sx = row_x + 600
                if sx <= mx <= sx + 45 and ry + 5 <= my <= ry + row_h - 5:
                    self.configs.pop(i)
                    if self.open_dropdown == i:
                        self.open_dropdown = -1
                    return

            # ── Bottom toolbar buttons ──
            btn_w = 120
            btn_h = 34
            gap = 8
            r1_y = bot_y + 10

            # Row 1: BAŞLAT | Temizle | Turnuva | Takım Kur | Kaydet | Yükle
            r1_labels = ["BAŞLAT", "Temizle", "Turnuva", "Takım Kur", "Kaydet", "Yükle"]
            total_w = len(r1_labels) * btn_w + (len(r1_labels) - 1) * gap
            r1_x = cx - total_w // 2
            for bi, label in enumerate(r1_labels):
                bx = r1_x + bi * (btn_w + gap)
                if bx <= mx <= bx + btn_w and r1_y <= my <= r1_y + btn_h:
                    if label == "BAŞLAT" and self.configs:
                        self._apply_custom_to_defs()
                        self._go_to_placement()
                        return
                    elif label == "Temizle":
                        self.configs.clear()
                        return
                    elif label == "Turnuva" and len(self.configs) >= 2:
                        self._apply_custom_to_defs()
                        self._init_tournament_setup()
                        return
                    elif label == "Takım Kur" and len(self.configs) >= 4:
                        for idx in range(len(self.configs)):
                            if idx not in self.team_assignments:
                                self.team_assignments[idx] = 1
                        self.show_team_setup = True
                        return
                    elif label == "Kaydet" and self.configs:
                        self.show_save_dialog = True
                        self.save_name_text = ""
                        return
                    elif label == "Yükle":
                        self._load_saved_layouts()
                        self.show_load_dialog = True
                        return

            # Row 2: Options
            r2_y = r1_y + btn_h + 10

            # Arena size -
            if cx - 90 <= mx <= cx - 90 + 28 and r2_y <= my <= r2_y + 30:
                self.arena_size_pct = max(30, self.arena_size_pct - 10)
                return
            # Arena size +
            if cx - 55 <= mx <= cx - 55 + 28 and r2_y <= my <= r2_y + 30:
                self.arena_size_pct = min(110, self.arena_size_pct + 10)
                return

            # Shrink toggle
            if cx + 10 <= mx <= cx + 10 + 140 and r2_y <= my <= r2_y + 30:
                self.arena_shrink_enabled = not self.arena_shrink_enabled
                return

            # Shrink speed ±
            if self.arena_shrink_enabled:
                if cx + 220 <= mx <= cx + 220 + 28 and r2_y <= my <= r2_y + 30:
                    self.arena_shrink_speed = max(1, self.arena_shrink_speed - 1)
                    return
                if cx + 255 <= mx <= cx + 255 + 28 and r2_y <= my <= r2_y + 30:
                    self.arena_shrink_speed = min(30, self.arena_shrink_speed + 1)
                    return

        # Scroll
        if ev.type == pygame.MOUSEBUTTONDOWN:
            if ev.button == 4:
                self.scroll_y = max(0, self.scroll_y - 30)
            elif ev.button == 5:
                max_scroll = max(0, len(self.configs) * self._menu_layout()[5] - (self._menu_layout()[6] - self._menu_layout()[4]))
                self.scroll_y = min(max_scroll, self.scroll_y + 30)

        # Keyboard
        if ev.type == pygame.KEYDOWN:
            if self.focused_input == "random_count":
                if ev.key == pygame.K_BACKSPACE:
                    self.random_count_text = self.random_count_text[:-1]
                elif ev.key == pygame.K_RETURN:
                    self.focused_input = None
                elif ev.unicode.isdigit() and len(self.random_count_text) < 3:
                    self.random_count_text += ev.unicode
            elif isinstance(self.focused_input, tuple):
                idx, field = self.focused_input
                if idx < len(self.configs):
                    txt = self.configs[idx]["hp_text"]
                    if ev.key == pygame.K_BACKSPACE:
                        self.configs[idx]["hp_text"] = txt[:-1]
                    elif ev.key == pygame.K_RETURN:
                        self.focused_input = None
                    elif ev.unicode.isdigit() and len(txt) < 5:
                        self.configs[idx]["hp_text"] += ev.unicode

    def _apply_custom_to_defs(self):
        od = TYPE_DEFS.get("Özel", {})
        old_hp = od.get("hp", 100)
        od["color"] = tuple(self.custom_color)
        for key, label, mn, mx, df in CUSTOM_FIELDS:
            raw = self.custom_values.get(key, str(df))
            try:
                val = float(raw)
                val = clamp(val, mn, mx)
            except ValueError:
                val = df
            if isinstance(df, int) and key not in ("fire_rate", "mass", "lifesteal_ratio",
                                                     "aura_slow", "reflect_chance",
                                                     "parasite_damage_amp",
                                                     "freeze_fire_rate_mult",
                                                     "freeze_bullet_speed_mult",
                                                     "burst_interval", "echo_delay",
                                                     "pounce_damage_mult", "pounce_speed_mult",
                                                     "pounce_cooldown", "beam_duration",
                                                     "beam_dps", "poison_dps", "poison_duration",
                                                     "freeze_duration", "fire_zone_dps",
                                                     "fire_zone_duration", "heal_interval",
                                                     "aura_damage", "shadow_teleport_interval_min",
                                                     "shadow_teleport_interval_max",
                                                     "invis_interval_min", "invis_interval_max",
                                                     "invis_duration", "clone_interval",
                                                     "shield_interval", "shield_duration"):
                val = int(val)
            od[key] = val

        # Attack type mapping
        atk = CUSTOM_ATTACKS[self.custom_attack_idx]
        od.pop("homing", None)
        od.pop("chain", None)
        od.pop("sorcerer", None)
        od.pop("healer", None)
        od.pop("pounce", None)
        od.pop("hunter", None)
        od["impact"] = "normal"

        if atk == "Silahsız":
            od["armed"] = False
            if "bullet_damage" in od:
                od["collision_damage"] = od.get("collision_damage", od["bullet_damage"])
        else:
            od["armed"] = True
            if atk == "Tek (normal)":
                od["fire_type"] = "single"
                od["impact"] = "normal"
            elif atk == "Tek (patlayıcı)":
                od["fire_type"] = "single"
                od["impact"] = "explosive"
            elif atk == "Tek (zehirli)":
                od["fire_type"] = "single"
                od["impact"] = "poison"
            elif atk == "Tek (dondurucu)":
                od["fire_type"] = "single"
                od["impact"] = "freeze"
            elif atk == "Tek (yüzdelik)":
                od["fire_type"] = "single"
                od["impact"] = "percent_hp"
            elif atk == "Tek (parazit)":
                od["fire_type"] = "single"
                od["impact"] = "parasite"
            elif atk == "Takipçi":
                od["fire_type"] = "single"
                od["impact"] = "normal"
                od["homing"] = True
            elif atk == "Rafal":
                od["fire_type"] = "burst"
                od["impact"] = "normal"
            elif atk == "Pompalı":
                od["fire_type"] = "shotgun"
                od["impact"] = "normal"
            elif atk == "Sismik":
                od["fire_type"] = "seismic"
                od["impact"] = "normal"
            elif atk == "Bumerang":
                od["fire_type"] = "boomerang"
                od["impact"] = "normal"
            elif atk == "Işın":
                od["fire_type"] = "beam"
            elif atk == "Meteor":
                od["fire_type"] = "meteor"
            elif atk == "Kanca":
                od["fire_type"] = "hook"
            elif atk == "Yankı":
                od["fire_type"] = "echo"
                od["impact"] = "normal"
            elif atk == "Mıknatıs":
                od["fire_type"] = "magnet_pull"

        # Auto-enable passive ability flags from non-zero field values
        if od.get("heal_amount", 0) > 0:
            od["healer"] = True
        if od.get("chain_count", 0) > 0:
            od["chain"] = True
        if od.get("fire_zone_radius", 0) > 0 and od.get("fire_zone_dps", 0) > 0:
            od["sorcerer"] = True
        if od.get("pounce_damage_mult", 0) > 0:
            od["pounce"] = True

        # Update existing Özel configs HP
        for cfg in self.configs:
            if cfg["type"] == "Özel":
                old_hp_str = str(old_hp)
                if cfg["hp_text"] == "" or cfg["hp_text"] == old_hp_str:
                    cfg["hp_text"] = str(od["hp"])

    # ─────────── SAVE / LOAD LAYOUTS ───────────
    def _save_layout(self, name):
        path = os.path.join(EXE_DIR, "save.json")
        data = {}
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = {}
        data[name] = {
            "configs": self.configs[:],
            "team_mode": self.team_mode,
            "team_count": self.team_count,
            "team_assignments": {str(k): v for k, v in self.team_assignments.items()},
            "arena_size": self.arena_size_pct,
            "shrink": self.arena_shrink_enabled,
            "shrink_speed": self.arena_shrink_speed,
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _load_saved_layouts(self):
        path = os.path.join(EXE_DIR, "save.json")
        self.saved_layouts = []
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                for name, layout in data.items():
                    self.saved_layouts.append((name, layout))
            except Exception:
                pass

    def _apply_layout(self, layout):
        self.configs = layout.get("configs", [])[:]
        self.team_mode = layout.get("team_mode", False)
        self.team_count = layout.get("team_count", 2)
        raw_ta = layout.get("team_assignments", {})
        self.team_assignments = {int(k): v for k, v in raw_ta.items()}
        self.arena_size_pct = min(110, layout.get("arena_size", 100))
        self.arena_shrink_enabled = layout.get("shrink", False)
        self.arena_shrink_speed = layout.get("shrink_speed", 5)

    def _delete_layout(self, name):
        path = os.path.join(EXE_DIR, "save.json")
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                data.pop(name, None)
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception:
                pass

    def _save_dialog_click(self, mx, my):
        dlg_w, dlg_h = 400, 180
        dx = WIDTH // 2 - dlg_w // 2
        dy = HEIGHT // 2 - dlg_h // 2
        # Close
        if not (dx <= mx <= dx + dlg_w and dy <= my <= dy + dlg_h):
            self.show_save_dialog = False
            return
        # Save button
        sbx = dx + dlg_w // 2 - 60
        sby = dy + dlg_h - 50
        if sbx <= mx <= sbx + 120 and sby <= my <= sby + 36:
            name = self.save_name_text.strip()
            if name:
                self._save_layout(name)
                self.show_save_dialog = False
            return

    def _save_dialog_key(self, ev):
        if ev.key == pygame.K_RETURN:
            name = self.save_name_text.strip()
            if name:
                self._save_layout(name)
                self.show_save_dialog = False
        elif ev.key == pygame.K_BACKSPACE:
            self.save_name_text = self.save_name_text[:-1]
        elif ev.key == pygame.K_ESCAPE:
            self.show_save_dialog = False
        elif len(self.save_name_text) < 30 and ev.unicode.isprintable() and ev.unicode:
            self.save_name_text += ev.unicode

    def _load_dialog_click(self, mx, my):
        dlg_w, dlg_h = 450, 400
        dx = WIDTH // 2 - dlg_w // 2
        dy = HEIGHT // 2 - dlg_h // 2
        if not (dx <= mx <= dx + dlg_w and dy <= my <= dy + dlg_h):
            self.show_load_dialog = False
            return
        # Layout entries
        ey = dy + 50
        for i, (name, layout) in enumerate(self.saved_layouts):
            ry = ey + i * 40 - self.load_scroll_y
            if ry < dy + 40 or ry + 35 > dy + dlg_h - 10:
                continue
            # Load button
            lbx = dx + dlg_w - 130
            if lbx <= mx <= lbx + 55 and ry <= my <= ry + 32:
                self._apply_layout(layout)
                self.show_load_dialog = False
                return
            # Delete button
            dbx = lbx + 62
            if dbx <= mx <= dbx + 55 and ry <= my <= ry + 32:
                self._delete_layout(name)
                self._load_saved_layouts()
                return

    # ─────────── TEAM SETUP ───────────
    def _team_setup_click(self, mx, my):
        dlg_w, dlg_h = 500, min(600, HEIGHT - 60)
        dx = WIDTH // 2 - dlg_w // 2
        dy = HEIGHT // 2 - dlg_h // 2

        # Close
        cx_btn = dx + dlg_w - 35
        if cx_btn <= mx <= cx_btn + 25 and dy + 8 <= my <= dy + 33:
            self.show_team_setup = False
            return

        # Team count selector
        for tc in range(2, 5):
            tbx = dx + 60 + (tc - 2) * 80
            if tbx <= mx <= tbx + 60 and dy + 45 <= my <= dy + 75:
                self.team_count = tc
                for k in list(self.team_assignments.keys()):
                    if self.team_assignments[k] > tc:
                        self.team_assignments[k] = 1
                return

        # Ball assignments
        ey = dy + 90
        for i in range(len(self.configs)):
            ry = ey + i * 35
            if ry > dy + dlg_h - 60:
                break
            for t in range(1, self.team_count + 1):
                tbx = dx + 200 + (t - 1) * 60
                if tbx <= mx <= tbx + 50 and ry <= my <= ry + 30:
                    self.team_assignments[i] = t
                    return

        # Confirm
        conf_x = dx + dlg_w // 2 - 130
        conf_y = dy + dlg_h - 50
        if conf_x <= mx <= conf_x + 120 and conf_y <= my <= conf_y + 36:
            teams_used = set(self.team_assignments.values())
            if len(teams_used) >= 2 and len(self.configs) >= 4:
                self.team_mode = True
                self.show_team_setup = False
            return

        # Cancel team (İptal)
        cancel_x = dx + dlg_w // 2 + 10
        cancel_y = dy + dlg_h - 50
        if cancel_x <= mx <= cancel_x + 120 and cancel_y <= my <= cancel_y + 36:
            self.team_mode = False
            self.team_assignments.clear()
            self.show_team_setup = False
            return

    # ─────────── CUSTOM EDITOR ───────────
    def _custom_editor_click(self, mx, my):
        dlg_w = min(650, WIDTH - 40)
        dlg_h = min(700, HEIGHT - 40)
        dx = WIDTH // 2 - dlg_w // 2
        dy = HEIGHT // 2 - dlg_h // 2

        # Close
        if not (dx <= mx <= dx + dlg_w and dy <= my <= dy + dlg_h):
            self.show_custom_editor = False
            return

        # Close X button
        if dx + dlg_w - 35 <= mx <= dx + dlg_w - 10 and dy + 8 <= my <= dy + 33:
            self.show_custom_editor = False
            return

        content_y = dy + 50
        field_h = 32
        vis_top = content_y
        vis_bot = dy + dlg_h - 90

        # Attack type cycling - matches draw: < at dx+165, name at dx+200, > at dx+405
        atk_y = content_y - self.custom_scroll_y
        if vis_top <= atk_y <= vis_bot:
            # "<" button
            if dx + 165 <= mx <= dx + 195 and atk_y <= my <= atk_y + 28:
                self.custom_attack_idx = (self.custom_attack_idx - 1) % len(CUSTOM_ATTACKS)
                self._apply_custom_type_defaults()
                return
            # ">" button
            if dx + 405 <= mx <= dx + 435 and atk_y <= my <= atk_y + 28:
                self.custom_attack_idx = (self.custom_attack_idx + 1) % len(CUSTOM_ATTACKS)
                self._apply_custom_type_defaults()
                return
            # Click on name = cycle forward
            if dx + 200 <= mx <= dx + 400 and atk_y <= my <= atk_y + 28:
                self.custom_attack_idx = (self.custom_attack_idx + 1) % len(CUSTOM_ATTACKS)
                self._apply_custom_type_defaults()
                return

        # Field inputs
        atk = CUSTOM_ATTACKS[self.custom_attack_idx]
        vis_fields = get_visible_custom_fields(atk)
        fy_offset = content_y + field_h + 5
        for fi, (key, label, mn, mx_v, df) in enumerate(vis_fields):
            fy = fy_offset + fi * field_h - self.custom_scroll_y
            if fy < vis_top - field_h or fy > vis_bot:
                continue
            inp_x = dx + 280
            if inp_x <= mx <= inp_x + 100 and fy <= my <= fy + 28:
                self.custom_focus = key
                return

        # RGB sliders
        rgb_y = fy_offset + len(vis_fields) * field_h + 10 - self.custom_scroll_y
        slider_w = dlg_w - 100
        for ci in range(3):
            sy = rgb_y + ci * 35
            if vis_top <= sy <= vis_bot:
                sl_x = dx + 60
                if sl_x <= mx <= sl_x + slider_w and sy <= my <= sy + 25:
                    val = int((mx - sl_x) / slider_w * 255)
                    self.custom_color[ci] = clamp(val, 0, 255)
                    return

        # Confirm
        conf_y = dy + dlg_h - 55
        conf_x = dx + dlg_w // 2 - 60
        if conf_x <= mx <= conf_x + 120 and conf_y <= my <= conf_y + 36:
            self._apply_custom_to_defs()
            self.show_custom_editor = False
            return

    def _custom_editor_scroll(self, ev):
        atk = CUSTOM_ATTACKS[self.custom_attack_idx]
        vis_count = len(get_visible_custom_fields(atk))
        if ev.button == 4:
            self.custom_scroll_y = max(0, self.custom_scroll_y - 25)
        elif ev.button == 5:
            max_s = max(0, (vis_count + 6) * 32 - 400)
            self.custom_scroll_y = min(max_s, self.custom_scroll_y + 25)

    def _custom_editor_key(self, ev):
        if self.custom_focus:
            key = self.custom_focus
            txt = self.custom_values.get(key, "")
            if ev.key == pygame.K_BACKSPACE:
                self.custom_values[key] = txt[:-1]
            elif ev.key == pygame.K_RETURN:
                self.custom_focus = None
            elif ev.key == pygame.K_ESCAPE:
                self.custom_focus = None
            elif ev.key == pygame.K_TAB:
                # Move to next visible field
                atk = CUSTOM_ATTACKS[self.custom_attack_idx]
                vis_fields = get_visible_custom_fields(atk)
                keys = [k for k, *_ in vis_fields]
                if key in keys:
                    idx = keys.index(key)
                    next_idx = (idx + 1) % len(keys)
                    self.custom_focus = keys[next_idx]
            elif ev.unicode and len(txt) < 10:
                if ev.unicode in "0123456789.-":
                    self.custom_values[key] = txt + ev.unicode
        else:
            if ev.key == pygame.K_ESCAPE:
                self.show_custom_editor = False

    def _apply_custom_type_defaults(self):
        """Set type-specific fields to 0/default when they don't apply to current attack type."""
        atk = CUSTOM_ATTACKS[self.custom_attack_idx]

        # Auto-switch collision_damage and bullet_damage based on armed/unarmed
        if atk == "Silahsız":
            self.custom_values["bullet_damage"] = "0"
            if self.custom_values.get("collision_damage", "0") == "0":
                self.custom_values["collision_damage"] = "10"
        else:
            self.custom_values["collision_damage"] = "0"

        # Fields that are only relevant for specific attack types
        specific_fields = {
            "poison_dps": ["Tek (zehirli)"], "poison_duration": ["Tek (zehirli)"],
            "freeze_duration": ["Tek (dondurucu)"],
            "explosion_radius": ["Tek (patlayıcı)"],
            "percent_hp_damage": ["Tek (yüzdelik)"], "percent_hp_kill_threshold": ["Tek (yüzdelik)"],
            "parasite_damage_amp": ["Tek (parazit)"], "parasite_duration": ["Tek (parazit)"],
            "burst_count": ["Rafal"], "burst_interval": ["Rafal"],
            "shotgun_count": ["Pompalı"], "shotgun_spread": ["Pompalı"],
            "wave_damage": ["Sismik"],
            "beam_dps": ["Işın"], "beam_duration": ["Işın"], "beam_range": ["Işın"],
            "meteor_damage": ["Meteor"], "meteor_radius": ["Meteor"],
            "hook_pull_speed": ["Kanca"],
            "magnet_range": ["Mıknatıs"], "magnet_strength": ["Mıknatıs"],
            "magnet_damage": ["Mıknatıs"], "magnet_crush_damage": ["Mıknatıs"],
            "magnet_crush_radius": ["Mıknatıs"],
            "echo_count": ["Yankı"], "echo_delay": ["Yankı"],
            "boomerang_return": ["Bumerang"],

        }
        for key, label, mn, mx_v, df in CUSTOM_FIELDS:
            if key in specific_fields:
                if atk not in specific_fields[key]:
                    # Set to minimum (usually 0) for non-applicable fields
                    self.custom_values[key] = str(mn)
                else:
                    # Restore default for applicable fields
                    self.custom_values[key] = str(df)

        # Reset scroll and unfocus hidden fields when type changes
        self.custom_scroll_y = 0
        vis_keys = {k for k, *_ in get_visible_custom_fields(atk)}
        if self.custom_focus and self.custom_focus not in vis_keys:
            self.custom_focus = None

    # ─────────── DROPDOWN ───────────
    def _dropdown_click(self, mx, my):
        panel_x = WIDTH // 2 - 120
        panel_y = 80
        item_h = 30
        for i, tn in enumerate(TYPE_NAMES):
            iy = panel_y + 5 + i * item_h
            if panel_x <= mx <= panel_x + 240 and iy <= my <= iy + item_h:
                return tn
        return None

    # ─────────── MENU DRAW ───────────
    def _menu_draw(self):
        title_y, circle_cy, circle_r, add_y, rs_y, row_h, bot_y = self._menu_layout()
        cx = WIDTH // 2

        # ── Header bar ──
        pygame.draw.rect(self.screen, (15, 15, 32), (0, 0, WIDTH, 88))
        pygame.draw.line(self.screen, (40, 60, 100), (0, 88), (WIDTH, 88), 1)

        tf = get_font(24)
        tt = tf.render("Oyun Ayarları", True, NEON_CYAN)
        self.screen.blit(tt, (20, 12))

        count_f = get_font(14)
        count_t = count_f.render(f"Toplar: {len(self.configs)}", True, (140, 160, 200))
        self.screen.blit(count_t, (20, 44))

        # Header buttons: Top Ekle | Rastgele Ekle [n] | Geri
        add_x = cx - 200
        draw_button(self.screen, add_x, add_y, 140, 32, "Top Ekle", BTN_CLR, font_size=14)
        draw_button(self.screen, add_x + 155, add_y, 130, 32, "Rastgele Ekle", (50, 130, 90), font_size=14)
        rcx = add_x + 295
        rc_col = (60, 60, 100) if self.focused_input == "random_count" else (35, 35, 60)
        pygame.draw.rect(self.screen, rc_col, (rcx, add_y, 42, 32), border_radius=4)
        pygame.draw.rect(self.screen, (80, 80, 120), (rcx, add_y, 42, 32), 1, border_radius=4)
        rf = get_font(14)
        rt = rf.render(self.random_count_text, True, (220, 220, 230))
        self.screen.blit(rt, (rcx + 21 - rt.get_width() // 2, add_y + 7))

        # "Her Birinden 1" button
        hbx = add_x + 350
        draw_button(self.screen, hbx, add_y, 130, 32, "Her Birinden 1", (90, 70, 130), font_size=12)

        # Back button
        draw_button(self.screen, WIDTH - 100, 12, 80, 32, "Geri", (100, 60, 60), font_size=14)

        # ── Config rows (scrolled, clipped) ──
        clip_rect = pygame.Rect(0, rs_y, WIDTH, bot_y - rs_y)
        self.screen.set_clip(clip_rect)

        if not self.configs:
            ef = get_font(16)
            et = ef.render("Henüz top eklenmedi. Yukarıdan top ekleyerek başlayın.", True, (80, 80, 110))
            self.screen.blit(et, (cx - et.get_width() // 2, rs_y + 60))
        else:
            for i, cfg in enumerate(self.configs):
                ry = rs_y + i * row_h - self.scroll_y
                if ry + row_h < rs_y or ry > bot_y:
                    continue
                row_x = cx - 340

                # Alternating row background
                if i % 2 == 0:
                    pygame.draw.rect(self.screen, (14, 14, 28), (row_x, ry, 700, row_h))
                else:
                    pygame.draw.rect(self.screen, (18, 18, 34), (row_x, ry, 700, row_h))

                # Team color indicator
                if self.team_mode:
                    tid = self.team_assignments.get(i, 1)
                    tc = TEAM_COLORS.get(tid, (100, 100, 100))
                    pygame.draw.rect(self.screen, tc, (row_x, ry, 6, row_h))
                    tn_f = get_font(10)
                    tn_t = tn_f.render(TEAM_NAMES.get(tid, "?"), True, tc)
                    self.screen.blit(tn_t, (row_x + 10, ry + 2))

                # Index
                idx_f = get_font(13)
                idx_t = idx_f.render(f"{i + 1}.", True, (90, 100, 130))
                self.screen.blit(idx_t, (row_x + 8, ry + 12))

                # Type color dot
                dbx = row_x + 50
                c = TYPE_DEFS.get(cfg["type"], {}).get("color", (180, 180, 180))
                pygame.draw.circle(self.screen, c, (dbx + 12, ry + row_h // 2), 7)
                # Type dropdown button
                draw_button(self.screen, dbx + 24, ry + 5, 180, row_h - 10, cfg["type"],
                            (30, 30, 55), font_size=13)

                # HP input
                hx = dbx + 215
                hp_col = (55, 55, 95) if self.focused_input == (i, "hp") else (30, 30, 55)
                pygame.draw.rect(self.screen, hp_col, (hx, ry + 5, 80, row_h - 10), border_radius=4)
                pygame.draw.rect(self.screen, (70, 70, 110), (hx, ry + 5, 80, row_h - 10), 1, border_radius=4)
                hf = get_font(13)
                hp_lbl = hf.render("HP:", True, (110, 120, 150))
                self.screen.blit(hp_lbl, (hx + 4, ry + 12))
                ht = hf.render(cfg["hp_text"], True, (210, 220, 240))
                self.screen.blit(ht, (hx + 30, ry + 12))

                # Info ?
                ibx = hx + 90
                draw_button(self.screen, ibx, ry + 5, 26, row_h - 10, "?", (70, 55, 110), font_size=13)

                # Özel edit
                if cfg["type"] == "Özel":
                    ebx = ibx + 32
                    draw_button(self.screen, ebx, ry + 5, 38, row_h - 10, "Düz", (90, 65, 45), font_size=12)

                # Sil
                sx = row_x + 600
                draw_button(self.screen, sx, ry + 5, 45, row_h - 10, "Sil", (130, 35, 35), font_size=13)

            # Scroll bar
            total = len(self.configs) * row_h
            visible = bot_y - rs_y
            if total > visible:
                ratio = visible / total
                thumb_h = max(20, int(ratio * visible))
                scroll_max = total - visible
                scroll_ratio = self.scroll_y / max(1, scroll_max)
                thumb_y = rs_y + int(scroll_ratio * (visible - thumb_h))
                pygame.draw.rect(self.screen, (40, 40, 70),
                                 (WIDTH - 10, rs_y, 6, visible), border_radius=3)
                pygame.draw.rect(self.screen, (80, 100, 160),
                                 (WIDTH - 10, thumb_y, 6, thumb_h), border_radius=3)

        self.screen.set_clip(None)

        # ── Bottom toolbar ──
        toolbar_y = bot_y
        toolbar_h = HEIGHT - bot_y
        pygame.draw.rect(self.screen, (15, 15, 32), (0, toolbar_y, WIDTH, toolbar_h))
        pygame.draw.line(self.screen, (40, 60, 100), (0, toolbar_y), (WIDTH, toolbar_y), 1)

        btn_w, btn_h, gap = 120, 34, 8

        # Row 1: Main actions
        r1_y = toolbar_y + 10
        r1_btns = [("BAŞLAT", (25, 110, 200)), ("Temizle", (110, 45, 45)),
                    ("Turnuva", (130, 95, 25)), ("Takım Kur", (45, 110, 95)),
                    ("Kaydet", (55, 95, 55)), ("Yükle", (55, 75, 115))]
        total_w = len(r1_btns) * btn_w + (len(r1_btns) - 1) * gap
        r1_x = cx - total_w // 2
        for bi, (label, col) in enumerate(r1_btns):
            bx = r1_x + bi * (btn_w + gap)
            fs = 15 if label == "BAŞLAT" else 13
            draw_button(self.screen, bx, r1_y, btn_w, btn_h, label, col, font_size=fs)

        # Row 2: Options
        r2_y = r1_y + btn_h + 10
        af = get_font(13)

        # Arena size
        at = af.render(f"Arena: %{self.arena_size_pct}", True, (150, 160, 190))
        self.screen.blit(at, (cx - 200, r2_y + 6))
        draw_button(self.screen, cx - 90, r2_y, 28, 30, "-", (90, 55, 55), font_size=14)
        draw_button(self.screen, cx - 55, r2_y, 28, 30, "+", (55, 90, 55), font_size=14)

        # Shrink
        sh_col = (35, 140, 90) if self.arena_shrink_enabled else (60, 60, 80)
        sh_txt = "Küçülme: AÇIK" if self.arena_shrink_enabled else "Küçülme: KAPALI"
        draw_button(self.screen, cx + 10, r2_y, 140, 30, sh_txt, sh_col, font_size=12)
        if self.arena_shrink_enabled:
            st = af.render(f"Hız: {self.arena_shrink_speed}", True, (150, 160, 190))
            self.screen.blit(st, (cx + 160, r2_y + 6))
            draw_button(self.screen, cx + 220, r2_y, 28, 30, "-", (90, 55, 55), font_size=14)
            draw_button(self.screen, cx + 255, r2_y, 28, 30, "+", (55, 90, 55), font_size=14)

        # Hint
        hf = get_font(11)
        ht = hf.render("ESC: Ana Menü  |  F11: Tam Ekran  |  Scroll: Listeyi Kaydır", True, (55, 60, 85))
        self.screen.blit(ht, (cx - ht.get_width() // 2, HEIGHT - 20))

        # ── Overlays ──
        if self.open_dropdown >= 0:
            self._draw_dropdown()
        if self.show_custom_editor:
            self._draw_custom_editor()
        if self.show_team_setup:
            self._draw_team_setup()
        if self.show_info_overlay:
            self._draw_info_overlay()
        if self.show_save_dialog:
            self._draw_save_dialog()
        if self.show_load_dialog:
            self._draw_load_dialog()

    def _draw_dropdown(self):
        panel_x = WIDTH // 2 - 120
        panel_y = 80
        item_h = 30
        panel_h = len(TYPE_NAMES) * item_h + 10
        # Dim behind
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 120))
        self.screen.blit(dim, (0, 0))
        pygame.draw.rect(self.screen, (30, 30, 55), (panel_x, panel_y, 240, panel_h), border_radius=6)
        pygame.draw.rect(self.screen, NEON_CYAN, (panel_x, panel_y, 240, panel_h), 1, border_radius=6)
        nf = get_font(14)
        for i, tn in enumerate(TYPE_NAMES):
            iy = panel_y + 5 + i * item_h
            c = TYPE_DEFS.get(tn, {}).get("color", (180, 180, 180))
            pygame.draw.circle(self.screen, c, (panel_x + 18, iy + 15), 7)
            t = nf.render(tn, True, (220, 220, 230))
            self.screen.blit(t, (panel_x + 32, iy + 5))

    def _draw_custom_editor(self):
        dlg_w = min(650, WIDTH - 40)
        dlg_h = min(700, HEIGHT - 40)
        dx = WIDTH // 2 - dlg_w // 2
        dy = HEIGHT // 2 - dlg_h // 2

        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 160))
        self.screen.blit(dim, (0, 0))
        pygame.draw.rect(self.screen, (25, 25, 45), (dx, dy, dlg_w, dlg_h), border_radius=8)
        pygame.draw.rect(self.screen, ACCENT_GOLD, (dx, dy, dlg_w, dlg_h), 2, border_radius=8)

        # Title
        tf = get_font(20)
        tt = tf.render("Özel Top Editörü", True, ACCENT_GOLD)
        self.screen.blit(tt, (dx + 20, dy + 12))
        # Close X
        draw_button(self.screen, dx + dlg_w - 35, dy + 8, 25, 25, "X", (150, 40, 40))

        content_y = dy + 50
        field_h = 32
        vis_top = content_y
        vis_bot = dy + dlg_h - 90
        nf = get_font(13)
        vf = get_font(14)

        # Clip
        clip = pygame.Rect(dx, vis_top, dlg_w, vis_bot - vis_top)
        self.screen.set_clip(clip)

        # Attack type
        atk_y = content_y - self.custom_scroll_y
        if vis_top - 30 <= atk_y <= vis_bot:
            at = nf.render("Saldırı Türü:", True, (180, 180, 200))
            self.screen.blit(at, (dx + 20, atk_y + 5))
            draw_button(self.screen, dx + 165, atk_y, 30, 28, "<", (80, 80, 120))
            draw_button(self.screen, dx + 200, atk_y, 200, 28,
                        CUSTOM_ATTACKS[self.custom_attack_idx], (45, 45, 80))
            draw_button(self.screen, dx + 405, atk_y, 30, 28, ">", (80, 80, 120))

        # Fields
        atk = CUSTOM_ATTACKS[self.custom_attack_idx]
        vis_fields = get_visible_custom_fields(atk)
        fy_offset = content_y + field_h + 5
        for fi, (key, label, mn, mx_v, df) in enumerate(vis_fields):
            fy = fy_offset + fi * field_h - self.custom_scroll_y
            if fy < vis_top - field_h or fy > vis_bot:
                continue
            lt = nf.render(label, True, (170, 170, 190))
            self.screen.blit(lt, (dx + 20, fy + 5))
            # Range hint
            rng = nf.render(f"[{mn}-{mx_v}]", True, (90, 90, 120))
            self.screen.blit(rng, (dx + 200, fy + 5))
            # Input
            inp_x = dx + 280
            focused = self.custom_focus == key
            ic = (60, 60, 100) if focused else (40, 40, 70)
            pygame.draw.rect(self.screen, ic, (inp_x, fy, 100, 28), border_radius=3)
            pygame.draw.rect(self.screen, (100, 100, 150), (inp_x, fy, 100, 28), 1, border_radius=3)
            val_txt = self.custom_values.get(key, str(df))
            vt = vf.render(val_txt, True, (220, 220, 230))
            self.screen.blit(vt, (inp_x + 5, fy + 4))

        # RGB sliders
        rgb_y = fy_offset + len(vis_fields) * field_h + 10 - self.custom_scroll_y
        slider_w = dlg_w - 100
        rgb_labels = ["R", "G", "B"]
        rgb_colors = [(255, 60, 60), (60, 255, 60), (60, 60, 255)]
        for ci in range(3):
            sy = rgb_y + ci * 35
            if vis_top <= sy <= vis_bot:
                lt = nf.render(rgb_labels[ci], True, rgb_colors[ci])
                self.screen.blit(lt, (dx + 20, sy + 3))
                sl_x = dx + 60
                pygame.draw.rect(self.screen, (40, 40, 60), (sl_x, sy, slider_w, 24), border_radius=3)
                fill_w = int(slider_w * self.custom_color[ci] / 255)
                pygame.draw.rect(self.screen, rgb_colors[ci], (sl_x, sy, fill_w, 24), border_radius=3)
                vt = vf.render(str(self.custom_color[ci]), True, (255, 255, 255))
                self.screen.blit(vt, (sl_x + slider_w + 10, sy + 2))

        # Preview ball
        prev_y = rgb_y + 120
        if vis_top <= prev_y <= vis_bot:
            pf = nf.render("Önizleme:", True, (180, 180, 200))
            self.screen.blit(pf, (dx + 20, prev_y))
            pc = tuple(self.custom_color)
            pr = 20
            pygame.draw.circle(self.screen, pc, (dx + 120, prev_y + 12), pr)
            pygame.draw.circle(self.screen, dim_color(pc, 0.55), (dx + 120, prev_y + 12), pr, 2)

        self.screen.set_clip(None)

        # Confirm
        conf_y = dy + dlg_h - 55
        draw_button(self.screen, dx + dlg_w // 2 - 60, conf_y, 120, 36, "Tamam", (50, 130, 80))

    def _draw_team_setup(self):
        dlg_w, dlg_h = 500, min(600, HEIGHT - 60)
        dx = WIDTH // 2 - dlg_w // 2
        dy = HEIGHT // 2 - dlg_h // 2

        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 160))
        self.screen.blit(dim, (0, 0))
        pygame.draw.rect(self.screen, (25, 25, 45), (dx, dy, dlg_w, dlg_h), border_radius=8)
        pygame.draw.rect(self.screen, NEON_CYAN, (dx, dy, dlg_w, dlg_h), 2, border_radius=8)

        tf = get_font(18)
        tt = tf.render("Takım Kurulumu", True, NEON_CYAN)
        self.screen.blit(tt, (dx + 20, dy + 12))
        draw_button(self.screen, dx + dlg_w - 35, dy + 8, 25, 25, "X", (150, 40, 40))

        nf = get_font(14)
        # Team count
        for tc in range(2, 5):
            tbx = dx + 60 + (tc - 2) * 80
            sel = self.team_count == tc
            col = BTN_CLR if sel else (50, 50, 80)
            draw_button(self.screen, tbx, dy + 45, 60, 28, f"{tc} Takım", col)

        # Assignments
        ey = dy + 90
        for i, cfg in enumerate(self.configs):
            ry = ey + i * 35
            if ry > dy + dlg_h - 60:
                break
            c = TYPE_DEFS.get(cfg["type"], {}).get("color", (180, 180, 180))
            pygame.draw.circle(self.screen, c, (dx + 30, ry + 15), 7)
            nt = nf.render(cfg["type"], True, (200, 200, 210))
            self.screen.blit(nt, (dx + 45, ry + 5))

            assigned = self.team_assignments.get(i, 1)
            for t in range(1, self.team_count + 1):
                tbx = dx + 200 + (t - 1) * 60
                tc = TEAM_COLORS[t] if t in TEAM_COLORS else (150, 150, 150)
                is_sel = assigned == t
                bc = tc if is_sel else (50, 50, 70)
                draw_button(self.screen, tbx, ry, 50, 30, TEAM_NAMES.get(t, "?"), bc)

        # Confirm + Cancel
        conf_x = dx + dlg_w // 2 - 130
        conf_y = dy + dlg_h - 50
        draw_button(self.screen, conf_x, conf_y, 120, 36, "Onayla", (50, 130, 80))
        cancel_x = dx + dlg_w // 2 + 10
        cancel_y = dy + dlg_h - 50
        draw_button(self.screen, cancel_x, cancel_y, 120, 36, "İptal Et", (130, 50, 50))
        if self.team_mode:
            tf2 = get_font(11)
            st = tf2.render("Takım modu aktif", True, (80, 200, 100))
            self.screen.blit(st, (dx + 20, dy + dlg_h - 20))

    def _draw_info_overlay(self):
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 160))
        self.screen.blit(dim, (0, 0))
        dlg_w, dlg_h = 420, 350
        dx = WIDTH // 2 - dlg_w // 2
        dy = HEIGHT // 2 - dlg_h // 2
        pygame.draw.rect(self.screen, (25, 25, 45), (dx, dy, dlg_w, dlg_h), border_radius=8)
        pygame.draw.rect(self.screen, NEON_PURPLE, (dx, dy, dlg_w, dlg_h), 2, border_radius=8)

        tn = self.info_type
        d = TYPE_DEFS.get(tn, {})
        tf = get_font(20)
        tt = tf.render(tn, True, d.get("color", (200, 200, 200)))
        self.screen.blit(tt, (dx + 20, dy + 15))

        # Preview ball
        c = d.get("color", (200, 200, 200))
        r = min(30, d.get("radius", 20))
        pygame.draw.circle(self.screen, c, (dx + dlg_w - 50, dy + 35), r)

        # Description
        desc = TYPE_DESCRIPTIONS.get(tn, "")
        nf = get_font(13)
        wrap_w = dlg_w - 40
        words = desc.split()
        lines = []
        line = ""
        for w in words:
            test = line + (" " if line else "") + w
            if nf.size(test)[0] > wrap_w:
                lines.append(line)
                line = w
            else:
                line = test
        if line:
            lines.append(line)
        for li, ln in enumerate(lines[:8]):
            lt = nf.render(ln, True, (180, 180, 200))
            self.screen.blit(lt, (dx + 20, dy + 55 + li * 20))

        # Basic stats
        sy = dy + 55 + min(8, len(lines)) * 20 + 15
        sf = get_font(12)
        stats_to_show = ["hp", "radius", "speed", "mass", "armed",
                         "fire_rate", "bullet_damage", "bullet_speed", "fire_range"]
        for si, sk in enumerate(stats_to_show):
            if sk in d:
                label = STAT_DISPLAY.get(sk, sk)
                val = format_stat_value(sk, d[sk])
                st = sf.render(f"{label}: {val}", True, (150, 150, 170))
                col_x = dx + 20 + (si % 2) * 200
                col_y = sy + (si // 2) * 18
                self.screen.blit(st, (col_x, col_y))

    def _draw_save_dialog(self):
        dlg_w, dlg_h = 400, 180
        dx = WIDTH // 2 - dlg_w // 2
        dy = HEIGHT // 2 - dlg_h // 2
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 160))
        self.screen.blit(dim, (0, 0))
        pygame.draw.rect(self.screen, (25, 25, 45), (dx, dy, dlg_w, dlg_h), border_radius=8)
        pygame.draw.rect(self.screen, NEON_GREEN, (dx, dy, dlg_w, dlg_h), 2, border_radius=8)
        tf = get_font(18)
        tt = tf.render("Layout Kaydet", True, NEON_GREEN)
        self.screen.blit(tt, (dx + 20, dy + 15))
        nf = get_font(14)
        nt = nf.render("İsim:", True, (180, 180, 200))
        self.screen.blit(nt, (dx + 20, dy + 60))
        pygame.draw.rect(self.screen, (50, 50, 80), (dx + 80, dy + 55, 280, 32), border_radius=4)
        pygame.draw.rect(self.screen, (120, 120, 160), (dx + 80, dy + 55, 280, 32), 1, border_radius=4)
        st = nf.render(self.save_name_text, True, (230, 230, 240))
        self.screen.blit(st, (dx + 88, dy + 62))
        draw_button(self.screen, dx + dlg_w // 2 - 60, dy + dlg_h - 50, 120, 36, "Kaydet", (50, 130, 80))

    def _draw_load_dialog(self):
        dlg_w, dlg_h = 450, 400
        dx = WIDTH // 2 - dlg_w // 2
        dy = HEIGHT // 2 - dlg_h // 2
        dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 160))
        self.screen.blit(dim, (0, 0))
        pygame.draw.rect(self.screen, (25, 25, 45), (dx, dy, dlg_w, dlg_h), border_radius=8)
        pygame.draw.rect(self.screen, NEON_CYAN, (dx, dy, dlg_w, dlg_h), 2, border_radius=8)
        tf = get_font(18)
        tt = tf.render("Layout Yükle", True, NEON_CYAN)
        self.screen.blit(tt, (dx + 20, dy + 15))

        if not self.saved_layouts:
            nf = get_font(14)
            nt = nf.render("Kayıtlı layout yok.", True, (140, 140, 160))
            self.screen.blit(nt, (dx + 20, dy + 60))
        else:
            nf = get_font(14)
            ey = dy + 50
            clip = pygame.Rect(dx, ey, dlg_w, dlg_h - 60)
            self.screen.set_clip(clip)
            for i, (name, layout) in enumerate(self.saved_layouts):
                ry = ey + i * 40 - self.load_scroll_y
                if ry < ey - 40 or ry > dy + dlg_h:
                    continue
                nt = nf.render(name, True, (200, 200, 220))
                self.screen.blit(nt, (dx + 20, ry + 8))
                cnt = len(layout.get("configs", []))
                ct = nf.render(f"({cnt} top)", True, (120, 120, 150))
                self.screen.blit(ct, (dx + 200, ry + 8))
                lbx = dx + dlg_w - 130
                draw_button(self.screen, lbx, ry, 55, 32, "Yükle", (50, 100, 130))
                draw_button(self.screen, lbx + 62, ry, 55, 32, "Sil", (130, 50, 50))
            self.screen.set_clip(None)

    # ═══════════════════════════════════════════════════════════════
    #  PLACEMENT
    # ═══════════════════════════════════════════════════════════════
    def _go_to_placement(self):
        global ARENA_CX, ARENA_CY, ARENA_RADIUS
        ARENA_CX = WIDTH // 2
        ARENA_CY = HEIGHT // 2
        base_r = min(WIDTH, HEIGHT) // 2 - 60
        ARENA_RADIUS = int(base_r * self.arena_size_pct / 100)
        self.place_balls = []
        for i, cfg in enumerate(self.configs):
            tn = cfg["type"]
            try:
                hp_val = max(1, int(cfg["hp_text"]))
            except ValueError:
                hp_val = TYPE_DEFS.get(tn, {}).get("hp", 100)
            if self.team_mode:
                tid = self.team_assignments.get(i, 1)
            else:
                tid = i + 1
            self.place_balls.append({
                "type": tn, "hp": hp_val, "x": None, "y": None,
                "placed": False, "team_id": tid
            })
        self.place_idx = 0
        self.dragging = False
        self.state = "placement"

    def _placement_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos
            # Start button
            all_placed = all(pb["placed"] for pb in self.place_balls)
            if all_placed:
                sx = WIDTH // 2 - 60
                sy = HEIGHT - 55
                if sx <= mx <= sx + 120 and sy <= my <= sy + 40:
                    self._start_simulation()
                    return

            # Back button
            bx = 20
            by = HEIGHT - 55
            if bx <= mx <= bx + 80 and by <= my <= by + 40:
                self._reset_to_menu()
                return

            # Click on placed ball to re-drag
            for i, pb in enumerate(self.place_balls):
                if pb["placed"] and pb["x"] is not None:
                    if dist(mx, my, pb["x"], pb["y"]) < TYPE_DEFS.get(pb["type"], {}).get("radius", 20) + 5:
                        self.place_idx = i
                        self.dragging = True
                        return

            # Place current ball
            if self.place_idx < len(self.place_balls):
                pb = self.place_balls[self.place_idx]
                r = TYPE_DEFS.get(pb["type"], {}).get("radius", 20)
                if in_arena(mx, my, r):
                    pb["x"], pb["y"] = float(mx), float(my)
                    pb["placed"] = True
                    self.dragging = True

        elif ev.type == pygame.MOUSEMOTION and self.dragging:
            mx, my = ev.pos
            pb = self.place_balls[self.place_idx]
            r = TYPE_DEFS.get(pb["type"], {}).get("radius", 20)
            da = dist(mx, my, ARENA_CX, ARENA_CY)
            if da + r <= ARENA_RADIUS:
                pb["x"], pb["y"] = float(mx), float(my)
            else:
                if da > 0:
                    pb["x"] = ARENA_CX + (mx - ARENA_CX) / da * (ARENA_RADIUS - r)
                    pb["y"] = ARENA_CY + (my - ARENA_CY) / da * (ARENA_RADIUS - r)

        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            if self.dragging:
                self.dragging = False
                # Auto advance
                for j in range(len(self.place_balls)):
                    ni = (self.place_idx + 1 + j) % len(self.place_balls)
                    if not self.place_balls[ni]["placed"]:
                        self.place_idx = ni
                        break

    def _placement_draw(self):
        self.screen.fill(BG)

        # Arena
        pygame.draw.circle(self.screen, (20, 20, 38), (ARENA_CX, ARENA_CY), ARENA_RADIUS)
        for ring_r in range(80, ARENA_RADIUS, 80):
            pygame.draw.circle(self.screen, (30, 30, 50), (ARENA_CX, ARENA_CY), ring_r, 1)
        pygame.draw.line(self.screen, (35, 35, 55), (ARENA_CX - 10, ARENA_CY), (ARENA_CX + 10, ARENA_CY))
        pygame.draw.line(self.screen, (35, 35, 55), (ARENA_CX, ARENA_CY - 10), (ARENA_CX, ARENA_CY + 10))
        pygame.draw.circle(self.screen, NEON_CYAN, (ARENA_CX, ARENA_CY), ARENA_RADIUS, 2)
        pygame.draw.circle(self.screen, (40, 80, 120), (ARENA_CX, ARENA_CY), ARENA_RADIUS + 3, 1)

        nf = get_font(12)
        # Placed balls
        for i, pb in enumerate(self.place_balls):
            if not pb["placed"] or pb["x"] is None:
                continue
            ix, iy = int(pb["x"]), int(pb["y"])
            d = TYPE_DEFS.get(pb["type"], {})
            c = d.get("color", (180, 180, 180))
            r = d.get("radius", 20)
            if self.team_mode:
                c = TEAM_COLORS.get(pb["team_id"], c)
            if i == self.place_idx:
                pygame.draw.circle(self.screen, ACCENT_GOLD, (ix, iy), r + 5, 2)
            pygame.draw.circle(self.screen, c, (ix, iy), r)
            pygame.draw.circle(self.screen, dim_color(c, 0.55), (ix, iy), r, 2)
            nt = nf.render(pb["type"], True, (220, 220, 230))
            self.screen.blit(nt, (ix - nt.get_width() // 2, iy + r + 6))
            ht = nf.render(str(pb["hp"]), True, text_color_for(c))
            self.screen.blit(ht, (ix - ht.get_width() // 2, iy - ht.get_height() // 2))

        # Ghost preview
        if self.place_idx < len(self.place_balls):
            pb = self.place_balls[self.place_idx]
            if not pb["placed"] and not self.dragging:
                mx, my = pygame.mouse.get_pos()
                d = TYPE_DEFS.get(pb["type"], {})
                c = d.get("color", (180, 180, 180))
                if self.team_mode:
                    c = TEAM_COLORS.get(pb["team_id"], c)
                r = d.get("radius", 20)
                ghost = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(ghost, (*c, 80), (r + 2, r + 2), r)
                self.screen.blit(ghost, (mx - r - 2, my - r - 2))

        # Info text
        if self.place_idx < len(self.place_balls):
            pb = self.place_balls[self.place_idx]
            placed_count = sum(1 for p in self.place_balls if p["placed"])
            total = len(self.place_balls)
            info = f"Yerleştir: {pb['type']} ({placed_count}/{total})"
            tf = get_font(16)
            tt = tf.render(info, True, (200, 200, 220))
            self.screen.blit(tt, (WIDTH // 2 - tt.get_width() // 2, 15))

        # Right side list
        rx = WIDTH - 200
        lf = get_font(12)
        for i, pb in enumerate(self.place_balls):
            ry = 60 + i * 22
            d = TYPE_DEFS.get(pb["type"], {})
            c = d.get("color", (180, 180, 180))
            if self.team_mode:
                c = TEAM_COLORS.get(pb["team_id"], c)
            pygame.draw.circle(self.screen, c, (rx + 8, ry + 6), 5)
            mark = "+" if pb["placed"] else "-"
            lt = lf.render(f"{mark} {pb['type']}", True, (180, 180, 200))
            self.screen.blit(lt, (rx + 20, ry))

        # Buttons
        all_placed = all(pb["placed"] for pb in self.place_balls)
        if all_placed and self.place_balls:
            draw_button(self.screen, WIDTH // 2 - 60, HEIGHT - 55, 120, 40, "Başlat", (40, 160, 80))
        draw_button(self.screen, 20, HEIGHT - 55, 80, 40, "Geri", (120, 60, 60))

    # ═══════════════════════════════════════════════════════════════
    #  SIMULATION START
    # ═══════════════════════════════════════════════════════════════
    def _start_simulation(self):
        global ARENA_CX, ARENA_CY, ARENA_RADIUS
        # Shift arena left for panel
        ARENA_CX = (WIDTH - PANEL_WIDTH) // 2
        ARENA_CY = HEIGHT // 2
        base_r = min(WIDTH - PANEL_WIDTH, HEIGHT) // 2 - 60
        ARENA_RADIUS = int(base_r * self.arena_size_pct / 100)
        self.arena_original_radius = ARENA_RADIUS

        self.balls.clear()
        self.bullets.clear()
        self.waves.clear()
        self.particles.clear()
        self.explosion_rings.clear()
        self.fire_zones.clear()
        self.chain_bolts.clear()
        self.beams.clear()
        self.meteors.clear()
        self.hooks.clear()
        self.magnet_pulses.clear()
        self.sim_timer = 0.0
        self.paused = False
        self.panel_scroll_y = 0

        # Offset for arena shift
        old_cx = WIDTH // 2
        shift_x = ARENA_CX - old_cx

        for pb in self.place_balls:
            if not pb["placed"]:
                continue
            tn = pb["type"]
            b = Ball(tn, pb["hp"], pb["team_id"])
            b.x = pb["x"] + shift_x
            b.y = pb["y"]
            if self.team_mode:
                b.color = TEAM_COLORS.get(pb["team_id"], b.color)
            # Clamp inside arena
            da = dist(b.x, b.y, ARENA_CX, ARENA_CY)
            if da + b.radius > ARENA_RADIUS:
                if da > 0:
                    b.x = ARENA_CX + (b.x - ARENA_CX) / da * (ARENA_RADIUS - b.radius - 2)
                    b.y = ARENA_CY + (b.y - ARENA_CY) / da * (ARENA_RADIUS - b.radius - 2)
            b.give_random_velocity()
            b.evolution_enabled_ref = self.evolution_enabled
            self.balls.append(b)

            # Sevgililer: spawn back (healer) ball paired with front ball
            if tn == "Sevgililer":
                lover_d = TYPE_DEFS.get("Sevgililer", {})
                back_hp = lover_d.get("lover_back_hp", 80)
                back = Ball("Sevgililer", back_hp, pb["team_id"])
                back.is_lover_back = True
                back.radius = lover_d.get("lover_back_radius", 28)
                back.base_radius = back.radius
                back.color = lover_d.get("lover_back_color", (255, 160, 200))
                back.armed = False  # back ball doesn't shoot enemies
                back.display_name = "Sevgili♡"
                # Position behind front ball
                back.x = b.x - 60
                back.y = b.y
                da2 = dist(back.x, back.y, ARENA_CX, ARENA_CY)
                if da2 + back.radius > ARENA_RADIUS:
                    if da2 > 0:
                        back.x = ARENA_CX + (back.x - ARENA_CX) / da2 * (ARENA_RADIUS - back.radius - 2)
                        back.y = ARENA_CY + (back.y - ARENA_CY) / da2 * (ARENA_RADIUS - back.radius - 2)
                back.give_random_velocity()
                back.evolution_enabled_ref = self.evolution_enabled
                # Link them
                b.lover_partner = back
                back.lover_partner = b
                pair_id = b.uid
                b.lover_pair_id = pair_id
                back.lover_pair_id = pair_id
                self.balls.append(back)

        self.state = "sim"

    # ═══════════════════════════════════════════════════════════════
    #  SIMULATION UPDATE
    # ═══════════════════════════════════════════════════════════════
    def _sim_event(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_p:
                self.paused = not self.paused
        if ev.type == pygame.MOUSEBUTTONDOWN:
            mx, my = ev.pos
            px = WIDTH - PANEL_WIDTH
            # "Bitir" button in panel header
            bitir_x = px + PANEL_WIDTH - 65
            if bitir_x <= mx <= bitir_x + 55 and 7 <= my <= 37:
                self._end_sim_early()
                return
            # Panel scroll
            if mx >= px:
                if ev.button == 4:
                    self.panel_scroll_y = max(0, self.panel_scroll_y - 25)
                elif ev.button == 5:
                    self.panel_scroll_y += 25

    def _end_sim_early(self):
        if self.tournament_active:
            # Random winner for tournament
            alive_teams = set()
            for b in self.balls:
                if b.alive:
                    alive_teams.add(b.team_id)
            if alive_teams:
                winner_team = random.choice(list(alive_teams))
            else:
                winner_team = 1
            self._tournament_match_end(winner_team)
        else:
            self.winner_text = "ERKEN BİTİRME!"
            self.state = "gameover"

    def _sim_update(self, dt):
        if self.paused:
            return

        # Arena shrink
        global ARENA_RADIUS
        if self.arena_shrink_enabled:
            min_r = int(self.arena_original_radius * self.arena_min_ratio)
            ARENA_RADIUS = max(min_r, ARENA_RADIUS - self.arena_shrink_speed * dt)
            # Push balls inside
            for b in self.balls:
                if not b.alive:
                    continue
                da = dist(b.x, b.y, ARENA_CX, ARENA_CY)
                if da + b.radius > ARENA_RADIUS:
                    if da > 0:
                        b.x = ARENA_CX + (b.x - ARENA_CX) / da * (ARENA_RADIUS - b.radius - 1)
                        b.y = ARENA_CY + (b.y - ARENA_CY) / da * (ARENA_RADIUS - b.radius - 1)

        new_balls = []

        # Update balls
        for b in self.balls:
            if b.alive:
                b.update(dt, self.balls, self.bullets, self.waves, self.particles,
                         new_balls, self.explosion_rings, self.fire_zones,
                         self.beams, self.meteors, self.hooks, self.magnet_pulses,
                         self.chain_bolts)

        # Update bullets
        for bul in self.bullets:
            if bul.alive:
                bul.update(dt, self.balls, self.particles)

        # Update waves
        for w in self.waves:
            w.update(dt, self.balls, self.particles)

        # Update beams
        for bm in list(self.beams):
            bm.update(dt, self.particles)
            if not bm.alive:
                self.beams.remove(bm)

        # Update fire zones
        for fz in self.fire_zones:
            fz.update(dt, self.balls, self.particles)

        # Update meteors
        for ms in list(self.meteors):
            ms.update(dt, self.balls, self.particles, self.explosion_rings)
            if not ms.alive:
                self.meteors.remove(ms)

        # Update hooks
        for hk in list(self.hooks):
            hk.update(dt, self.particles)
            if not hk.alive:
                self.hooks.remove(hk)

        # Update magnet pulses
        for mp in list(self.magnet_pulses):
            mp.update(dt, self.balls, self.particles)
            if not mp.alive:
                self.magnet_pulses.remove(mp)

        # Update explosion rings
        for er in list(self.explosion_rings):
            er.update(dt)
            if not er.alive:
                self.explosion_rings.remove(er)

        # Update particles
        for p in list(self.particles):
            p.update(dt)
            if p.life <= 0:
                self.particles.remove(p)

        # Update chain bolts
        for cb in list(self.chain_bolts):
            cb.update(dt)
            if not cb.alive:
                self.chain_bolts.remove(cb)

        # ── Heal Bullet-Ally collisions ──
        for bul in self.bullets:
            if not bul.alive or bul.impact != "heal":
                continue
            for b in self.balls:
                if not b.alive or b.team_id != bul.owner_team:
                    continue
                owner = bul.extra.get("owner_ball") if bul.extra else None
                if owner and b.uid == owner.uid:
                    continue
                d = dist(bul.x, bul.y, b.x, b.y)
                if d < bul.radius + b.radius:
                    heal = bul.damage
                    b.hp = min(b.max_hp, b.hp + heal)
                    bul.alive = False
                    spawn_particles(self.particles, b.x, b.y,
                                    (100, 255, 150), 12, (30, 90), (0.2, 0.4), 4)
                    spawn_particles(self.particles, b.x, b.y,
                                    (255, 150, 210), 8, (20, 60), (0.15, 0.3), 3)
                    play_snd(SND_HIT)
                    break

        # ── Bullet-Ball collisions ──
        for bul in self.bullets:
            if not bul.alive or bul.impact == "heal":
                continue
            for b in self.balls:
                if not b.alive or b.team_id == bul.owner_team:
                    continue
                if b.invisible:
                    continue
                d = dist(bul.x, bul.y, b.x, b.y)
                if d < bul.radius + b.radius:
                    # Boomerang: don't die on hit, track hit_ids
                    if bul.is_boomerang:
                        if b.uid in bul.hit_ids:
                            continue
                        bul.hit_ids.add(b.uid)
                    else:
                        bul.alive = False

                    # Kaleci reflection
                    if b.defs.get("reflect_chance", 0) > 0 and not b.is_clone:
                        if random.random() < b.defs.get("reflect_chance", 0.35):
                            # Reflect bullet back
                            rb = Bullet(b.x, b.y, -bul.vx, -bul.vy, bul.damage,
                                        b.team_id, bul.impact, b.color, radius=bul.radius,
                                        extra=bul.extra)
                            self.bullets.append(rb)
                            spawn_particles(self.particles, b.x, b.y, (255, 255, 120), 8,
                                            (40, 100), (0.1, 0.2), 3)
                            play_snd(SND_HIT)
                            continue

                    owner_ball = bul.extra.get("owner_ball") if bul.extra else None
                    actual_damage = bul.damage

                    # Impact type handling
                    if bul.impact == "normal":
                        b.take_damage(actual_damage)
                    elif bul.impact == "explosive":
                        b.take_damage(actual_damage)
                        er = bul.extra.get("explosion_radius", 80) if bul.extra else 80
                        self.explosion_rings.append(ExplosionRing(bul.x, bul.y, er))
                        for ob in self.balls:
                            if ob.alive and ob.team_id != bul.owner_team and ob.uid != b.uid:
                                dd = dist(bul.x, bul.y, ob.x, ob.y)
                                if dd < er + ob.radius:
                                    splash = actual_damage * max(0.2, 1 - dd / er)
                                    ob.take_damage(splash)
                        play_snd(SND_HIT)
                    elif bul.impact == "poison":
                        b.take_damage(actual_damage)
                        pdps = bul.extra.get("poison_dps", 4) if bul.extra else 4
                        pdur = bul.extra.get("poison_duration", 2.5) if bul.extra else 2.5
                        b.apply_poison(pdps, pdur)
                    elif bul.impact == "freeze":
                        b.take_damage(actual_damage)
                        fdur = bul.extra.get("freeze_duration", 1.2) if bul.extra else 1.2
                        b.apply_freeze(fdur)
                    elif bul.impact == "fire_zone":
                        b.take_damage(actual_damage)
                        fzr = bul.extra.get("fire_zone_radius", 60) if bul.extra else 60
                        fzdps = bul.extra.get("fire_zone_dps", 8) if bul.extra else 8
                        fzdur = bul.extra.get("fire_zone_duration", 3.0) if bul.extra else 3.0
                        fz = FireZone(bul.x, bul.y, fzr, fzdps, fzdur, bul.owner_team)
                        self.fire_zones.append(fz)
                    elif bul.impact == "percent_hp":
                        # Ruhçu: damage = target's current HP * percent / 100
                        pct = bul.extra.get("percent_hp_damage", 50) if bul.extra else 50
                        threshold = bul.extra.get("percent_hp_kill_threshold", 3) if bul.extra else 3
                        if b.hp <= threshold:
                            b.take_damage(b.hp + 1)  # Kill
                        else:
                            pct_dmg = b.hp * (pct / 100.0)
                            b.take_damage(pct_dmg)
                    elif bul.impact == "parasite":
                        b.take_damage(actual_damage)
                        p_amp = bul.extra.get("parasite_damage_amp", 1.3) if bul.extra else 1.3
                        p_dur = bul.extra.get("parasite_duration", 3.0) if bul.extra else 3.0
                        b.apply_parasite(p_amp, p_dur)

                    # Track actual damage dealt (shield may block)
                    dealt = 0
                    if bul.impact == "normal":
                        dealt = actual_damage if not (b.shield_active) else 0
                    # (for other impacts, dealt is tracked via take_damage return above)

                    # Vampir lifesteal — only heal if damage was actually dealt
                    if owner_ball and owner_ball.alive:
                        ls = owner_ball.defs.get("lifesteal_ratio", 0)
                        if ls > 0 and not b.shield_active:
                            heal = actual_damage * ls
                            owner_ball.hp = min(owner_ball.max_hp, owner_ball.hp + heal)

                        # Kill credit
                        if not b.alive:
                            owner_ball.kills += 1

                        # Yıldırım chain
                        if owner_ball.defs.get("chain"):
                            chain_range = owner_ball.defs.get("chain_range", 120)
                            chain_dmg = owner_ball.defs.get("chain_damage", 5)
                            chain_count = owner_ball.defs.get("chain_count", 3)
                            last_x, last_y = b.x, b.y
                            hit_set = {b.uid}
                            for _ in range(chain_count):
                                best_chain = None
                                best_d = chain_range + 1
                                for cb in self.balls:
                                    if cb.alive and cb.team_id != bul.owner_team and cb.uid not in hit_set:
                                        cd = dist(last_x, last_y, cb.x, cb.y)
                                        if cd < best_d:
                                            best_d = cd
                                            best_chain = cb
                                if best_chain:
                                    hit_set.add(best_chain.uid)
                                    best_chain.take_damage(chain_dmg * owner_ball.evo_damage)
                                    self.chain_bolts.append(
                                        ChainBolt(last_x, last_y, best_chain.x, best_chain.y,
                                                  0.35, owner_ball.color))
                                    spawn_particles(self.particles, best_chain.x, best_chain.y,
                                                    (120, 200, 255), 5, (30, 80), (0.1, 0.2), 3)
                                    last_x, last_y = best_chain.x, best_chain.y
                                    if not best_chain.alive:
                                        owner_ball.kills += 1
                                else:
                                    break

                        # Evolution
                        if owner_ball.evolution_enabled_ref:
                            owner_ball.evolve()

                        owner_ball.total_damage_dealt += actual_damage

                        # Kaplan pounce activation: first hit activates pounce
                        if owner_ball.defs.get("pounce") and not owner_ball.pounce_activated:
                            owner_ball.pounce_activated = True
                            owner_ball.pounce_state = "idle"
                            owner_ball.pounce_cooldown_timer = 1.0  # 1s delay

                    # VFX - enhanced bullet impact
                    spawn_particles(self.particles, bul.x, bul.y, bul.color, 14,
                                    (40, 140), (0.12, 0.35), 4)
                    spawn_particles(self.particles, bul.x, bul.y, (255, 255, 220), 6,
                                    (20, 60), (0.05, 0.15), 2)
                    play_snd(SND_HIT)
                    if not bul.is_boomerang:
                        break  # bullet hit one ball, done (boomerang continues)

        # ── Ball-Ball collisions ──
        alive_balls = [b for b in self.balls if b.alive]
        for i in range(len(alive_balls)):
            a = alive_balls[i]
            for j in range(i + 1, len(alive_balls)):
                b2 = alive_balls[j]
                dx = b2.x - a.x
                dy = b2.y - a.y
                d = math.hypot(dx, dy)
                overlap = a.radius + b2.radius - d
                if overlap > 0 and d > 0:
                    nx = dx / d
                    ny = dy / d
                    # Separate
                    total_m = a.mass + b2.mass
                    a_push = overlap * (b2.mass / total_m)
                    b_push = overlap * (a.mass / total_m)
                    a.x -= nx * a_push
                    a.y -= ny * a_push
                    b2.x += nx * b_push
                    b2.y += ny * b_push
                    # Elastic collision
                    restitution = 0.92
                    dvx = a.vx - b2.vx
                    dvy = a.vy - b2.vy
                    dvn = dvx * nx + dvy * ny
                    if dvn > 0:
                        impulse = (1 + restitution) * dvn / total_m
                        a.vx -= impulse * b2.mass * nx
                        a.vy -= impulse * b2.mass * ny
                        b2.vx += impulse * a.mass * nx
                        b2.vy += impulse * a.mass * ny
                    # Collision damage both ways (skip invisible balls)
                    if not b2.invisible:
                        self._apply_collision_damage(a, b2)
                    if not a.invisible:
                        self._apply_collision_damage(b2, a)
                    # Tank knockback
                    if a.defs.get("knockback", 0) > 0 and a.team_id != b2.team_id:
                        kb = a.defs["knockback"]
                        b2.vx += nx * kb * dt * 50
                        b2.vy += ny * kb * dt * 50
                        a.vx -= nx * kb * dt * 10
                        a.vy -= ny * kb * dt * 10
                        a.tank_chase_cd = 2.0
                    if b2.defs.get("knockback", 0) > 0 and b2.team_id != a.team_id:
                        kb = b2.defs["knockback"]
                        a.vx -= nx * kb * dt * 50
                        a.vy -= ny * kb * dt * 50
                        b2.vx += nx * kb * dt * 10
                        b2.vy += ny * kb * dt * 10
                        b2.tank_chase_cd = 2.0
                    # Spark particles
                    cx_p = (a.x + b2.x) / 2
                    cy_p = (a.y + b2.y) / 2
                    spawn_particles(self.particles, cx_p, cy_p, (255, 220, 130), 8,
                                    (30, 100), (0.08, 0.2), 3)
                    spawn_particles(self.particles, cx_p, cy_p, (255, 255, 200), 4,
                                    (15, 50), (0.05, 0.12), 2)

        # ── Death check ──
        for b in self.balls:
            if not b.alive and not b.death_processed:
                b.death_processed = True
                # Big death explosion particles
                spawn_particles(self.particles, b.x, b.y, b.color, 50,
                                (60, 250), (0.3, 0.7), 6)
                spawn_particles(self.particles, b.x, b.y, (255, 255, 200), 20,
                                (30, 120), (0.15, 0.4), 4)
                # Debris ring
                for ang in range(0, 360, 25):
                    rad = math.radians(ang)
                    px = b.x + math.cos(rad) * b.radius
                    py = b.y + math.sin(rad) * b.radius
                    spawn_particles(self.particles, px, py, b.color, 2, (40, 100), (0.2, 0.4), 3)
                self.explosion_rings.append(ExplosionRing(b.x, b.y, b.radius * 2))
                play_snd(SND_DIE)
                # Klonlayıcı death bomb
                if b.type_name == "Klonlayıcı" and not b.is_clone:
                    for ob in self.balls:
                        if ob.alive and ob.uid != b.uid:
                            ob.take_damage(10, bypass_shield=True)
                            spawn_particles(self.particles, ob.x, ob.y, (255, 150, 190), 12,
                                            (40, 120), (0.15, 0.3), 4)

        # Extend with new balls
        self.balls.extend(new_balls)

        # Cleanup
        self.bullets = [bul for bul in self.bullets if bul.alive]
        self.waves = [w for w in self.waves if w.alive]
        self.fire_zones = [fz for fz in self.fire_zones if fz.alive]

        # Win check
        alive_teams = set()
        for b in self.balls:
            if b.alive:
                alive_teams.add(b.team_id)

        if len(alive_teams) <= 1:
            if len(alive_teams) == 1:
                winner_team = alive_teams.pop()
                # Find best name
                winner_balls = [b for b in self.balls if b.alive and b.team_id == winner_team]
                if winner_balls:
                    if self.team_mode:
                        self.winner_text = TEAM_NAMES.get(winner_team, f"Takım {winner_team}") + " KAZANDI!"
                    else:
                        # Sevgililer: if any lover ball survives, credit "Sevgililer"
                        is_lover_win = any(b.lover_pair_id is not None for b in winner_balls)
                        if is_lover_win:
                            self.winner_text = "Sevgililer KAZANDI!"
                        else:
                            self.winner_text = winner_balls[0].type_name + " KAZANDI!"
                else:
                    self.winner_text = "BERABERE!"
            else:
                self.winner_text = "BERABERE!"
                winner_team = 0

            if self.tournament_active:
                self._tournament_match_end(winner_team)
            else:
                self.state = "gameover"

    def _apply_collision_damage(self, attacker, target):
        if attacker.team_id == target.team_id:
            return
        if target.uid in attacker.collision_cds:
            return
        dmg = 0
        if attacker.is_clone:
            dmg = KLON_DEF.get("collision_damage", 2) * attacker.clone_damage_mult
        elif attacker.type_name == "Tank":
            dmg = attacker.defs.get("collision_damage", 15)
        elif attacker.type_name == "Vampir":
            dmg = attacker.defs.get("collision_damage", 10)
        elif attacker.type_name == "Berserker":
            hp_ratio = clamp((attacker.hp - 20) / 80, 0, 1)
            dmg = 20 - 19 * hp_ratio
        elif attacker.type_name == "Klonlayıcı" and not attacker.is_clone:
            dmg = attacker.defs.get("collision_damage", 15)
        elif not attacker.defs.get("armed", True):
            dmg = attacker.defs.get("collision_damage", 5)
        else:
            dmg = attacker.defs.get("collision_damage", 0)
            if dmg == 0:
                return

        if dmg <= 0:
            return

        dmg = int(dmg * attacker.evo_damage)
        attacker.collision_cds[target.uid] = 0.5
        actual = target.take_damage(dmg)
        if not actual:
            return
        play_snd(SND_HIT)
        attacker.total_damage_dealt += actual

        # Vampir lifesteal — only heal on actual damage
        ls = attacker.defs.get("lifesteal_ratio", 0)
        if ls > 0 and attacker.alive:
            attacker.hp = min(attacker.max_hp, attacker.hp + actual * ls)

        # Evolution
        if attacker.evolution_enabled_ref:
            attacker.evolve()

        # Kill credit
        if not target.alive:
            attacker.kills += 1

        # Melee bounce-back: unarmed balls bounce back and go on cooldown after hitting
        if not attacker.defs.get("armed", True) and attacker.team_id != target.team_id:
            dx = attacker.x - target.x
            dy = attacker.y - target.y
            dd = math.hypot(dx, dy)
            if dd > 0:
                bounce_speed = attacker.base_speed * 1.8
                attacker.vx = (dx / dd) * bounce_speed
                attacker.vy = (dy / dd) * bounce_speed
            attacker.melee_state = "cooldown"
            attacker.melee_cooldown_timer = 2.0

        # Kaplan pounce activation on first collision hit
        if attacker.defs.get("pounce") and not attacker.pounce_activated:
            attacker.pounce_activated = True
            attacker.pounce_state = "idle"
            attacker.pounce_cooldown_timer = 1.0

    # ═══════════════════════════════════════════════════════════════
    #  SIMULATION DRAW
    # ═══════════════════════════════════════════════════════════════
    def _sim_draw(self):
        self.screen.fill(BG)

        # Arena background
        pygame.draw.circle(self.screen, (20, 20, 38), (int(ARENA_CX), int(ARENA_CY)), int(ARENA_RADIUS))
        for ring_r in range(80, int(ARENA_RADIUS), 80):
            pygame.draw.circle(self.screen, (30, 30, 50), (int(ARENA_CX), int(ARENA_CY)), ring_r, 1)
        pygame.draw.line(self.screen, (35, 35, 55),
                         (int(ARENA_CX) - 10, int(ARENA_CY)), (int(ARENA_CX) + 10, int(ARENA_CY)))
        pygame.draw.line(self.screen, (35, 35, 55),
                         (int(ARENA_CX), int(ARENA_CY) - 10), (int(ARENA_CX), int(ARENA_CY) + 10))
        border_col = (200, 60, 60) if self.arena_shrink_enabled else NEON_CYAN
        pygame.draw.circle(self.screen, border_col, (int(ARENA_CX), int(ARENA_CY)), int(ARENA_RADIUS), 2)
        pygame.draw.circle(self.screen, dim_color(border_col, 0.5),
                           (int(ARENA_CX), int(ARENA_CY)), int(ARENA_RADIUS) + 3, 1)

        # Draw entities
        for fz in self.fire_zones:
            fz.draw(self.screen)
        for er in self.explosion_rings:
            er.draw(self.screen)
        for w in self.waves:
            w.draw(self.screen)
        for mp in self.magnet_pulses:
            if mp.alive:
                mp.draw(self.screen)
        for ms in self.meteors:
            if ms.alive:
                ms.draw(self.screen)
        for bul in self.bullets:
            if bul.alive:
                bul.draw(self.screen)
        for hk in self.hooks:
            if hk.alive:
                hk.draw(self.screen)
        for bm in self.beams:
            if bm.alive:
                bm.draw(self.screen)
        # Sevgililer love bond lines
        drawn_pairs = set()
        for b in self.balls:
            if b.alive and b.lover_partner and b.lover_partner.alive and b.lover_pair_id:
                if b.lover_pair_id not in drawn_pairs:
                    drawn_pairs.add(b.lover_pair_id)
                    p = b.lover_partner
                    bond_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                    # Semi-transparent line so it doesn't block view
                    pygame.draw.line(bond_surf, (255, 120, 170, 50),
                                     (int(b.x), int(b.y)), (int(p.x), int(p.y)), 2)
                    # Small heart-like dots along the line
                    mx_b = (b.x + p.x) / 2
                    my_b = (b.y + p.y) / 2
                    pygame.draw.circle(bond_surf, (255, 80, 140, 80), (int(mx_b), int(my_b)), 3)
                    self.screen.blit(bond_surf, (0, 0))
        for b in self.balls:
            if b.alive:
                b.draw(self.screen)
        for p in self.particles:
            p.draw(self.screen)
        for cb in self.chain_bolts:
            if cb.alive:
                cb.draw(self.screen)

        # ── HUD Top Bar ──
        hud_h = 44
        hud_surf = pygame.Surface((WIDTH - PANEL_WIDTH, hud_h), pygame.SRCALPHA)
        hud_surf.fill((8, 8, 20, 200))
        self.screen.blit(hud_surf, (0, 0))
        pygame.draw.line(self.screen, (40, 60, 100), (0, hud_h), (WIDTH - PANEL_WIDTH, hud_h), 1)

        alive_count = sum(1 for b in self.balls if b.alive)
        total_count = len(self.balls)
        alive_teams = len(set(b.team_id for b in self.balls if b.alive))
        minutes = int(self.sim_timer) // 60
        seconds = int(self.sim_timer) % 60

        # Time
        tf = get_font(20)
        time_t = tf.render(f"{minutes:02d}:{seconds:02d}", True, NEON_CYAN)
        self.screen.blit(time_t, (15, 10))

        # Alive / Total
        sf = get_font(13)
        at = sf.render(f"Hayatta: {alive_count}/{total_count}", True, (160, 200, 160))
        self.screen.blit(at, (90, 8))

        # Teams
        tt2 = sf.render(f"Takımlar: {alive_teams}", True, (180, 160, 200))
        self.screen.blit(tt2, (90, 24))

        # Arena shrink indicator
        if self.arena_shrink_enabled:
            pct = int(ARENA_RADIUS / max(1, self.arena_original_radius) * 100)
            bar_x, bar_y, bar_w = 240, 10, 80
            pygame.draw.rect(self.screen, (40, 20, 20), (bar_x, bar_y, bar_w, 10), border_radius=3)
            pw = max(1, int(bar_w * pct / 100))
            ac = (200, 60, 60) if pct < 50 else (200, 180, 60)
            pygame.draw.rect(self.screen, ac, (bar_x, bar_y, pw, 10), border_radius=3)
            pct_t = sf.render(f"Arena %{pct}", True, (200, 130, 130))
            self.screen.blit(pct_t, (bar_x, bar_y + 13))

        # Speed / Pause
        center_x = (WIDTH - PANEL_WIDTH) // 2
        if self.paused:
            ps = pygame.Surface((160, 30), pygame.SRCALPHA)
            ps.fill((120, 20, 20, 180))
            self.screen.blit(ps, (center_x - 80, 7))
            pt = sf.render("DURDURULDU (P)", True, (255, 100, 100))
            self.screen.blit(pt, (center_x - pt.get_width() // 2, 12))
        elif self.speed_mult > 1.5:
            ps = pygame.Surface((80, 26), pygame.SRCALPHA)
            ps.fill((60, 50, 10, 180))
            self.screen.blit(ps, (center_x - 40, 9))
            pt = sf.render(">> x2", True, ACCENT_GOLD)
            self.screen.blit(pt, (center_x - pt.get_width() // 2, 12))

        # Controls hint (bottom-left)
        hf = get_font(11)
        ht = hf.render("P: Durdur  |  SPACE: x2 Hız  |  ESC: Menü", True, (50, 55, 80))
        self.screen.blit(ht, (10, HEIGHT - 20))

        # Side panel
        self._draw_side_panel()

    def _draw_side_panel(self):
        px = WIDTH - PANEL_WIDTH

        # Panel background
        pygame.draw.rect(self.screen, PANEL_BG, (px, 0, PANEL_WIDTH, HEIGHT))
        pygame.draw.line(self.screen, (35, 45, 75), (px, 0), (px, HEIGHT), 2)

        # Panel header
        header_h = 44
        pygame.draw.rect(self.screen, (15, 20, 40), (px, 0, PANEL_WIDTH, header_h))
        pygame.draw.line(self.screen, (35, 45, 75), (px, header_h), (px + PANEL_WIDTH, header_h), 1)

        # "Bitir" button in header
        draw_button(self.screen, px + PANEL_WIDTH - 65, 7, 55, 30, "Bitir", (130, 40, 40), font_size=12)

        tf = get_font(14)
        tt = tf.render("Durum Paneli", True, NEON_CYAN)
        self.screen.blit(tt, (px + 10, 13))

        # List original balls (non-clone), grouped by team
        original = [b for b in self.balls if not b.is_clone]
        if self.team_mode:
            original.sort(key=lambda b: (b.team_id, -b.hp))
        else:
            original.sort(key=lambda b: (-b.hp if b.alive else 99999))

        list_top = header_h + 4
        clip = pygame.Rect(px, list_top, PANEL_WIDTH, HEIGHT - list_top)
        self.screen.set_clip(clip)

        y_off = list_top + 2 - self.panel_scroll_y
        current_team = -1
        nf = get_font(11)
        sf = get_font(10)

        for ob in original:
            if self.team_mode and ob.team_id != current_team:
                current_team = ob.team_id
                tn = TEAM_NAMES.get(ob.team_id, f"Takım {ob.team_id}")
                tc = TEAM_COLORS.get(ob.team_id, (180, 180, 180))
                # Team header bar
                pygame.draw.rect(self.screen, dim_color(tc, 0.15), (px + 2, y_off, PANEL_WIDTH - 4, 18))
                tt_team = nf.render(f"── {tn} ──", True, tc)
                self.screen.blit(tt_team, (px + 10, y_off + 2))
                y_off += 20

            # Ball entry
            entry_h = 40
            bx = px + 6
            by = y_off

            # Alternating entry bg
            entry_bg = (14, 14, 30) if (original.index(ob) % 2 == 0) else (18, 18, 36)
            if not ob.alive:
                entry_bg = (20, 12, 12)
            pygame.draw.rect(self.screen, entry_bg, (px + 2, by, PANEL_WIDTH - 4, entry_h - 2),
                             border_radius=3)

            if not ob.alive:
                # Dead indicator
                dc = dim_color(ob.color, 0.3)
                pygame.draw.circle(self.screen, dc, (bx + 10, by + 10), 5)
                pygame.draw.line(self.screen, (180, 50, 50), (bx + 6, by + 6), (bx + 14, by + 14), 2)
                pygame.draw.line(self.screen, (180, 50, 50), (bx + 14, by + 6), (bx + 6, by + 14), 2)
                nt = nf.render(ob.display_name, True, (80, 80, 100))
                self.screen.blit(nt, (bx + 20, by + 3))
                dt_txt = sf.render("ÖLÜ", True, (160, 50, 50))
                self.screen.blit(dt_txt, (bx + 20, by + 18))
                if ob.kills > 0:
                    kt = sf.render(f"K:{ob.kills}", True, (140, 130, 60))
                    self.screen.blit(kt, (px + PANEL_WIDTH - 40, by + 18))
            else:
                c = ob.color
                if self.team_mode:
                    c = TEAM_COLORS.get(ob.team_id, c)
                pygame.draw.circle(self.screen, c, (bx + 10, by + 10), 5)
                # Outline
                pygame.draw.circle(self.screen, bright_color(c, 40), (bx + 10, by + 10), 5, 1)

                nt = nf.render(ob.display_name, True, (200, 205, 215))
                self.screen.blit(nt, (bx + 20, by + 1))

                # HP bar
                bar_w = PANEL_WIDTH - 50
                bar_h = 5
                bar_x = bx + 20
                bar_y = by + 16
                hp_ratio = max(0, ob.hp / ob.max_hp)
                # Bar background
                pygame.draw.rect(self.screen, (30, 30, 45), (bar_x, bar_y, bar_w, bar_h), border_radius=2)
                # Bar fill with gradient color
                if hp_ratio > 0.6:
                    hpc = (40, 200, 80)
                elif hp_ratio > 0.3:
                    hpc = (220, 200, 40)
                else:
                    hpc = (210, 50, 50)
                pygame.draw.rect(self.screen, hpc, (bar_x, bar_y, max(1, int(bar_w * hp_ratio)), bar_h),
                                 border_radius=2)

                # Stats row
                stats_y = by + 24
                hp_txt = sf.render(f"{int(ob.hp)}/{int(ob.max_hp)}", True, (140, 150, 170))
                self.screen.blit(hp_txt, (bx + 20, stats_y))
                stat_x = bx + 100
                if ob.kills > 0:
                    kt = sf.render(f"K:{ob.kills}", True, (200, 180, 70))
                    self.screen.blit(kt, (stat_x, stats_y))
                    stat_x += 40
                if ob.evo_damage > 1.01:
                    ep = int((ob.evo_damage - 1) * 100)
                    et = sf.render(f"+{ep}%", True, NEON_GREEN)
                    self.screen.blit(et, (stat_x, stats_y))

            y_off += entry_h

        self.screen.set_clip(None)

        # Scroll indicator
        total_h = y_off + self.panel_scroll_y - list_top
        visible_h = HEIGHT - list_top
        if total_h > visible_h:
            vis_ratio = visible_h / total_h
            thumb_h = max(20, int(vis_ratio * visible_h))
            scroll_ratio = self.panel_scroll_y / max(1, total_h - visible_h)
            thumb_y = list_top + int(scroll_ratio * (visible_h - thumb_h))
            pygame.draw.rect(self.screen, (35, 40, 60),
                             (WIDTH - 7, list_top, 5, visible_h), border_radius=2)
            pygame.draw.rect(self.screen, (70, 90, 140),
                             (WIDTH - 7, thumb_y, 5, thumb_h), border_radius=2)

    # ═══════════════════════════════════════════════════════════════
    #  GAMEOVER
    # ═══════════════════════════════════════════════════════════════
    def _gameover_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos
            cx, cy = WIDTH // 2, HEIGHT // 2
            box_h = 220
            by = cy - box_h // 2
            btn_x = cx - 80
            btn_y = by + box_h - 65
            if btn_x <= mx <= btn_x + 160 and btn_y <= my <= btn_y + 42:
                self._reset_to_menu()

    def _gameover_draw(self):
        # Semi-transparent overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        cx, cy = WIDTH // 2, HEIGHT // 2

        # Box
        box_w, box_h = 400, 220
        bx = cx - box_w // 2
        by = cy - box_h // 2
        pygame.draw.rect(self.screen, (15, 15, 35), (bx, by, box_w, box_h), border_radius=16)
        pygame.draw.rect(self.screen, NEON_CYAN, (bx, by, box_w, box_h), 2, border_radius=16)

        # Title
        tf = get_font(32)
        tt = tf.render("OYUN BİTTİ", True, NEON_CYAN)
        self.screen.blit(tt, (cx - tt.get_width() // 2, by + 25))

        # Winner
        wf = get_font(22)
        wc = ACCENT_GOLD if "KAZANDI" in self.winner_text else (200, 100, 100)
        wt = wf.render(self.winner_text, True, wc)
        self.screen.blit(wt, (cx - wt.get_width() // 2, by + 80))

        # Button
        draw_button(self.screen, cx - 80, by + box_h - 65, 160, 42, "Menüye Dön", BTN_CLR)

    # ═══════════════════════════════════════════════════════════════
    #  TOURNAMENT
    # ═══════════════════════════════════════════════════════════════
    def _init_tournament_setup(self):
        self.t_configs = []
        for i, cfg in enumerate(self.configs):
            self.t_configs.append({**cfg, "_idx": i})
        self.t_setup_selected = -1
        self.t_setup_scroll = 0
        self.state = "tournament_setup"

    def _tournament_setup_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos
            cx = WIDTH // 2
            # Back
            if 20 <= mx <= 100 and HEIGHT - 55 <= my <= HEIGHT - 15:
                self._reset_to_menu()
                return
            # Shuffle
            if cx - 60 <= mx <= cx + 60 and HEIGHT - 55 <= my <= HEIGHT - 15:
                random.shuffle(self.t_configs)
                return
            # Start
            if cx + 80 <= mx <= cx + 200 and HEIGHT - 55 <= my <= HEIGHT - 15:
                if len(self.t_configs) >= 2:
                    self._generate_bracket_from_setup()
                    self.tournament_active = True
                    self.state = "tournament_bracket"
                return
            # Click on entry to select/swap
            ey = 100
            for i in range(len(self.t_configs)):
                ry = ey + i * 50 - self.t_setup_scroll
                if ry < 80 or ry > HEIGHT - 70:
                    continue
                if cx - 150 <= mx <= cx + 150 and ry <= my <= ry + 45:
                    if self.t_setup_selected < 0:
                        self.t_setup_selected = i
                    else:
                        # Swap
                        self.t_configs[i], self.t_configs[self.t_setup_selected] = \
                            self.t_configs[self.t_setup_selected], self.t_configs[i]
                        self.t_setup_selected = -1
                    return
        if ev.type == pygame.MOUSEBUTTONDOWN:
            if ev.button == 4:
                self.t_setup_scroll = max(0, self.t_setup_scroll - 30)
            elif ev.button == 5:
                self.t_setup_scroll += 30

    def _tournament_setup_draw(self):
        tf = get_font(24)
        tt = tf.render("Turnuva Eşleşmeleri", True, ACCENT_GOLD)
        self.screen.blit(tt, (WIDTH // 2 - tt.get_width() // 2, 20))

        cx = WIDTH // 2
        ey = 100
        nf = get_font(14)
        for i, cfg in enumerate(self.t_configs):
            ry = ey + i * 50 - self.t_setup_scroll
            if ry < 60 or ry > HEIGHT - 70:
                continue
            is_sel = i == self.t_setup_selected
            bg = (50, 50, 90) if is_sel else (30, 30, 55)
            pygame.draw.rect(self.screen, bg, (cx - 150, ry, 300, 45), border_radius=6)
            pygame.draw.rect(self.screen, NEON_CYAN if is_sel else (60, 60, 90),
                             (cx - 150, ry, 300, 45), 1, border_radius=6)
            c = TYPE_DEFS.get(cfg["type"], {}).get("color", (180, 180, 180))
            pygame.draw.circle(self.screen, c, (cx - 130, ry + 22), 8)
            nt = nf.render(f"{i + 1}. {cfg['type']} (HP:{cfg['hp_text']})", True, (220, 220, 230))
            self.screen.blit(nt, (cx - 110, ry + 12))

            # VS marker for pairs
            if i % 2 == 0 and i + 1 < len(self.t_configs):
                vt = nf.render("VS", True, (200, 80, 80))
                self.screen.blit(vt, (cx + 160, ry + 25))

        # Buttons
        draw_button(self.screen, 20, HEIGHT - 55, 80, 40, "Geri", (120, 60, 60))
        draw_button(self.screen, cx - 60, HEIGHT - 55, 120, 40, "Karıştır", (100, 100, 50))
        draw_button(self.screen, cx + 80, HEIGHT - 55, 120, 40, "Başlat", (40, 160, 80))

    def _generate_bracket_from_setup(self):
        n = len(self.t_configs)
        bracket_size = 1
        while bracket_size < n:
            bracket_size *= 2

        entries = list(self.t_configs)
        while len(entries) < bracket_size:
            entries.append(None)

        # Round 1
        r1 = []
        for i in range(0, bracket_size, 2):
            p1 = entries[i]
            p2 = entries[i + 1]
            match = {"p1": p1, "p2": p2, "winner": None, "played": False}
            if p1 is None and p2 is None:
                match["played"] = True
            elif p1 is None:
                match["winner"] = "p2"
                match["played"] = True
            elif p2 is None:
                match["winner"] = "p1"
                match["played"] = True
            r1.append(match)

        self.tournament_rounds = [r1]
        count = len(r1)
        while count > 1:
            count = count // 2
            self.tournament_rounds.append([
                {"p1": None, "p2": None, "winner": None, "played": False}
                for _ in range(count)
            ])

        self.t_round = 0
        self.t_match = 0
        self._propagate_winners()
        self._find_next_match()

    def _propagate_winners(self):
        for r_idx in range(len(self.tournament_rounds) - 1):
            rnd = self.tournament_rounds[r_idx]
            next_rnd = self.tournament_rounds[r_idx + 1]
            for m_idx, match in enumerate(rnd):
                if match["played"] and match["winner"]:
                    next_m = m_idx // 2
                    slot = "p1" if m_idx % 2 == 0 else "p2"
                    winner_cfg = match["p1"] if match["winner"] == "p1" else match["p2"]
                    if next_m < len(next_rnd):
                        next_rnd[next_m][slot] = winner_cfg
                        # Auto-bye
                        nm = next_rnd[next_m]
                        if nm["p1"] is not None and nm["p2"] is None and not nm["played"]:
                            other_feeder = m_idx + 1 if m_idx % 2 == 0 else m_idx - 1
                            if other_feeder < len(rnd) and rnd[other_feeder]["played"] and not rnd[other_feeder]["winner"]:
                                nm["winner"] = "p1"
                                nm["played"] = True
                        elif nm["p2"] is not None and nm["p1"] is None and not nm["played"]:
                            other_feeder = m_idx + 1 if m_idx % 2 == 0 else m_idx - 1
                            if other_feeder < len(rnd) and rnd[other_feeder]["played"] and not rnd[other_feeder]["winner"]:
                                nm["winner"] = "p2"
                                nm["played"] = True

    def _find_next_match(self):
        self.t_champion = None
        for r_idx, rnd in enumerate(self.tournament_rounds):
            for m_idx, match in enumerate(rnd):
                if not match["played"] and match["p1"] is not None and match["p2"] is not None:
                    self.t_round = r_idx
                    self.t_match = m_idx
                    return
        # Only declare champion if ALL matches are played
        all_played = all(m["played"] for rnd in self.tournament_rounds for m in rnd)
        if all_played:
            final = self.tournament_rounds[-1][0]
            if final["winner"]:
                self.t_champion = final["p1"] if final["winner"] == "p1" else final["p2"]

    def _start_tournament_match(self):
        global ARENA_CX, ARENA_CY, ARENA_RADIUS
        match = self.tournament_rounds[self.t_round][self.t_match]
        p1 = match["p1"]
        p2 = match["p2"]
        if not p1 or not p2:
            return

        ARENA_CX = (WIDTH - PANEL_WIDTH) // 2
        ARENA_CY = HEIGHT // 2
        base_r = min(WIDTH - PANEL_WIDTH, HEIGHT) // 2 - 60
        ARENA_RADIUS = int(base_r * self.arena_size_pct / 100)
        self.arena_original_radius = ARENA_RADIUS

        self.balls.clear()
        self.bullets.clear()
        self.waves.clear()
        self.particles.clear()
        self.explosion_rings.clear()
        self.fire_zones.clear()
        self.chain_bolts.clear()
        self.beams.clear()
        self.meteors.clear()
        self.hooks.clear()
        self.magnet_pulses.clear()
        self.sim_timer = 0.0
        self.paused = False
        self.panel_scroll_y = 0
        self.team_mode = False

        try:
            hp1 = max(1, int(p1["hp_text"]))
        except (ValueError, KeyError):
            hp1 = TYPE_DEFS.get(p1["type"], {}).get("hp", 100)
        try:
            hp2 = max(1, int(p2["hp_text"]))
        except (ValueError, KeyError):
            hp2 = TYPE_DEFS.get(p2["type"], {}).get("hp", 100)

        b1 = Ball(p1["type"], hp1, 1)
        b1.x = ARENA_CX - ARENA_RADIUS * 0.4
        b1.y = ARENA_CY
        b1.give_random_velocity()
        b1.evolution_enabled_ref = self.evolution_enabled
        self.balls = [b1]

        # Sevgililer back ball for p1
        if p1["type"] == "Sevgililer":
            ld = TYPE_DEFS.get("Sevgililer", {})
            back1 = Ball("Sevgililer", ld.get("lover_back_hp", 80), 1)
            back1.is_lover_back = True
            back1.radius = ld.get("lover_back_radius", 28)
            back1.base_radius = back1.radius
            back1.color = ld.get("lover_back_color", (255, 160, 200))
            back1.armed = False
            back1.display_name = "Sevgili♡"
            back1.x = b1.x - 60
            back1.y = b1.y
            back1.give_random_velocity()
            back1.evolution_enabled_ref = self.evolution_enabled
            b1.lover_partner = back1
            back1.lover_partner = b1
            pid1 = b1.uid
            b1.lover_pair_id = pid1
            back1.lover_pair_id = pid1
            self.balls.append(back1)

        b2 = Ball(p2["type"], hp2, 2)
        b2.x = ARENA_CX + ARENA_RADIUS * 0.4
        b2.y = ARENA_CY
        b2.give_random_velocity()
        b2.evolution_enabled_ref = self.evolution_enabled
        self.balls.append(b2)

        # Sevgililer back ball for p2
        if p2["type"] == "Sevgililer":
            ld = TYPE_DEFS.get("Sevgililer", {})
            back2 = Ball("Sevgililer", ld.get("lover_back_hp", 80), 2)
            back2.is_lover_back = True
            back2.radius = ld.get("lover_back_radius", 28)
            back2.base_radius = back2.radius
            back2.color = ld.get("lover_back_color", (255, 160, 200))
            back2.armed = False
            back2.display_name = "Sevgili♡"
            back2.x = b2.x + 60
            back2.y = b2.y
            back2.give_random_velocity()
            back2.evolution_enabled_ref = self.evolution_enabled
            b2.lover_partner = back2
            back2.lover_partner = b2
            pid2 = b2.uid
            b2.lover_pair_id = pid2
            back2.lover_pair_id = pid2
            self.balls.append(back2)
        self.state = "sim"

    def _tournament_match_end(self, winner_team):
        match = self.tournament_rounds[self.t_round][self.t_match]
        if winner_team == 1:
            match["winner"] = "p1"
        elif winner_team == 2:
            match["winner"] = "p2"
        else:
            match["winner"] = random.choice(["p1", "p2"])
        match["played"] = True
        self.t_last_round = self.t_round
        self.t_last_match = self.t_match

        self._propagate_winners()
        self._find_next_match()

        if self.t_champion:
            self.state = "tournament_over"
        else:
            self.state = "tournament_match_result"

    def _tournament_bracket_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos
            cx = WIDTH // 2
            # Start next match
            by = HEIGHT - 55
            if cx - 100 <= mx <= cx + 100 and by <= my <= by + 40:
                if self.t_champion:
                    self.state = "tournament_over"
                else:
                    self._start_tournament_match()
                return

    def _tournament_bracket_draw(self):
        # ── Title ──
        tf = get_font(24)
        tt = tf.render("TURNUVA TABLOSU", True, ACCENT_GOLD)
        self.screen.blit(tt, (WIDTH // 2 - tt.get_width() // 2, 12))

        n_rounds = len(self.tournament_rounds)
        if n_rounds == 0:
            return

        # Layout constants
        margin_x = 30
        margin_top = 65
        margin_bot = 70
        gap_x = 24  # horizontal gap between columns for connector lines
        available_w = WIDTH - margin_x * 2
        available_h = HEIGHT - margin_top - margin_bot

        box_w = max(120, min(200, (available_w - gap_x * (n_rounds - 1)) // n_rounds))
        col_step = box_w + gap_x
        # Center the bracket horizontally
        total_w = col_step * n_rounds - gap_x
        start_x = (WIDTH - total_w) // 2

        nf = get_font(13)
        sf = get_font(10)
        line_col = (70, 80, 110)
        line_w = 2

        # Precompute match center Y positions per round
        # Round 0: evenly spaced; subsequent rounds: midpoint of child pair
        r0_count = len(self.tournament_rounds[0])
        box_h_base = min(52, max(36, available_h // max(1, r0_count) - 6))

        match_positions = []  # match_positions[r_idx][m_idx] = (x, y, w, h)
        for r_idx, rnd in enumerate(self.tournament_rounds):
            positions = []
            rx = start_x + r_idx * col_step
            n_matches = len(rnd)
            if r_idx == 0:
                spacing = available_h / max(1, n_matches)
                for m_idx in range(n_matches):
                    cy = margin_top + spacing * m_idx + spacing / 2
                    positions.append((rx, cy - box_h_base / 2, box_w, box_h_base))
            else:
                prev = match_positions[r_idx - 1]
                for m_idx in range(n_matches):
                    child1_idx = m_idx * 2
                    child2_idx = m_idx * 2 + 1
                    if child2_idx < len(prev):
                        cy1 = prev[child1_idx][1] + prev[child1_idx][3] / 2
                        cy2 = prev[child2_idx][1] + prev[child2_idx][3] / 2
                        cy = (cy1 + cy2) / 2
                    elif child1_idx < len(prev):
                        cy = prev[child1_idx][1] + prev[child1_idx][3] / 2
                    else:
                        cy = margin_top + available_h / 2
                    positions.append((rx, cy - box_h_base / 2, box_w, box_h_base))
            match_positions.append(positions)

        # ── Draw connector lines first (behind boxes) ──
        for r_idx in range(n_rounds - 1):
            curr = match_positions[r_idx]
            nxt = match_positions[r_idx + 1]
            for m_idx in range(len(nxt)):
                c1 = m_idx * 2
                c2 = m_idx * 2 + 1
                nx, ny, nw, nh = nxt[m_idx]
                mid_x_right = int(curr[0][0] + curr[0][2]) if curr else int(nx)
                connector_x = int(nx)

                if c1 < len(curr) and c2 < len(curr):
                    _, y1, _, h1 = curr[c1]
                    _, y2, _, h2 = curr[c2]
                    cy1 = int(y1 + h1 / 2)
                    cy2 = int(y2 + h2 / 2)
                    ncy = int(ny + nh / 2)
                    horiz_x = int(curr[c1][0] + curr[c1][2])
                    mid_horiz_x = (horiz_x + connector_x) // 2

                    # Lines from child boxes to vertical bar
                    pygame.draw.line(self.screen, line_col, (horiz_x, cy1), (mid_horiz_x, cy1), line_w)
                    pygame.draw.line(self.screen, line_col, (horiz_x, cy2), (mid_horiz_x, cy2), line_w)
                    # Vertical bar
                    pygame.draw.line(self.screen, line_col, (mid_horiz_x, cy1), (mid_horiz_x, cy2), line_w)
                    # Line to next box
                    pygame.draw.line(self.screen, line_col, (mid_horiz_x, ncy), (connector_x, ncy), line_w)
                elif c1 < len(curr):
                    _, y1, _, h1 = curr[c1]
                    cy1 = int(y1 + h1 / 2)
                    ncy = int(ny + nh / 2)
                    horiz_x = int(curr[c1][0] + curr[c1][2])
                    pygame.draw.line(self.screen, line_col, (horiz_x, cy1), (connector_x, ncy), line_w)

        # ── Draw round labels ──
        for r_idx in range(n_rounds):
            rx = start_x + r_idx * col_step
            rn = self._round_name(r_idx, n_rounds)
            rt = sf.render(rn, True, NEON_CYAN)
            self.screen.blit(rt, (rx + box_w // 2 - rt.get_width() // 2, margin_top - 18))

        # ── Draw match boxes ──
        for r_idx, rnd in enumerate(self.tournament_rounds):
            for m_idx, match in enumerate(rnd):
                bx, by, bw, bh = match_positions[r_idx][m_idx]
                bx, by, bw, bh = int(bx), int(by), int(bw), int(bh)

                is_next = (r_idx == self.t_round and m_idx == self.t_match and not match["played"])
                is_bye_match = (match["p1"] is None or match["p2"] is None) and match["played"]

                # Box background
                if is_next:
                    bg = (25, 45, 65)
                    bc = NEON_CYAN
                    bw_line = 2
                elif match["played"]:
                    bg = (22, 32, 42)
                    bc = (50, 140, 70)
                    bw_line = 1
                else:
                    bg = (28, 28, 44)
                    bc = (55, 55, 80)
                    bw_line = 1

                pygame.draw.rect(self.screen, bg, (bx, by, bw, bh), border_radius=5)
                pygame.draw.rect(self.screen, bc, (bx, by, bw, bh), bw_line, border_radius=5)

                # Divider line
                half_y = by + bh // 2
                pygame.draw.line(self.screen, (50, 50, 70), (bx + 4, half_y), (bx + bw - 4, half_y), 1)

                # Player names
                p1_name = match["p1"]["type"] if match["p1"] else "BYE"
                p2_name = match["p2"]["type"] if match["p2"] else "BYE"

                # Winner highlighting
                w = match.get("winner")
                if w == "p1":
                    p1_col = ACCENT_GOLD
                    p2_col = (90, 90, 110)
                elif w == "p2":
                    p1_col = (90, 90, 110)
                    p2_col = ACCENT_GOLD
                else:
                    p1_col = (210, 210, 225)
                    p2_col = (210, 210, 225)

                if p1_name == "BYE":
                    p1_col = (70, 70, 90)
                if p2_name == "BYE":
                    p2_col = (70, 70, 90)

                # Color dot for actual players
                dot_r = 4
                top_text_y = by + (bh // 2 - nf.get_height()) // 2
                bot_text_y = half_y + (bh // 2 - nf.get_height()) // 2

                if match["p1"] and match["p1"].get("type") in TYPE_DEFS:
                    tc = TYPE_DEFS[match["p1"]["type"]]["color"]
                    pygame.draw.circle(self.screen, tc, (bx + 10, top_text_y + nf.get_height() // 2), dot_r)
                if match["p2"] and match["p2"].get("type") in TYPE_DEFS:
                    tc = TYPE_DEFS[match["p2"]["type"]]["color"]
                    pygame.draw.circle(self.screen, tc, (bx + 10, bot_text_y + nf.get_height() // 2), dot_r)

                text_x = bx + 18
                p1t = nf.render(p1_name, True, p1_col)
                p2t = nf.render(p2_name, True, p2_col)
                self.screen.blit(p1t, (text_x, top_text_y))
                self.screen.blit(p2t, (text_x, bot_text_y))

                # Winner icon (small crown)
                if w == "p1" and p1_name != "BYE":
                    wt = sf.render("*", True, ACCENT_GOLD)
                    self.screen.blit(wt, (bx + bw - 16, top_text_y + 1))
                elif w == "p2" and p2_name != "BYE":
                    wt = sf.render("*", True, ACCENT_GOLD)
                    self.screen.blit(wt, (bx + bw - 16, bot_text_y + 1))

        # ── Bottom button ──
        cx = WIDTH // 2
        if self.t_champion:
            draw_button(self.screen, cx - 100, HEIGHT - 55, 200, 40, "Sonuçları Gör", ACCENT_GOLD)
        else:
            draw_button(self.screen, cx - 100, HEIGHT - 55, 200, 40, "Sonraki Maçı Başlat", (40, 160, 80))

    def _round_name(self, r_idx, n_rounds):
        if r_idx == n_rounds - 1:
            return "Final"
        elif r_idx == n_rounds - 2:
            return "Yarı Final"
        elif r_idx == n_rounds - 3:
            return "Çeyrek Final"
        else:
            return f"{r_idx + 1}. Tur"

    def _tournament_result_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.state = "tournament_bracket"

    def _tournament_result_draw(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))

        match = self.tournament_rounds[self.t_last_round][self.t_last_match]
        p1 = match.get("p1")
        p2 = match.get("p2")
        winner = match.get("winner")
        winner_cfg = match.get(winner) if winner else None

        cx = WIDTH // 2
        cy = HEIGHT // 2

        # Round info
        rf = get_font(16)
        round_names = ["1. Tur", "Çeyrek Final", "Yarı Final", "Final"]
        n_rounds = len(self.tournament_rounds)
        r_name = round_names[min(self.t_last_round, len(round_names) - 1)] if n_rounds <= 4 else f"Tur {self.t_last_round + 1}"
        rt = rf.render(r_name, True, (160, 160, 180))
        self.screen.blit(rt, (cx - rt.get_width() // 2, cy - 110))

        # Title
        tf = get_font(28)
        tt = tf.render("Maç Sonucu", True, ACCENT_GOLD)
        self.screen.blit(tt, (cx - tt.get_width() // 2, cy - 85))

        # Player names with VS
        nf = get_font(20)
        if p1:
            c1 = TYPE_DEFS.get(p1["type"], {}).get("color", (180, 180, 180))
            is_w1 = winner == "p1"
            t1 = nf.render(p1["type"], True, ACCENT_GOLD if is_w1 else (130, 130, 150))
            self.screen.blit(t1, (cx - 150, cy - 30))
            pygame.draw.circle(self.screen, c1, (cx - 170, cy - 18), 12)

        vs = nf.render("VS", True, (200, 80, 80))
        self.screen.blit(vs, (cx - vs.get_width() // 2, cy - 30))

        if p2:
            c2 = TYPE_DEFS.get(p2["type"], {}).get("color", (180, 180, 180))
            is_w2 = winner == "p2"
            t2 = nf.render(p2["type"], True, ACCENT_GOLD if is_w2 else (130, 130, 150))
            self.screen.blit(t2, (cx + 50, cy - 30))
            pygame.draw.circle(self.screen, c2, (cx + 30, cy - 18), 12)

        # Winner announcement
        if winner_cfg:
            wc = TYPE_DEFS.get(winner_cfg["type"], {}).get("color", (255, 215, 0))
            wf = get_font(30)
            wt = wf.render(f"{winner_cfg['type']} KAZANDI!", True, ACCENT_GOLD)
            self.screen.blit(wt, (cx - wt.get_width() // 2, cy + 15))
            pygame.draw.circle(self.screen, wc, (cx - wt.get_width() // 2 - 22, cy + 32), 14)
            # Trophy decoration
            trophy = get_font(26)
            ts = trophy.render("*", True, ACCENT_GOLD)
            self.screen.blit(ts, (cx - wt.get_width() // 2 - 50, cy + 13))
            self.screen.blit(ts, (cx + wt.get_width() // 2 + 28, cy + 13))

        hint = get_font(14)
        ht = hint.render("Devam etmek için tıklayın", True, (140, 140, 160))
        self.screen.blit(ht, (cx - ht.get_width() // 2, cy + 65))

    def _tournament_over_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos
            cx = WIDTH // 2
            # Menüye Dön
            if cx - 80 <= mx <= cx + 80 and HEIGHT // 2 + 80 <= my <= HEIGHT // 2 + 120:
                self._reset_to_menu()
                return
            # Tabloyu Gör
            if cx - 80 <= mx <= cx + 80 and HEIGHT // 2 + 130 <= my <= HEIGHT // 2 + 170:
                self.state = "tournament_bracket"
                return

    def _tournament_over_draw(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        tf = get_font(32)
        tt = tf.render("TURNUVA BİTTİ!", True, ACCENT_GOLD)
        self.screen.blit(tt, (WIDTH // 2 - tt.get_width() // 2, HEIGHT // 2 - 100))

        if self.t_champion:
            champ = self.t_champion
            nf = get_font(26)
            c = TYPE_DEFS.get(champ["type"], {}).get("color", (200, 200, 200))
            pygame.draw.circle(self.screen, c, (WIDTH // 2, HEIGHT // 2 - 20), 30)
            nt = nf.render(f"Şampiyon: {champ['type']}", True, ACCENT_GOLD)
            self.screen.blit(nt, (WIDTH // 2 - nt.get_width() // 2, HEIGHT // 2 + 25))

        cx = WIDTH // 2
        draw_button(self.screen, cx - 80, HEIGHT // 2 + 80, 160, 40, "Menüye Dön", BTN_CLR)
        draw_button(self.screen, cx - 80, HEIGHT // 2 + 130, 160, 40, "Tabloyu Gör", (80, 80, 130))

    # ═══════════════════════════════════════════════════════════════
    #  BALANCE EDITOR (Denge Ayarı)
    # ═══════════════════════════════════════════════════════════════
    def _balance_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            mx, my = ev.pos

            # Type selector tabs
            tab_y = 10
            tab_h = 30
            tab_w = 90
            all_types = list(TYPE_NAMES) + ["KLON"]
            tab_x_start = 10
            for i, tn in enumerate(all_types):
                tx = tab_x_start + (i % 8) * (tab_w + 5)
                ty = tab_y + (i // 8) * (tab_h + 5)
                if tx <= mx <= tx + tab_w and ty <= my <= ty + tab_h:
                    self._apply_balance_edit()
                    self.balance_type_idx = i
                    self.balance_scroll_y = 0
                    self.balance_focus = None
                    return

            # Back button
            if WIDTH - 90 <= mx <= WIDTH - 10 and 10 <= my <= 45:
                self._apply_balance_edit()
                self._reset_to_menu()
                return

            # Save button
            if WIDTH - 200 <= mx <= WIDTH - 110 and 10 <= my <= 45:
                self._apply_balance_edit()
                self._save_balance()
                return

            # Reset button
            if WIDTH - 310 <= mx <= WIDTH - 220 and 10 <= my <= 45:
                self._reset_balance()
                return

            # Stat fields
            stats_y = 110 + max(0, len(all_types) // 8) * 35
            field_h = 34
            for si, (key, val) in enumerate(self._get_current_balance_stats()):
                fy = stats_y + si * field_h - self.balance_scroll_y
                if fy < stats_y - 10 or fy > HEIGHT - 20:
                    continue
                inp_x = 300
                if inp_x <= mx <= inp_x + 120 and fy <= my <= fy + 28:
                    self._apply_balance_edit()
                    self.balance_focus = key
                    self.balance_edit_text = str(val)
                    return

        if ev.type == pygame.MOUSEBUTTONDOWN:
            if ev.button == 4:
                self.balance_scroll_y = max(0, self.balance_scroll_y - 25)
            elif ev.button == 5:
                self.balance_scroll_y += 25

        if ev.type == pygame.KEYDOWN and self.balance_focus:
            if ev.key == pygame.K_BACKSPACE:
                self.balance_edit_text = self.balance_edit_text[:-1]
            elif ev.key == pygame.K_RETURN:
                self._apply_balance_edit()
                self.balance_focus = None
            elif ev.key == pygame.K_ESCAPE:
                self.balance_focus = None
            elif ev.unicode and len(self.balance_edit_text) < 10:
                self.balance_edit_text += ev.unicode

    def _apply_balance_edit(self):
        if not self.balance_focus:
            return
        all_types = list(TYPE_NAMES) + ["KLON"]
        tn = all_types[self.balance_type_idx]
        d = KLON_DEF if tn == "KLON" else TYPE_DEFS.get(tn, {})
        key = self.balance_focus
        if self.balance_edit_text.strip():
            d[key] = self._parse_stat_input(self.balance_edit_text, key, d)

    def _parse_stat_input(self, text, key, d):
        if key == "color":
            return d.get(key, (200, 200, 200))
        if key in ("armed", "homing", "hunter", "healer", "chain", "sorcerer", "pounce",
                    "boomerang_return"):
            return text.lower() in ("1", "true", "evet")
        try:
            if "." in text or key in ("mass", "fire_rate", "lifesteal_ratio",
                                       "freeze_fire_rate_mult", "freeze_bullet_speed_mult",
                                       "aura_slow", "reflect_chance", "parasite_damage_amp",
                                       "pounce_damage_mult", "pounce_speed_mult",
                                       "burst_interval", "echo_delay",
                                       "invis_interval_min", "invis_interval_max",
                                       "invis_duration", "clone_interval",
                                       "shield_interval", "shield_duration",
                                       "pounce_cooldown", "heal_interval",
                                       "poison_dps", "poison_duration",
                                       "freeze_duration", "fire_zone_dps",
                                       "fire_zone_duration", "beam_duration",
                                       "beam_dps", "shadow_teleport_interval_min",
                                       "shadow_teleport_interval_max", "aura_damage"):
                return float(text)
            return int(text)
        except ValueError:
            return d.get(key, 0)

    def _get_current_balance_stats(self):
        all_types = list(TYPE_NAMES) + ["KLON"]
        tn = all_types[self.balance_type_idx]
        d = KLON_DEF if tn == "KLON" else TYPE_DEFS.get(tn, {})
        skip = {"color"}
        return [(k, v) for k, v in d.items() if k not in skip]

    def _save_balance(self):
        path = os.path.join(EXE_DIR, "edit.json")
        data = {}
        # Load temel.json as base to compute diff
        temel_path = os.path.join(EXE_DIR, "temel.json")
        temel = {}
        if os.path.exists(temel_path):
            try:
                with open(temel_path, "r", encoding="utf-8") as f:
                    temel = json.load(f)
            except Exception:
                pass
        all_types = list(TYPE_NAMES) + ["KLON"]
        for tn in all_types:
            d = KLON_DEF if tn == "KLON" else TYPE_DEFS.get(tn, {})
            base = temel.get(tn, {})
            diff = {}
            for k, v in d.items():
                if k == "color":
                    if isinstance(v, tuple):
                        v = list(v)
                    if v != base.get(k):
                        diff[k] = v
                elif v != base.get(k):
                    diff[k] = v
            if diff:
                data[tn] = diff
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _reset_balance(self):
        # Remove edit.json overrides, reload from temel.json
        path = os.path.join(EXE_DIR, "edit.json")
        if os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                json.dump({}, f)
        # Reload from temel.json
        _load_json_overrides(os.path.join(EXE_DIR, "temel.json"), TYPE_DEFS, KLON_DEF)

    def _balance_draw(self):
        all_types = list(TYPE_NAMES) + ["KLON"]

        # Type tabs
        tab_y = 10
        tab_h = 30
        tab_w = 90
        nf = get_font(12)
        for i, tn in enumerate(all_types):
            tx = 10 + (i % 8) * (tab_w + 5)
            ty = tab_y + (i // 8) * (tab_h + 5)
            sel = i == self.balance_type_idx
            c = TYPE_DEFS.get(tn, KLON_DEF).get("color", (180, 180, 180))
            bg = (50, 50, 80) if sel else (30, 30, 50)
            pygame.draw.rect(self.screen, bg, (tx, ty, tab_w, tab_h), border_radius=4)
            pygame.draw.rect(self.screen, c if sel else (60, 60, 80), (tx, ty, tab_w, tab_h), 1, border_radius=4)
            tt = nf.render(tn, True, (220, 220, 230) if sel else (140, 140, 160))
            self.screen.blit(tt, (tx + 5, ty + 7))

        # Buttons
        draw_button(self.screen, WIDTH - 310, 10, 90, 35, "Sıfırla", (140, 60, 60))
        draw_button(self.screen, WIDTH - 200, 10, 90, 35, "Kaydet", (50, 130, 80))
        draw_button(self.screen, WIDTH - 90, 10, 80, 35, "Geri", (100, 80, 60))

        # Current type stats
        tn = all_types[self.balance_type_idx]
        d = KLON_DEF if tn == "KLON" else TYPE_DEFS.get(tn, {})
        stats_y = 110 + max(0, len(all_types) // 8) * 35
        field_h = 34
        sf = get_font(13)
        vf = get_font(14)

        # Type header
        c = d.get("color", (180, 180, 180))
        pygame.draw.circle(self.screen, c, (30, stats_y - 25), 12)
        ht = get_font(18).render(tn, True, c)
        self.screen.blit(ht, (50, stats_y - 33))

        clip = pygame.Rect(0, stats_y, WIDTH, HEIGHT - stats_y)
        self.screen.set_clip(clip)

        stats = self._get_current_balance_stats()
        for si, (key, val) in enumerate(stats):
            fy = stats_y + si * field_h - self.balance_scroll_y
            if fy < stats_y - 10 or fy > HEIGHT - 10:
                continue
            label = STAT_DISPLAY.get(key, key)
            display_val = format_stat_value(key, val)
            lt = sf.render(label, True, (170, 170, 190))
            self.screen.blit(lt, (20, fy + 5))

            # Input
            inp_x = 300
            focused = self.balance_focus == key
            ic = (60, 60, 100) if focused else (40, 40, 70)
            pygame.draw.rect(self.screen, ic, (inp_x, fy, 120, 28), border_radius=3)
            pygame.draw.rect(self.screen, (100, 100, 150), (inp_x, fy, 120, 28), 1, border_radius=3)
            if focused:
                raw = self.balance_edit_text
            else:
                raw = str(val)
                if key == "color" and isinstance(val, (list, tuple)):
                    raw = f"({val[0]},{val[1]},{val[2]})"
            vt = vf.render(raw, True, (220, 220, 230))
            self.screen.blit(vt, (inp_x + 5, fy + 4))

            # Display formatted
            dt = sf.render(f"→ {display_val}", True, (120, 180, 120))
            self.screen.blit(dt, (inp_x + 130, fy + 5))

        self.screen.set_clip(None)


# ═══════════════════════════════════════════════════════════════
#  MAIN ENTRY POINT
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    game = Game()
    game.run()

