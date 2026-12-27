"""Build enemy data tables for battle system. Run from repository root."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
from gbalib import Emitter

# Enemy definitions: name, base stats, arts, resistances, flags
# Aggro flags: AGGRO_SIGHT=1, AGGRO_SOUND=2, AGGRO_ETHER=4, AGGRO_MAGIC=8
ENEMIES = [
    # Act 1: Colony 9 / Tephra Cave
    {"id": "E_M71", "name": "MECHON M71", "sheet": "spr_e_m71",
     "hp": 180, "atk": 18, "def": 10, "ether": 8, "agi": 6,
     "arts": ["A_SLASH", "A_CHARGE"], "break_resist": 10, "topple_resist": 5, "daze_resist": 0,
     "is_faced": False, "aura": 0, "exp": 45, "gold": 28, "drop": "ITEM_SCRAP_METAL",
     "aggro_flags": 3, "aggro_range": 64, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},
    {"id": "E_M71_ELITE", "name": "M71 ELITE", "sheet": "spr_e_m71_elite",
     "hp": 280, "atk": 24, "def": 14, "ether": 12, "agi": 8,
     "arts": ["A_SLASH", "A_CHARGE", "A_SPIKE"], "break_resist": 30, "topple_resist": 20, "daze_resist": 15,
     "is_faced": False, "aura": 1, "exp": 120, "gold": 85, "drop": "ITEM_QUALITY_PART",
     "aggro_flags": 3, "aggro_range": 80, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},
    {"id": "E_FACED", "name": "FACED MECHON", "sheet": "spr_e_faced",
     "hp": 600, "atk": 32, "def": 20, "ether": 18, "agi": 10,
     "arts": ["A_SLASH", "A_CHARGE", "A_SPIKE", "A_ETHER_BLAST", "A_SHIELD"], "break_resist": 50, "topple_resist": 40, "daze_resist": 30,
     "is_faced": True, "aura": 2, "exp": 500, "gold": 300, "drop": "ITEM_FACED_CORE",
     "aggro_flags": 15, "aggro_range": 120, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},

    # Act 2: Bionis Leg / Gaur Plain
    {"id": "E_BUNNIT", "name": "BUNNIT", "sheet": "spr_e_bunnit",
     "hp": 90, "atk": 12, "def": 6, "ether": 4, "agi": 12,
     "arts": ["A_TACKLE", "A_KICK"], "break_resist": 5, "topple_resist": 0, "daze_resist": 0,
     "is_faced": False, "aura": 0, "exp": 18, "gold": 12, "drop": "ITEM_BUNNIT_MEAT",
     "aggro_flags": 1, "aggro_range": 48, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},
    {"id": "E_PIRANHA", "name": "PIRANHA PLANT", "sheet": "spr_e_plant",
     "hp": 120, "atk": 14, "def": 8, "ether": 10, "agi": 4,
     "arts": ["A_BITE", "A_POISON_SPRAY"], "break_resist": 0, "topple_resist": 10, "daze_resist": 0,
     "is_faced": False, "aura": 0, "exp": 25, "gold": 18, "drop": "ITEM_POISON_SAC",
     "aggro_flags": 1, "aggro_range": 40, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},
    {"id": "E_ARACHNO", "name": "ARACHNO", "sheet": "spr_e_arachno",
     "hp": 160, "atk": 16, "def": 10, "ether": 6, "agi": 10,
     "arts": ["A_WEB", "A_VENOM_BITE", "A_CALL"], "break_resist": 15, "topple_resist": 5, "daze_resist": 0,
     "is_faced": False, "aura": 0, "exp": 35, "gold": 22, "drop": "ITEM_SPIDER_SILK",
     "aggro_flags": 3, "aggro_range": 56, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},
    {"id": "E_DINO", "name": "DINO", "sheet": "spr_e_dino",
     "hp": 400, "atk": 26, "def": 16, "ether": 8, "agi": 6,
     "arts": ["A_STOMP", "A_TAIL_SWEEP", "A_ROAR"], "break_resist": 25, "topple_resist": 15, "daze_resist": 10,
     "is_faced": False, "aura": 0, "exp": 200, "gold": 150, "drop": "ITEM_DINO_SCALE",
     "aggro_flags": 3, "aggro_range": 72, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},

    # Act 3: Makna Forest / Satorl Marsh
    {"id": "E_ANTOL", "name": "ANTOL", "sheet": "spr_e_antol",
     "hp": 140, "atk": 15, "def": 8, "ether": 12, "agi": 8,
     "arts": ["A_FIRE_BREATH", "A_CLAW"], "break_resist": 10, "topple_resist": 5, "daze_resist": 0,
     "is_faced": False, "aura": 0, "exp": 30, "gold": 20, "drop": "ITEM_FIRE_GLAND",
     "aggro_flags": 3, "aggro_range": 56, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},
    {"id": "E_SPORE", "name": "SPORE", "sheet": "spr_e_spore",
     "hp": 80, "atk": 10, "def": 4, "ether": 16, "agi": 14,
     "arts": ["A_SPORE_CLOUD", "A_SLEEP", "A_ETHER_DRAIN"], "break_resist": 0, "topple_resist": 0, "daze_resist": 5,
     "is_faced": False, "aura": 0, "exp": 22, "gold": 15, "drop": "ITEM_SPORE_CAP",
     "aggro_flags": 5, "aggro_range": 48, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},
    {"id": "E_FOG_BEAST", "name": "FOG BEAST", "sheet": "spr_e_fog",
     "hp": 350, "atk": 22, "def": 14, "ether": 20, "agi": 8,
     "arts": ["A_FOG_VEIL", "A_ETHER_BLAST", "A_LIFE_DRAIN"], "break_resist": 20, "topple_resist": 15, "daze_resist": 10,
     "is_faced": False, "aura": 2, "exp": 180, "gold": 120, "drop": "ITEM_FOG_ESSENCE",
     "aggro_flags": 13, "aggro_range": 80, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},

    # Act 4: Mechonis Field / Galahad Fortress
    {"id": "E_M31", "name": "MECHON M31", "sheet": "spr_e_m71",
     "hp": 220, "atk": 20, "def": 12, "ether": 10, "agi": 8,
     "arts": ["A_SLASH", "A_MISSILE", "A_OVERDRIVE"], "break_resist": 20, "topple_resist": 10, "daze_resist": 5,
     "is_faced": False, "aura": 0, "exp": 150, "gold": 100, "drop": "ITEM_ADVANCED_CIRCUIT",
     "aggro_flags": 3, "aggro_range": 80, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},
    {"id": "E_M42", "name": "MECHON M42", "sheet": "spr_e_m71_elite",
     "hp": 320, "atk": 26, "def": 16, "ether": 14, "agi": 10,
     "arts": ["A_SLASH", "A_MISSILE", "A_OVERDRIVE", "A_BARRIER"], "break_resist": 35, "topple_resist": 25, "daze_resist": 20,
     "is_faced": False, "aura": 1, "exp": 280, "gold": 200, "drop": "ITEM_M42_CORE",
     "aggro_flags": 7, "aggro_range": 96, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},
    {"id": "E_M82", "name": "MECHON M82", "sheet": "spr_e_faced",
     "hp": 500, "atk": 30, "def": 22, "ether": 16, "agi": 12,
     "arts": ["A_SLASH", "A_MISSILE", "A_OVERDRIVE", "A_BARRIER", "A_ETHER_CANNON"], "break_resist": 45, "topple_resist": 35, "daze_resist": 25,
     "is_faced": False, "aura": 2, "exp": 450, "gold": 350, "drop": "ITEM_M82_CHIP",
     "aggro_flags": 15, "aggro_range": 112, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},

    # Act 5: Prison Island / Mechonis Core
    {"id": "E_APES", "name": "ENTIA GUARD", "sheet": "spr_e_apes",
     "hp": 280, "atk": 22, "def": 14, "ether": 24, "agi": 16,
     "arts": ["A_SPEAR", "A_ETHER_SPEAR", "A_HOLY_LIGHT", "A_TELEPORT"], "break_resist": 30, "topple_resist": 20, "daze_resist": 15,
     "is_faced": False, "aura": 0, "exp": 320, "gold": 250, "drop": "ITEM_ENTIA_MEDAL",
     "aggro_flags": 15, "aggro_range": 96, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},
    {"id": "E_TELETHIA", "name": "TELETHIA", "sheet": "spr_e_tele",
     "hp": 800, "atk": 38, "def": 28, "ether": 32, "agi": 18,
     "arts": ["A_CLAW", "A_ETHER_BLAST", "A_END_BRINGER", "A_ABSOLUTE_BARRIER", "A_ERASE"], "break_resist": 80, "topple_resist": 70, "daze_resist": 60,
     "is_faced": True, "aura": 2, "exp": 1200, "gold": 800, "drop": "ITEM_TELETHIA_FANG",
     "aggro_flags": 15, "aggro_range": 128, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": 0, "rare_pct": 0},

    # Boss: Xord (Faced Mechon, Act 1)
    {"id": "E_XORD", "name": "XORD", "sheet": "spr_e_xord",
     "hp": 1200, "atk": 36, "def": 24, "ether": 16, "agi": 8,
     "arts": ["A_HAMMER_SMASH", "A_GROUND_QUAKE", "A_FIRE_BREATH", "A_BERSERK"], "break_resist": 60, "topple_resist": 40, "daze_resist": 20,
     "is_faced": True, "aura": 1, "exp": 800, "gold": 500, "drop": "ITEM_XORD_HAMMER",
     "aggro_flags": 15, "aggro_range": 120, "unique_idx": 12, "phase": 0,
     "phase_hp_pct": [60,30,0], "phase_arts": [[0]*5,[0]*5,[0]*5], "rare_drop": "ITEM_XORD_HAMMER", "rare_pct": 10},

    # Boss: Metal Face (Act 2/3)
    {"id": "E_METAL_FACE", "name": "METAL FACE", "sheet": "spr_e_metal",
     "hp": 1800, "atk": 42, "def": 30, "ether": 22, "agi": 14,
     "arts": ["A_CLAW_SLASH", "A_MISSILE_SALVO", "A_ETHER_WAVE", "A_SPIKE_AURA", "A_JUDGMENT"], "break_resist": 70, "topple_resist": 50, "daze_resist": 30,
     "is_faced": True, "aura": 1, "exp": 2000, "gold": 1000, "drop": "ITEM_METAL_FACE_PLATE",
     "aggro_flags": 15, "aggro_range": 160, "unique_idx": 13, "phase": 0,
     "phase_hp_pct": [70,40,15], "phase_arts": [[0]*5,[0]*5,[0]*5], "rare_drop": "ITEM_METAL_FACE_PLATE", "rare_pct": 5},

    # Boss: Egil (Act 4)
    {"id": "E_EGIL", "name": "EGIL", "sheet": "spr_e_egil",
     "hp": 2500, "atk": 48, "def": 32, "ether": 38, "agi": 16,
     "arts": ["A_MONADO_BUSTER", "A_MONADO_PURGE", "A_ETHER_CANNON", "A_MECHONIS_GAZE", "A_ABSOLUTE_ZERO"], "break_resist": 85, "topple_resist": 75, "daze_resist": 65,
     "is_faced": True, "aura": 2, "exp": 5000, "gold": 2000, "drop": "ITEM_EGIL_CORE",
     "aggro_flags": 15, "aggro_range": 180, "unique_idx": 14, "phase": 0,
     "phase_hp_pct": [75,50,25], "phase_arts": [[0]*5,[0]*5,[0]*5], "rare_drop": "ITEM_EGIL_CORE", "rare_pct": 3},

    # Final Boss: Zanza (Act 5)
    {"id": "E_ZANZA", "name": "ZANZA", "sheet": "spr_e_zanza",
     "hp": 4000, "atk": 55, "def": 38, "ether": 50, "agi": 20,
     "arts": ["A_DIVINE_SLASH", "A_ERASE_ALL", "A_WORLD_REBIRTH", "A_MONADO_SEAL", "A_INFINITE_EDGE"], "break_resist": 95, "topple_resist": 90, "daze_resist": 85,
     "is_faced": True, "aura": 2, "exp": 10000, "gold": 5000, "drop": "ITEM_MONADO_SHARD",
     "aggro_flags": 15, "aggro_range": 200, "unique_idx": 15, "phase": 0,
     "phase_hp_pct": [80,60,30], "phase_arts": [[0]*5,[0]*5,[0]*5], "rare_drop": "ITEM_MONADO_SHARD", "rare_pct": 2},

    # New enemies for expanded world (indices 19+)
    # Glassvein Caves (crystal/ruin theme) - UNIQUE
    {"id": "E_CRYSTAL_GOLEM", "name": "CRYSTAL GOLEM", "sheet": "spr_e_faced",
     "hp": 550, "atk": 28, "def": 22, "ether": 14, "agi": 6,
     "arts": ["A_SLASH", "A_CHARGE", "A_ETHER_BLAST", "A_SHIELD", "A_SPIKE_AURA"], "break_resist": 40, "topple_resist": 25, "daze_resist": 15,
     "is_faced": False, "aura": 2, "exp": 380, "gold": 250, "drop": "ITEM_CRYSTAL_SHARD",
     "aggro_flags": 7, "aggro_range": 96, "unique_idx": 0, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": "ITEM_PURE_CRYSTAL", "rare_pct": 8},

    # Halcyon Valley (peaceful valley, unique beasts)
    {"id": "E_LUMINOUS_DEER", "name": "LUMINOUS DEER", "sheet": "spr_e_bunnit",
     "hp": 180, "atk": 14, "def": 8, "ether": 18, "agi": 16,
     "arts": ["A_TACKLE", "A_HOLY_LIGHT", "A_ETHER_SPEAR", "A_TELEPORT", "A_SLEEP"], "break_resist": 10, "topple_resist": 0, "daze_resist": 5,
     "is_faced": False, "aura": 0, "exp": 80, "gold": 40, "drop": "ITEM_LUMINOUS_ANTLER",
     "aggro_flags": 5, "aggro_range": 64, "unique_idx": 1, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": "ITEM_BLESSED_ANTLER", "rare_pct": 12},
    {"id": "E_VALLEY_WYRM", "name": "VALLEY WYRM", "sheet": "spr_e_dino",
     "hp": 600, "atk": 30, "def": 18, "ether": 22, "agi": 10,
     "arts": ["A_STOMP", "A_TAIL_SWEEP", "A_ETHER_BLAST", "A_FOG_VEIL", "A_ROAR"], "break_resist": 30, "topple_resist": 20, "daze_resist": 10,
     "is_faced": False, "aura": 1, "exp": 400, "gold": 280, "drop": "ITEM_WYRM_SCALE",
     "aggro_flags": 3, "aggro_range": 80, "unique_idx": 2, "phase": 0,
     "phase_hp_pct": [50,0,0], "phase_arts": [[0]*5,[0]*5,[0]*5], "rare_drop": "ITEM_WYRM_HEART", "rare_pct": 10},
    {"id": "E_HERMIT_CRAB", "name": "HERMIT CRAB", "sheet": "spr_e_arachno",
     "hp": 220, "atk": 18, "def": 22, "ether": 8, "agi": 6,
     "arts": ["A_BITE", "A_SHIELD", "A_VENOM_BITE", "A_CALL", "A_SPIKE"], "break_resist": 25, "topple_resist": 30, "daze_resist": 5,
     "is_faced": False, "aura": 0, "exp": 120, "gold": 70, "drop": "ITEM_HERMIT_SHELL",
     "aggro_flags": 1, "aggro_range": 48, "unique_idx": 3, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": "ITEM_GOLDEN_SHELL", "rare_pct": 15},

    # Mirror Lake (water/reflection theme)
    {"id": "E_MIRROR_SPIRIT", "name": "MIRROR SPIRIT", "sheet": "spr_e_spore",
     "hp": 200, "atk": 16, "def": 10, "ether": 28, "agi": 18,
     "arts": ["A_ETHER_BLAST", "A_SPORE_CLOUD", "A_SLEEP", "A_ETHER_DRAIN", "A_TELEPORT"], "break_resist": 15, "topple_resist": 5, "daze_resist": 10,
     "is_faced": False, "aura": 1, "exp": 150, "gold": 90, "drop": "ITEM_MIRROR_ESSENCE",
     "aggro_flags": 13, "aggro_range": 72, "unique_idx": 4, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": "ITEM_PRISTINE_MIRROR", "rare_pct": 10},
    {"id": "E_LAKE_SERPENT", "name": "LAKE SERPENT", "sheet": "spr_e_fog",
     "hp": 500, "atk": 26, "def": 16, "ether": 24, "agi": 12,
     "arts": ["A_FIRE_BREATH", "A_ETHER_BLAST", "A_LIFE_DRAIN", "A_FOG_VEIL", "A_END_BRINGER"], "break_resist": 35, "topple_resist": 25, "daze_resist": 15,
     "is_faced": False, "aura": 2, "exp": 350, "gold": 220, "drop": "ITEM_SERPENT_FANG",
     "aggro_flags": 3, "aggro_range": 96, "unique_idx": 5, "phase": 0,
     "phase_hp_pct": [50,20,0], "phase_arts": [[0]*5,[0]*5,[0]*5], "rare_drop": "ITEM_SERPENT_PEARL", "rare_pct": 8},
    {"id": "E_REFLECTION", "name": "REFLECTION", "sheet": "spr_e_tele",
     "hp": 300, "atk": 20, "def": 12, "ether": 30, "agi": 20,
     "arts": ["A_CLAW", "A_ETHER_SPEAR", "A_HOLY_LIGHT", "A_MONADO_PURGE", "A_TELEPORT"], "break_resist": 25, "topple_resist": 15, "daze_resist": 20,
     "is_faced": False, "aura": 1, "exp": 200, "gold": 130, "drop": "ITEM_MIRROR_SHARD",
     "aggro_flags": 13, "aggro_range": 80, "unique_idx": 6, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": "ITEM_MIRROR_SHARD", "rare_pct": 12},

    # Windgate Pass (wind/mountain theme)
    {"id": "E_WIND_HAWK", "name": "WIND HAWK", "sheet": "spr_e_bunnit",
     "hp": 160, "atk": 20, "def": 8, "ether": 10, "agi": 22,
     "arts": ["A_TACKLE", "A_KICK", "A_SPEAR", "A_ETHER_SPEAR", "A_TELEPORT"], "break_resist": 10, "topple_resist": 5, "daze_resist": 10,
     "is_faced": False, "aura": 0, "exp": 100, "gold": 60, "drop": "ITEM_HAWK_FEATHER",
     "aggro_flags": 3, "aggro_range": 72, "unique_idx": 7, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": "ITEM_WIND_FEATHER", "rare_pct": 10},
    {"id": "E_STORM_ELEMENTAL", "name": "STORM ELEMENTAL", "sheet": "spr_e_fog",
     "hp": 450, "atk": 24, "def": 14, "ether": 30, "agi": 14,
     "arts": ["A_ETHER_BLAST", "A_FIRE_BREATH", "A_ETHER_WAVE", "A_OVERDRIVE", "A_ABSOLUTE_ZERO"], "break_resist": 30, "topple_resist": 20, "daze_resist": 15,
     "is_faced": False, "aura": 2, "exp": 300, "gold": 200, "drop": "ITEM_STORM_CORE",
     "aggro_flags": 13, "aggro_range": 96, "unique_idx": 8, "phase": 0,
     "phase_hp_pct": [60,30,0], "phase_arts": [[0]*5,[0]*5,[0]*5], "rare_drop": "ITEM_STORM_CORE", "rare_pct": 10},

    # Skyreach Ruins (ancient/tech theme)
    {"id": "E_ANCIENT_AUTOMATON", "name": "ANCIENT AUTOMATON", "sheet": "spr_e_m71_elite",
     "hp": 700, "atk": 34, "def": 28, "ether": 20, "agi": 10,
     "arts": ["A_SLASH", "A_MISSILE", "A_OVERDRIVE", "A_BARRIER", "A_ETHER_CANNON"], "break_resist": 50, "topple_resist": 40, "daze_resist": 25,
     "is_faced": False, "aura": 2, "exp": 500, "gold": 350, "drop": "ITEM_ANCIENT_CORE",
     "aggro_flags": 7, "aggro_range": 112, "unique_idx": 9, "phase": 0,
     "phase_hp_pct": [0,0,0], "phase_arts": [[0]*5]*3, "rare_drop": "ITEM_ANCIENT_CORE", "rare_pct": 5},
    {"id": "E_VOID_SENTINEL", "name": "VOID SENTINEL", "sheet": "spr_e_faced",
     "hp": 800, "atk": 38, "def": 24, "ether": 36, "agi": 16,
     "arts": ["A_CLAW_SLASH", "A_ETHER_WAVE", "A_END_BRINGER", "A_ABSOLUTE_BARRIER", "A_ERASE"], "break_resist": 60, "topple_resist": 50, "daze_resist": 35,
     "is_faced": True, "aura": 2, "exp": 800, "gold": 500, "drop": "ITEM_VOID_ESSENCE",
     "aggro_flags": 15, "aggro_range": 128, "unique_idx": 10, "phase": 0,
     "phase_hp_pct": [50,25,0], "phase_arts": [[0]*5,[0]*5,[0]*5], "rare_drop": "ITEM_VOID_HEART", "rare_pct": 8},

    # Two new multi-phase bosses
    # Abyssal Colossus - Deep ruins guardian (multi-phase)
    {"id": "E_ABYSSAL_COLOSSUS", "name": "ABYSSAL COLOSSUS", "sheet": "spr_e_metal",
     "hp": 3000, "atk": 46, "def": 36, "ether": 34, "agi": 12,
     "arts": ["A_CLAW_SLASH", "A_MISSILE_SALVO", "A_ETHER_WAVE", "A_ABSOLUTE_BARRIER", "A_ABSOLUTE_ZERO"], "break_resist": 75, "topple_resist": 60, "daze_resist": 45,
     "is_faced": True, "aura": 2, "exp": 4000, "gold": 2500, "drop": "ITEM_ABYSSAL_CORE",
     "aggro_flags": 15, "aggro_range": 160, "unique_idx": 11, "phase": 0,
     "phase_hp_pct": [65,35,10], "phase_arts": [[0]*5,[0]*5,[0]*5], "rare_drop": "ITEM_ABYSSAL_HEART", "rare_pct": 4},

    # Void Architect - Final secret boss (multi-phase)
    {"id": "E_VOID_ARCHITECT", "name": "VOID ARCHITECT", "sheet": "spr_e_zanza",
     "hp": 5000, "atk": 52, "def": 40, "ether": 48, "agi": 22,
     "arts": ["A_DIVINE_SLASH", "A_ERASE_ALL", "A_WORLD_REBIRTH", "A_MONADO_SEAL", "A_INFINITE_EDGE"], "break_resist": 90, "topple_resist": 85, "daze_resist": 80,
     "is_faced": True, "aura": 2, "exp": 8000, "gold": 4000, "drop": "ITEM_VOID_KEY",
     "aggro_flags": 15, "aggro_range": 180, "unique_idx": 255, "phase": 0,
     "phase_hp_pct": [75,50,20], "phase_arts": [[0]*5,[0]*5,[0]*5], "rare_drop": "ITEM_VOID_CROWN", "rare_pct": 1},
]

# Art definitions for enemies
ENEMY_ARTS = {
    "A_SLASH": {"name": "Slash", "dmg_mult": 100, "type": 0, "status": 0, "cd": 60},
    "A_CHARGE": {"name": "Charge", "dmg_mult": 140, "type": 0, "status": 0, "cd": 120},
    "A_SPIKE": {"name": "Spike Aura", "dmg_mult": 0, "type": 3, "status": 1, "cd": 300, "self_buff": True},  # aura=1
    "A_ETHER_BLAST": {"name": "Ether Blast", "dmg_mult": 120, "type": 1, "status": 0, "cd": 180},
    "A_SHIELD": {"name": "Barrier", "dmg_mult": 0, "type": 3, "status": 10, "cd": 240, "self_buff": True},
    "A_TACKLE": {"name": "Tackle", "dmg_mult": 100, "type": 0, "status": 0, "cd": 90},
    "A_KICK": {"name": "Kick", "dmg_mult": 90, "type": 0, "status": 5, "cd": 120},  # topple
    "A_BITE": {"name": "Bite", "dmg_mult": 110, "type": 0, "status": 0, "cd": 90},
    "A_POISON_SPRAY": {"name": "Poison Spray", "dmg_mult": 60, "type": 1, "status": 6, "cd": 180},  # poison
    "A_WEB": {"name": "Web", "dmg_mult": 0, "type": 4, "status": 7, "cd": 240},  # slow
    "A_VENOM_BITE": {"name": "Venom Bite", "dmg_mult": 100, "type": 0, "status": 6, "cd": 150},  # poison
    "A_CALL": {"name": "Call Ally", "dmg_mult": 0, "type": 3, "status": 0, "cd": 300, "summon": True},
    "A_STOMP": {"name": "Stomp", "dmg_mult": 150, "type": 0, "status": 5, "cd": 180},  # topple
    "A_TAIL_SWEEP": {"name": "Tail Sweep", "dmg_mult": 120, "type": 0, "status": 0, "cd": 120, "aoe": True},
    "A_ROAR": {"name": "Roar", "dmg_mult": 0, "type": 4, "status": 7, "cd": 240, "aoe": True},  # slow
    "A_FIRE_BREATH": {"name": "Fire Breath", "dmg_mult": 130, "type": 1, "status": 5, "cd": 180, "aoe": True},  # burn
    "A_CLAW": {"name": "Claw", "dmg_mult": 100, "type": 0, "status": 4, "cd": 90},  # bleed
    "A_SPORE_CLOUD": {"name": "Spore Cloud", "dmg_mult": 0, "type": 4, "status": 7, "cd": 200, "aoe": True},  # slow
    "A_SLEEP": {"name": "Sleep Spore", "dmg_mult": 0, "type": 4, "status": 14, "cd": 240},  # custom sleep
    "A_ETHER_DRAIN": {"name": "Ether Drain", "dmg_mult": 80, "type": 1, "status": 0, "cd": 180, "heal": True},
    "A_FOG_VEIL": {"name": "Fog Veil", "dmg_mult": 0, "type": 3, "status": 10, "cd": 300, "self_buff": True},  # shield
    "A_LIFE_DRAIN": {"name": "Life Drain", "dmg_mult": 110, "type": 1, "status": 0, "cd": 200, "heal": True},
    "A_MISSILE": {"name": "Missile", "dmg_mult": 130, "type": 0, "status": 0, "cd": 150},
    "A_OVERDRIVE": {"name": "Overdrive", "dmg_mult": 0, "type": 3, "status": 9, "cd": 300, "self_buff": True},  # haste
    "A_BARRIER": {"name": "Barrier", "dmg_mult": 0, "type": 3, "status": 10, "cd": 240, "self_buff": True},
    "A_ETHER_CANNON": {"name": "Ether Cannon", "dmg_mult": 180, "type": 1, "status": 0, "cd": 240, "aoe": True},
    "A_SPEAR": {"name": "Spear Thrust", "dmg_mult": 120, "type": 0, "status": 0, "cd": 90},
    "A_ETHER_SPEAR": {"name": "Ether Spear", "dmg_mult": 140, "type": 1, "status": 0, "cd": 150},
    "A_HOLY_LIGHT": {"name": "Holy Light", "dmg_mult": 160, "type": 1, "status": 0, "cd": 180, "aoe": True},
    "A_TELEPORT": {"name": "Teleport", "dmg_mult": 0, "type": 3, "status": 11, "cd": 240, "self_buff": True},  # evade
    "A_CLAW": {"name": "Claw", "dmg_mult": 130, "type": 0, "status": 4, "cd": 90},
    "A_END_BRINGER": {"name": "End Bringer", "dmg_mult": 220, "type": 1, "status": 5, "cd": 300, "aoe": True},
    "A_ABSOLUTE_BARRIER": {"name": "Absolute Barrier", "dmg_mult": 0, "type": 3, "status": 10, "cd": 360, "self_buff": True},
    "A_ERASE": {"name": "Erase", "dmg_mult": 250, "type": 1, "status": 15, "cd": 400},  # arts seal
    "A_HAMMER_SMASH": {"name": "Hammer Smash", "dmg_mult": 200, "type": 0, "status": 5, "cd": 180, "aoe": True},
    "A_GROUND_QUAKE": {"name": "Ground Quake", "dmg_mult": 150, "type": 0, "status": 5, "cd": 240, "aoe": True},
    "A_BERSERK": {"name": "Berserk", "dmg_mult": 0, "type": 3, "status": 9, "cd": 360, "self_buff": True},
    "A_CLAW_SLASH": {"name": "Claw Slash", "dmg_mult": 160, "type": 0, "status": 4, "cd": 120},
    "A_MISSILE_SALVO": {"name": "Missile Salvo", "dmg_mult": 120, "type": 0, "status": 0, "cd": 180, "aoe": True, "hits": 3},
    "A_ETHER_WAVE": {"name": "Ether Wave", "dmg_mult": 180, "type": 1, "status": 7, "cd": 240, "aoe": True},
    "A_SPIKE_AURA": {"name": "Spike Aura", "dmg_mult": 0, "type": 3, "status": 1, "cd": 300, "self_buff": True},
    "A_JUDGMENT": {"name": "Judgment", "dmg_mult": 250, "type": 1, "status": 0, "cd": 360, "aoe": True},
    "A_MONADO_BUSTER": {"name": "Monado Buster", "dmg_mult": 200, "type": 1, "status": 0, "cd": 240, "pierce": True},
    "A_MONADO_PURGE": {"name": "Monado Purge", "dmg_mult": 180, "type": 4, "status": 0, "cd": 240, "cleanse": True, "aoe": True},
    "A_MECHONIS_GAZE": {"name": "Mechonis Gaze", "dmg_mult": 150, "type": 1, "status": 15, "cd": 300, "aoe": True},
    "A_ABSOLUTE_ZERO": {"name": "Absolute Zero", "dmg_mult": 220, "type": 1, "status": 7, "cd": 360, "aoe": True},
    "A_DIVINE_SLASH": {"name": "Divine Slash", "dmg_mult": 300, "type": 0, "status": 4, "cd": 240},
    "A_ERASE_ALL": {"name": "Erase All", "dmg_mult": 350, "type": 1, "status": 15, "cd": 400, "aoe": True},
    "A_WORLD_REBIRTH": {"name": "World Rebirth", "dmg_mult": 0, "type": 3, "status": 10, "cd": 480, "self_buff": True, "heal": True},
    "A_MONADO_SEAL": {"name": "Monado Seal", "dmg_mult": 0, "type": 4, "status": 15, "cd": 360, "aoe": True},
    "A_INFINITE_EDGE": {"name": "Infinite Edge", "dmg_mult": 400, "type": 0, "status": 5, "cd": 480, "aoe": True},
}

# Formation tables
FORMATIONS = {
    "F_1V1": [{"enemy": "E_M71", "x": 0, "y": 0}],
    "F_1V2": [{"enemy": "E_M71", "x": -20, "y": 0}, {"enemy": "E_M71", "x": 20, "y": 0}],
    "F_1V3": [{"enemy": "E_M71", "x": -30, "y": 0}, {"enemy": "E_M71", "x": 0, "y": 0}, {"enemy": "E_M71", "x": 30, "y": 0}],
    "F_2V2": [{"enemy": "E_M71", "x": -20, "y": 0}, {"enemy": "E_M71_ELITE", "x": 20, "y": 0}],
    "F_2V3": [{"enemy": "E_M71", "x": -30, "y": 0}, {"enemy": "E_M71", "x": 0, "y": 0}, {"enemy": "E_M71_ELITE", "x": 30, "y": 0}],
    "F_BOSS_SOLO": [{"enemy": "E_FACED", "x": 0, "y": 0}],
    "F_BOSS_MINIONS": [{"enemy": "E_FACED", "x": 0, "y": 0}, {"enemy": "E_M71_ELITE", "x": -40, "y": 0}, {"enemy": "E_M71_ELITE", "x": 40, "y": 0}],
    "F_GAUR_PLAIN": [{"enemy": "E_BUNNIT", "x": -20, "y": 0}, {"enemy": "E_BUNNIT", "x": 20, "y": 0}, {"enemy": "E_ARACHNO", "x": 0, "y": 0}],
    "F_TEHRA_CAVE": [{"enemy": "E_PIRANHA", "x": -20, "y": 0}, {"enemy": "E_PIRANHA", "x": 20, "y": 0}],
    "F_MAKNA_FOREST": [{"enemy": "E_ANTOL", "x": -20, "y": 0}, {"enemy": "E_SPORE", "x": 20, "y": 0}, {"enemy": "E_ANTOL", "x": 0, "y": 0}],
    "F_SATORL_MARSH": [{"enemy": "E_SPORE", "x": -30, "y": 0}, {"enemy": "E_FOG_BEAST", "x": 0, "y": 0}, {"enemy": "E_SPORE", "x": 30, "y": 0}],
    "F_MECHONIS_FIELD": [{"enemy": "E_M31", "x": -20, "y": 0}, {"enemy": "E_M42", "x": 20, "y": 0}],
    "F_GALAHAD": [{"enemy": "E_M82", "x": -20, "y": 0}, {"enemy": "E_M82", "x": 20, "y": 0}, {"enemy": "E_M42", "x": 0, "y": 0}],
    "F_PRISON_ISLAND": [{"enemy": "E_APES", "x": -20, "y": 0}, {"enemy": "E_APES", "x": 20, "y": 0}, {"enemy": "E_APES", "x": 0, "y": 0}],
    "F_MECHONIS_CORE": [{"enemy": "E_TELETHIA", "x": 0, "y": 0}],
    "F_XORD": [{"enemy": "E_XORD", "x": 0, "y": 0}],
    "F_METAL_FACE": [{"enemy": "E_METAL_FACE", "x": 0, "y": 0}],
    "F_EGIL": [{"enemy": "E_EGIL", "x": 0, "y": 0}],
    "F_ZANZA": [{"enemy": "E_ZANZA", "x": 0, "y": 0}],

    # New formations for expanded world
    "F_GLASSVEIN": [{"enemy": "E_CRYSTAL_GOLEM", "x": 0, "y": 0}],
    "F_HALCYON_VALLEY": [{"enemy": "E_LUMINOUS_DEER", "x": -20, "y": 0}, {"enemy": "E_LUMINOUS_DEER", "x": 20, "y": 0}, {"enemy": "E_VALLEY_WYRM", "x": 0, "y": 0}],
    "F_HALCYON_SHORE": [{"enemy": "E_HERMIT_CRAB", "x": -20, "y": 0}, {"enemy": "E_HERMIT_CRAB", "x": 20, "y": 0}, {"enemy": "E_LUMINOUS_DEER", "x": 0, "y": 0}],
    "F_MIRROR_LAKE": [{"enemy": "E_MIRROR_SPIRIT", "x": -20, "y": 0}, {"enemy": "E_MIRROR_SPIRIT", "x": 20, "y": 0}, {"enemy": "E_LAKE_SERPENT", "x": 0, "y": 0}],
    "F_MIRROR_DEPTHS": [{"enemy": "E_REFLECTION", "x": -20, "y": 0}, {"enemy": "E_REFLECTION", "x": 20, "y": 0}, {"enemy": "E_MIRROR_SPIRIT", "x": 0, "y": 0}],
    "F_WINDGATE": [{"enemy": "E_WIND_HAWK", "x": -20, "y": 0}, {"enemy": "E_WIND_HAWK", "x": 20, "y": 0}, {"enemy": "E_STORM_ELEMENTAL", "x": 0, "y": 0}],
    "F_WINDGATE_HIGH": [{"enemy": "E_STORM_ELEMENTAL", "x": -20, "y": 0}, {"enemy": "E_STORM_ELEMENTAL", "x": 20, "y": 0}, {"enemy": "E_WIND_HAWK", "x": 0, "y": 0}],
    "F_SKYREACH_RUINS": [{"enemy": "E_ANCIENT_AUTOMATON", "x": -20, "y": 0}, {"enemy": "E_ANCIENT_AUTOMATON", "x": 20, "y": 0}, {"enemy": "E_VOID_SENTINEL", "x": 0, "y": 0}],
    "F_SKYREACH_DEEP": [{"enemy": "E_VOID_SENTINEL", "x": 0, "y": 0}],
    "F_SKYREACH_BOSS": [{"enemy": "E_SKYREACH_GUARDIAN", "x": 0, "y": 0}],
}

def main():
    e = Emitter("enemy_data", includes=("gba.h", "assets.h", "chars.h", "item_data.h"))

    # Art ID enum
    e.raw_h("enum {")
    art_ids = ["ART_NONE"]
    for name in ENEMY_ARTS:
        art_ids.append(name)
    e.raw_h("    " + ",\n    ".join(art_ids) + ",\n    ART_ENEMY_COUNT\n};")

    # Enemy struct definition
    e.raw_h("""
typedef struct {
    const char *name;
    const SpriteSheet *sheet;
    u16 hp, atk, def, ether, agi;
    u16 arts[5];           // up to 5 art IDs
    u8 n_arts;
    u8 break_resist, topple_resist, daze_resist;
    u8 is_faced, aura;
    u16 exp, gold;
    u16 drop_item;
} EnemyDef;
""")

    # Enemy array
    e.raw_c("const EnemyDef g_enemy_defs[] = {")
    for i, en in enumerate(ENEMIES):
        art_ids_str = ", ".join(en["arts"])
        if not en["arts"]:
            art_ids_str = "0, 0, 0, 0, 0"
        elif len(en["arts"]) < 5:
            art_ids_str += ", " + ", ".join(["0"] * (5 - len(en["arts"])))
        e.raw_c("    { \"%s\", &%s, %d, %d, %d, %d, %d, {%s}, %d, %d, %d, %d, %d, %d, %d, %d, %s }," % (
            en["name"], en["sheet"], en["hp"], en["atk"], en["def"], en["ether"], en["agi"],
            art_ids_str, len(en["arts"]), en["break_resist"], en["topple_resist"], en["daze_resist"],
            1 if en["is_faced"] else 0, en["aura"], en["exp"], en["gold"],
            en["drop"]
        ))
    e.raw_c("    { 0 }")
    e.raw_c("};")
    e.raw_c("#define ENEMY_COUNT %d" % len(ENEMIES))

    # Enemy art data
    e.raw_h("""
typedef struct {
    u16 dmg_mult;     // % of base atk/ether
    u8 type;          // 0=phys, 1=ether, 2=heal, 3=buff, 4=debuff
    u8 status;        // status effect ID
    u16 cd;           // cooldown in 60fps units (approx)
    u8 flags;         // bit 0: self_buff, 1: aoe, 2: heal, 3: pierce, 4: cleanse, 5: summon
    u8 hits;          // for multi-hit
} EnemyArtDef;
""")
    e.raw_c("const EnemyArtDef g_enemy_arts[ART_ENEMY_COUNT] = {")
    e.raw_c("    { 0, 0, 0, 0, 0, 0 },")
    for name, art in ENEMY_ARTS.items():
        flags = 0
        if art.get("self_buff"): flags |= 1
        if art.get("aoe"): flags |= 2
        if art.get("heal"): flags |= 4
        if art.get("pierce"): flags |= 8
        if art.get("cleanse"): flags |= 16
        if art.get("summon"): flags |= 32
        hits = art.get("hits", 1)
        e.raw_c("    { %d, %d, %d, %d, %d, %d }, // %s" % (
            art["dmg_mult"], art["type"], art["status"], art["cd"], flags, hits, name))
    e.raw_c("};")

    # Formation struct
    e.raw_h("""
typedef struct {
    const char *enemy_id;
    s8 x, y;
} FormationSlot;

typedef struct {
    const char *name;
    FormationSlot slots[3];
    u8 count;
} FormationDef;
""")

    e.raw_c("const FormationDef g_formations[] = {")
    for fname, slots in FORMATIONS.items():
        e.raw_c("    { \"%s\", {" % fname)
        for s in slots:
            e.raw_c("        { \"%s\", %d, %d }," % (s["enemy"], s["x"], s["y"]))
        for _ in range(3 - len(slots)):
            e.raw_c("        { 0, 0, 0 },")
        e.raw_c("    }, %d }," % len(slots))
    e.raw_c("    { 0 }")
    e.raw_c("};")
    e.raw_c("#define FORMATION_COUNT %d" % len(FORMATIONS))

    # Extern declarations for C files
    e.raw_h("extern const EnemyDef g_enemy_defs[];")
    e.raw_h("extern const EnemyArtDef g_enemy_arts[];")
    e.raw_h("extern const FormationDef g_formations[];")
    e.raw_h("#define ENEMY_COUNT %d" % len(ENEMIES))
    e.raw_h("#define ART_ENEMY_COUNT %d" % (len(ENEMY_ARTS) + 1))
    e.raw_h("#define FORMATION_COUNT %d" % len(FORMATIONS))

    e.write()
    print("enemy_data: %d enemies, %d arts, %d formations" % (len(ENEMIES), len(ENEMY_ARTS), len(FORMATIONS)))

if __name__ == "__main__":
    main()