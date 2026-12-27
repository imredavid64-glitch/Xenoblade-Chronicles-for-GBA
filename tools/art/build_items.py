"""Build item, gem, equipment, and skill data tables. Run from repository root."""
import os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
from gbalib import Emitter

# ================================================================ GEM SYSTEM
# 9 gem types, 6 tiers each (I-VI)
GEM_TYPES = [
    {"id": "GEM_ATTACK", "name": "Attack", "stat": "atk", "color": "#FF4444"},
    {"id": "GEM_ETHER", "name": "Ether", "stat": "ether", "color": "#AA44FF"},
    {"id": "GEM_AGILITY", "name": "Agility", "stat": "agi", "color": "#44FFAA"},
    {"id": "GEM_HP", "name": "HP", "stat": "hp", "color": "#FF44AA"},
    {"id": "GEM_TALENT", "name": "Talent", "stat": "talent", "color": "#FFD444"},
    {"id": "GEM_DEFENSE", "name": "Defense", "stat": "def", "color": "#4488FF"},
    {"id": "GEM_CRITICAL", "name": "Critical", "stat": "crit", "color": "#FF8800"},
    {"id": "GEM_BLOCK", "name": "Block", "stat": "block", "color": "#8844FF"},
    {"id": "GEM_HEALING", "name": "Healing", "stat": "heal", "color": "#44FF88"},
]

GEM_TIER_VALUES = {
    "GEM_ATTACK":   [5, 12, 22, 35, 55, 80],
    "GEM_ETHER":    [5, 12, 22, 35, 55, 80],
    "GEM_AGILITY":  [3, 8, 15, 25, 40, 60],
    "GEM_HP":       [20, 50, 90, 150, 250, 400],
    "GEM_TALENT":   [10, 25, 45, 70, 110, 160],
    "GEM_DEFENSE":  [3, 8, 15, 25, 40, 60],
    "GEM_CRITICAL": [2, 5, 9, 14, 22, 30],  # percent
    "GEM_BLOCK":    [3, 7, 12, 19, 28, 40],  # percent
    "GEM_HEALING":  [5, 12, 22, 35, 55, 80],  # percent
}

# ================================================================ EQUIPMENT
# Weapon, Armor, Accessory per character
# 8 tiers per act (Common, Uncommon, Rare, Epic, Legendary, Mythic, Divine, Ultimate)
EQUIPMENT = [
    # Shulk weapons (Monado variants)
    {"id": "W_SHULK_1", "char": 0, "slot": 0, "name": "Wooden Sword", "tier": 0, "atk": 8, "def": 0, "ether": 0, "agi": 0, "gem_slots": 0, "buy": 50, "sell": 10},
    {"id": "W_SHULK_2", "char": 0, "slot": 0, "name": "Iron Blade", "tier": 1, "atk": 16, "def": 0, "ether": 0, "agi": 0, "gem_slots": 1, "buy": 500, "sell": 100},
    {"id": "W_SHULK_3", "char": 0, "slot": 0, "name": "Steel Sword", "tier": 2, "atk": 28, "def": 0, "ether": 0, "agi": 2, "gem_slots": 1, "buy": 2000, "sell": 400},
    {"id": "W_SHULK_4", "char": 0, "slot": 0, "name": "Monado Replica", "tier": 3, "atk": 42, "def": 0, "ether": 5, "agi": 3, "gem_slots": 2, "buy": 8000, "sell": 1600},
    {"id": "W_SHULK_5", "char": 0, "slot": 0, "name": "Monado I", "tier": 4, "atk": 60, "def": 0, "ether": 10, "agi": 5, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "W_SHULK_6", "char": 0, "slot": 0, "name": "Monado II", "tier": 5, "atk": 85, "def": 0, "ether": 20, "agi": 8, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_SHULK_7", "char": 0, "slot": 0, "name": "Monado III", "tier": 6, "atk": 120, "def": 0, "ether": 35, "agi": 12, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_SHULK_8", "char": 0, "slot": 0, "name": "True Monado", "tier": 7, "atk": 180, "def": 0, "ether": 50, "agi": 20, "gem_slots": 3, "buy": 0, "sell": 0},

    # Reyn weapons (Gunlances)
    {"id": "W_REYN_1", "char": 1, "slot": 0, "name": "Iron Lance", "tier": 0, "atk": 10, "def": 2, "ether": 0, "agi": -2, "gem_slots": 0, "buy": 80, "sell": 15},
    {"id": "W_REYN_2", "char": 1, "slot": 0, "name": "Steel Gunlance", "tier": 1, "atk": 18, "def": 4, "ether": 0, "agi": -1, "gem_slots": 1, "buy": 600, "sell": 120},
    {"id": "W_REYN_3", "char": 1, "slot": 0, "name": "Heavy Gunlance", "tier": 2, "atk": 30, "def": 6, "ether": 0, "agi": 0, "gem_slots": 1, "buy": 2500, "sell": 500},
    {"id": "W_REYN_4", "char": 1, "slot": 0, "name": "Anti-Mechon Lance", "tier": 3, "atk": 45, "def": 8, "ether": 3, "agi": 2, "gem_slots": 2, "buy": 10000, "sell": 2000},
    {"id": "W_REYN_5", "char": 1, "slot": 0, "name": "Gaur Plain Guardian", "tier": 4, "atk": 62, "def": 12, "ether": 8, "agi": 4, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "W_REYN_6", "char": 1, "slot": 0, "name": "Bionis Leg Breaker", "tier": 5, "atk": 88, "def": 18, "ether": 15, "agi": 6, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_REYN_7", "char": 1, "slot": 0, "name": "Titan Slayer", "tier": 6, "atk": 125, "def": 25, "ether": 25, "agi": 10, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_REYN_8", "char": 1, "slot": 0, "name": "Mechonis Crusher", "tier": 7, "atk": 190, "def": 35, "ether": 40, "agi": 15, "gem_slots": 3, "buy": 0, "sell": 0},

    # Fiora weapons (Dual blades)
    {"id": "W_FIORA_1", "char": 2, "slot": 0, "name": "Twin Knives", "tier": 0, "atk": 6, "def": 0, "ether": 2, "agi": 4, "gem_slots": 0, "buy": 60, "sell": 12},
    {"id": "W_FIORA_2", "char": 2, "slot": 0, "name": "Steel Daggers", "tier": 1, "atk": 14, "def": 0, "ether": 4, "agi": 6, "gem_slots": 1, "buy": 550, "sell": 110},
    {"id": "W_FIORA_3", "char": 2, "slot": 0, "name": "Wind Blades", "tier": 2, "atk": 24, "def": 0, "ether": 8, "agi": 10, "gem_slots": 1, "buy": 2200, "sell": 440},
    {"id": "W_FIORA_4", "char": 2, "slot": 0, "name": "Machina Blades", "tier": 3, "atk": 38, "def": 0, "ether": 15, "agi": 14, "gem_slots": 2, "buy": 9000, "sell": 1800},
    {"id": "W_FIORA_5", "char": 2, "slot": 0, "name": "Faced Mechon Blades", "tier": 4, "atk": 55, "def": 0, "ether": 25, "agi": 20, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "W_FIORA_6", "char": 2, "slot": 0, "name": "High Entia Twinblades", "tier": 5, "atk": 78, "def": 0, "ether": 38, "agi": 28, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_FIORA_7", "char": 2, "slot": 0, "name": "Monado Replica Blades", "tier": 6, "atk": 110, "def": 0, "ether": 55, "agi": 40, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_FIORA_8", "char": 2, "slot": 0, "name": "True Dual Monado", "tier": 7, "atk": 165, "def": 0, "ether": 80, "agi": 60, "gem_slots": 3, "buy": 0, "sell": 0},

    # Dunban weapons (Katanas)
    {"id": "W_DUNBAN_1", "char": 3, "slot": 0, "name": "Training Katana", "tier": 0, "atk": 12, "def": 0, "ether": 0, "agi": 3, "gem_slots": 0, "buy": 100, "sell": 20},
    {"id": "W_DUNBAN_2", "char": 3, "slot": 0, "name": "Steel Katana", "tier": 1, "atk": 20, "def": 0, "ether": 0, "agi": 5, "gem_slots": 1, "buy": 700, "sell": 140},
    {"id": "W_DUNBAN_3", "char": 3, "slot": 0, "name": "Masamune", "tier": 2, "atk": 34, "def": 0, "ether": 3, "agi": 8, "gem_slots": 1, "buy": 3000, "sell": 600},
    {"id": "W_DUNBAN_4", "char": 3, "slot": 0, "name": "Muramasa", "tier": 3, "atk": 50, "def": 0, "ether": 8, "agi": 12, "gem_slots": 2, "buy": 12000, "sell": 2400},
    {"id": "W_DUNBAN_5", "char": 3, "slot": 0, "name": "Peerless Blade", "tier": 4, "atk": 68, "def": 0, "ether": 15, "agi": 18, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "W_DUNBAN_6", "char": 3, "slot": 0, "name": "Worldly Katana", "tier": 5, "atk": 95, "def": 0, "ether": 25, "agi": 25, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_DUNBAN_7", "char": 3, "slot": 0, "name": "Blossom Dance Blade", "tier": 6, "atk": 135, "def": 0, "ether": 40, "agi": 35, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_DUNBAN_8", "char": 3, "slot": 0, "name": "Soaring Tempest", "tier": 7, "atk": 200, "def": 0, "ether": 60, "agi": 50, "gem_slots": 3, "buy": 0, "sell": 0},

    # Melia weapons (Staves)
    {"id": "W_MELIA_1", "char": 4, "slot": 0, "name": "Apprentice Staff", "tier": 0, "atk": 4, "def": 0, "ether": 10, "agi": 2, "gem_slots": 0, "buy": 80, "sell": 15},
    {"id": "W_MELIA_2", "char": 4, "slot": 0, "name": "Ether Staff", "tier": 1, "atk": 8, "def": 0, "ether": 18, "agi": 4, "gem_slots": 1, "buy": 650, "sell": 130},
    {"id": "W_MELIA_3", "char": 4, "slot": 0, "name": "Summoner Staff", "tier": 2, "atk": 14, "def": 0, "ether": 30, "agi": 6, "gem_slots": 1, "buy": 2800, "sell": 560},
    {"id": "W_MELIA_4", "char": 4, "slot": 0, "name": "High Entia Scepter", "tier": 3, "atk": 22, "def": 0, "ether": 45, "agi": 10, "gem_slots": 2, "buy": 11000, "sell": 2200},
    {"id": "W_MELIA_5", "char": 4, "slot": 0, "name": "Starlight Rod", "tier": 4, "atk": 30, "def": 0, "ether": 65, "agi": 15, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "W_MELIA_6", "char": 4, "slot": 0, "name": "Empress Staff", "tier": 5, "atk": 42, "def": 0, "ether": 90, "agi": 22, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_MELIA_7", "char": 4, "slot": 0, "name": "Monado Staff", "tier": 6, "atk": 58, "def": 0, "ether": 125, "agi": 32, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_MELIA_8", "char": 4, "slot": 0, "name": "Godslayer Scepter", "tier": 7, "atk": 80, "def": 0, "ether": 180, "agi": 45, "gem_slots": 3, "buy": 0, "sell": 0},

    # TESS weapons (Gun-Blade Rifle)
    {"id": "W_TESS_1", "char": 5, "slot": 0, "name": "Training Rifle", "tier": 0, "atk": 10, "def": 0, "ether": 4, "agi": 3, "gem_slots": 0, "buy": 100, "sell": 20},
    {"id": "W_TESS_2", "char": 5, "slot": 0, "name": "Scout Carbine", "tier": 1, "atk": 18, "def": 0, "ether": 8, "agi": 5, "gem_slots": 1, "buy": 700, "sell": 140},
    {"id": "W_TESS_3", "char": 5, "slot": 0, "name": "Marksman Rifle", "tier": 2, "atk": 30, "def": 0, "ether": 15, "agi": 8, "gem_slots": 1, "buy": 3000, "sell": 600},
    {"id": "W_TESS_4", "char": 5, "slot": 0, "name": "Tactical Gunblade", "tier": 3, "atk": 46, "def": 0, "ether": 25, "agi": 12, "gem_slots": 2, "buy": 12000, "sell": 2400},
    {"id": "W_TESS_5", "char": 5, "slot": 0, "name": "Ether Sniper", "tier": 4, "atk": 62, "def": 0, "ether": 40, "agi": 18, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "W_TESS_6", "char": 5, "slot": 0, "name": "Longshot Array", "tier": 5, "atk": 88, "def": 0, "ether": 60, "agi": 25, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_TESS_7", "char": 5, "slot": 0, "name": "Monado Rifle", "tier": 6, "atk": 125, "def": 0, "ether": 90, "agi": 35, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_TESS_8", "char": 5, "slot": 0, "name": "Aether Marksman", "tier": 7, "atk": 185, "def": 0, "ether": 130, "agi": 50, "gem_slots": 3, "buy": 0, "sell": 0},

    # PIP weapons (Wrench/Hammer)
    {"id": "W_PIP_1", "char": 6, "slot": 0, "name": "Toy Wrench", "tier": 0, "atk": 8, "def": 1, "ether": 2, "agi": 5, "gem_slots": 0, "buy": 80, "sell": 15},
    {"id": "W_PIP_2", "char": 6, "slot": 0, "name": "Mechanic's Hammer", "tier": 1, "atk": 16, "def": 2, "ether": 5, "agi": 7, "gem_slots": 1, "buy": 600, "sell": 120},
    {"id": "W_PIP_3", "char": 6, "slot": 0, "name": "Gear Grinder", "tier": 2, "atk": 28, "def": 3, "ether": 10, "agi": 10, "gem_slots": 1, "buy": 2500, "sell": 500},
    {"id": "W_PIP_4", "char": 6, "slot": 0, "name": "Turbo Wrench", "tier": 3, "atk": 44, "def": 5, "ether": 18, "agi": 14, "gem_slots": 2, "buy": 10000, "sell": 2000},
    {"id": "W_PIP_5", "char": 6, "slot": 0, "name": "Ether Toolkit", "tier": 4, "atk": 60, "def": 8, "ether": 30, "agi": 20, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "W_PIP_6", "char": 6, "slot": 0, "name": "Bionis Buster", "tier": 5, "atk": 85, "def": 12, "ether": 45, "agi": 28, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_PIP_7", "char": 6, "slot": 0, "name": "Mechonis Fixer", "tier": 6, "atk": 120, "def": 18, "ether": 65, "agi": 38, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "W_PIP_8", "char": 6, "slot": 0, "name": "World Wrench", "tier": 7, "atk": 175, "def": 28, "ether": 95, "agi": 55, "gem_slots": 3, "buy": 0, "sell": 0},

    # Armor - shared pool with character-specific variants
    {"id": "A_SHULK_1", "char": 0, "slot": 1, "name": "Leather Vest", "tier": 0, "atk": 0, "def": 4, "ether": 0, "agi": 1, "gem_slots": 0, "buy": 40, "sell": 8},
    {"id": "A_SHULK_2", "char": 0, "slot": 1, "name": "Chain Mail", "tier": 1, "atk": 0, "def": 10, "ether": 0, "agi": 0, "gem_slots": 1, "buy": 400, "sell": 80},
    {"id": "A_SHULK_3", "char": 0, "slot": 1, "name": "Plate Armor", "tier": 2, "atk": 0, "def": 18, "ether": 0, "agi": -2, "gem_slots": 1, "buy": 1800, "sell": 360},
    {"id": "A_SHULK_4", "char": 0, "slot": 1, "name": "Mechon Armor", "tier": 3, "atk": 2, "def": 28, "ether": 5, "agi": 0, "gem_slots": 2, "buy": 7000, "sell": 1400},
    {"id": "A_SHULK_5", "char": 0, "slot": 1, "name": "Bionis Hide", "tier": 4, "atk": 4, "def": 38, "ether": 10, "agi": 2, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "A_SHULK_6", "char": 0, "slot": 1, "name": "Monado Armor", "tier": 5, "atk": 6, "def": 52, "ether": 18, "agi": 5, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_SHULK_7", "char": 0, "slot": 1, "name": "True Monado Armor", "tier": 6, "atk": 10, "def": 70, "ether": 30, "agi": 8, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_SHULK_8", "char": 0, "slot": 1, "name": "God Armor", "tier": 7, "atk": 15, "def": 95, "ether": 45, "agi": 12, "gem_slots": 3, "buy": 0, "sell": 0},

    {"id": "A_REYN_1", "char": 1, "slot": 1, "name": "Heavy Plate", "tier": 0, "atk": 0, "def": 8, "ether": 0, "agi": -2, "gem_slots": 0, "buy": 60, "sell": 12},
    {"id": "A_REYN_2", "char": 1, "slot": 1, "name": "Full Plate", "tier": 1, "atk": 0, "def": 16, "ether": 0, "agi": -3, "gem_slots": 1, "buy": 500, "sell": 100},
    {"id": "A_REYN_3", "char": 1, "slot": 1, "name": "Mechon Plate", "tier": 2, "atk": 0, "def": 26, "ether": 0, "agi": -2, "gem_slots": 1, "buy": 2200, "sell": 440},
    {"id": "A_REYN_4", "char": 1, "slot": 1, "name": "Guardian Armor", "tier": 3, "atk": 0, "def": 38, "ether": 5, "agi": -1, "gem_slots": 2, "buy": 9000, "sell": 1800},
    {"id": "A_REYN_5", "char": 1, "slot": 1, "name": "Titan Guard", "tier": 4, "atk": 0, "def": 52, "ether": 10, "agi": 1, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "A_REYN_6", "char": 1, "slot": 1, "name": "Bionis Bulwark", "tier": 5, "atk": 0, "def": 70, "ether": 18, "agi": 3, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_REYN_7", "char": 1, "slot": 1, "name": "Mechonis Wall", "tier": 6, "atk": 0, "def": 92, "ether": 28, "agi": 5, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_REYN_8", "char": 1, "slot": 1, "name": "Absolute Defense", "tier": 7, "atk": 0, "def": 120, "ether": 40, "agi": 8, "gem_slots": 3, "buy": 0, "sell": 0},

    {"id": "A_FIORA_1", "char": 2, "slot": 1, "name": "Light Tunic", "tier": 0, "atk": 0, "def": 3, "ether": 2, "agi": 3, "gem_slots": 0, "buy": 50, "sell": 10},
    {"id": "A_FIORA_2", "char": 2, "slot": 1, "name": "Silk Robe", "tier": 1, "atk": 0, "def": 7, "ether": 5, "agi": 5, "gem_slots": 1, "buy": 450, "sell": 90},
    {"id": "A_FIORA_3", "char": 2, "slot": 1, "name": "Wind Garb", "tier": 2, "atk": 1, "def": 12, "ether": 10, "agi": 8, "gem_slots": 1, "buy": 2000, "sell": 400},
    {"id": "A_FIORA_4", "char": 2, "slot": 1, "name": "Machina Suit", "tier": 3, "atk": 2, "def": 20, "ether": 18, "agi": 12, "gem_slots": 2, "buy": 8500, "sell": 1700},
    {"id": "A_FIORA_5", "char": 2, "slot": 1, "name": "High Entia Vestment", "tier": 4, "atk": 3, "def": 28, "ether": 30, "agi": 18, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "A_FIORA_6", "char": 2, "slot": 1, "name": "Monado Weave", "tier": 5, "atk": 4, "def": 38, "ether": 45, "agi": 25, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_FIORA_7", "char": 2, "slot": 1, "name": "True Ether Garb", "tier": 6, "atk": 5, "def": 50, "ether": 65, "agi": 35, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_FIORA_8", "char": 2, "slot": 1, "name": "Goddess Raiment", "tier": 7, "atk": 8, "def": 65, "ether": 90, "agi": 50, "gem_slots": 3, "buy": 0, "sell": 0},

    {"id": "A_DUNBAN_1", "char": 3, "slot": 1, "name": "Traveler's Gi", "tier": 0, "atk": 0, "def": 5, "ether": 0, "agi": 2, "gem_slots": 0, "buy": 70, "sell": 14},
    {"id": "A_DUNBAN_2", "char": 3, "slot": 1, "name": "Reinforced Gi", "tier": 1, "atk": 0, "def": 11, "ether": 0, "agi": 3, "gem_slots": 1, "buy": 550, "sell": 110},
    {"id": "A_DUNBAN_3", "char": 3, "slot": 1, "name": "Master's Gi", "tier": 2, "atk": 0, "def": 18, "ether": 3, "agi": 6, "gem_slots": 1, "buy": 2500, "sell": 500},
    {"id": "A_DUNBAN_4", "char": 3, "slot": 1, "name": "Peerless Gi", "tier": 3, "atk": 2, "def": 26, "ether": 8, "agi": 10, "gem_slots": 2, "buy": 10000, "sell": 2000},
    {"id": "A_DUNBAN_5", "char": 3, "slot": 1, "name": "Evasion Mantle", "tier": 4, "atk": 3, "def": 34, "ether": 15, "agi": 15, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "A_DUNBAN_6", "char": 3, "slot": 1, "name": "Blossom Gi", "tier": 5, "atk": 5, "def": 44, "ether": 25, "agi": 22, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_DUNBAN_7", "char": 3, "slot": 1, "name": "Tempest Mantle", "tier": 6, "atk": 8, "def": 56, "ether": 38, "agi": 32, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_DUNBAN_8", "char": 3, "slot": 1, "name": "Soaring Raiment", "tier": 7, "atk": 12, "def": 70, "ether": 55, "agi": 45, "gem_slots": 3, "buy": 0, "sell": 0},

    {"id": "A_MELIA_1", "char": 4, "slot": 1, "name": "Apprentice Robe", "tier": 0, "atk": 0, "def": 2, "ether": 5, "agi": 2, "gem_slots": 0, "buy": 50, "sell": 10},
    {"id": "A_MELIA_2", "char": 4, "slot": 1, "name": "Ether Robe", "tier": 1, "atk": 0, "def": 6, "ether": 12, "agi": 4, "gem_slots": 1, "buy": 500, "sell": 100},
    {"id": "A_MELIA_3", "char": 4, "slot": 1, "name": "Summoner Robe", "tier": 2, "atk": 0, "def": 10, "ether": 22, "agi": 6, "gem_slots": 1, "buy": 2200, "sell": 440},
    {"id": "A_MELIA_4", "char": 4, "slot": 1, "name": "High Entia Robe", "tier": 3, "atk": 0, "def": 16, "ether": 35, "agi": 10, "gem_slots": 2, "buy": 9000, "sell": 1800},
    {"id": "A_MELIA_5", "char": 4, "slot": 1, "name": "Starlight Robe", "tier": 4, "atk": 0, "def": 22, "ether": 50, "agi": 15, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "A_MELIA_6", "char": 4, "slot": 1, "name": "Empress Robe", "tier": 5, "atk": 0, "def": 30, "ether": 70, "agi": 22, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_MELIA_7", "char": 4, "slot": 1, "name": "Monado Robe", "tier": 6, "atk": 0, "def": 40, "ether": 95, "agi": 30, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_MELIA_8", "char": 4, "slot": 1, "name": "Divine Raiment", "tier": 7, "atk": 0, "def": 52, "ether": 130, "agi": 42, "gem_slots": 3, "buy": 0, "sell": 0},

    # TESS armor (Travelling Coat)
    {"id": "A_TESS_1", "char": 5, "slot": 1, "name": "Traveller's Coat", "tier": 0, "atk": 0, "def": 4, "ether": 3, "agi": 3, "gem_slots": 0, "buy": 60, "sell": 12},
    {"id": "A_TESS_2", "char": 5, "slot": 1, "name": "Scout Jacket", "tier": 1, "atk": 0, "def": 10, "ether": 8, "agi": 5, "gem_slots": 1, "buy": 550, "sell": 110},
    {"id": "A_TESS_3", "char": 5, "slot": 1, "name": "Field Medic Coat", "tier": 2, "atk": 0, "def": 16, "ether": 15, "agi": 8, "gem_slots": 1, "buy": 2500, "sell": 500},
    {"id": "A_TESS_4", "char": 5, "slot": 1, "name": "Tactical Trench", "tier": 3, "atk": 1, "def": 24, "ether": 22, "agi": 11, "gem_slots": 2, "buy": 10000, "sell": 2000},
    {"id": "A_TESS_5", "char": 5, "slot": 1, "name": "Etherweave Coat", "tier": 4, "atk": 2, "def": 32, "ether": 35, "agi": 16, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "A_TESS_6", "char": 5, "slot": 1, "name": "Longshot Garment", "tier": 5, "atk": 3, "def": 44, "ether": 50, "agi": 22, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_TESS_7", "char": 5, "slot": 1, "name": "Monado Trench", "tier": 6, "atk": 5, "def": 58, "ether": 70, "agi": 30, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_TESS_8", "char": 5, "slot": 1, "name": "Aether Coat", "tier": 7, "atk": 8, "def": 75, "ether": 95, "agi": 42, "gem_slots": 3, "buy": 0, "sell": 0},

    # PIP armor (Tinkerer Gear)
    {"id": "A_PIP_1", "char": 6, "slot": 1, "name": "Apprentice Apron", "tier": 0, "atk": 0, "def": 3, "ether": 2, "agi": 4, "gem_slots": 0, "buy": 50, "sell": 10},
    {"id": "A_PIP_2", "char": 6, "slot": 1, "name": "Mechanic Overalls", "tier": 1, "atk": 0, "def": 8, "ether": 5, "agi": 6, "gem_slots": 1, "buy": 450, "sell": 90},
    {"id": "A_PIP_3", "char": 6, "slot": 1, "name": "Gear-Spattered Gi", "tier": 2, "atk": 1, "def": 14, "ether": 10, "agi": 9, "gem_slots": 1, "buy": 2200, "sell": 440},
    {"id": "A_PIP_4", "char": 6, "slot": 1, "name": "Turbo Apron", "tier": 3, "atk": 2, "def": 22, "ether": 18, "agi": 13, "gem_slots": 2, "buy": 9000, "sell": 1800},
    {"id": "A_PIP_5", "char": 6, "slot": 1, "name": "Ether-Fitted Gear", "tier": 4, "atk": 3, "def": 30, "ether": 30, "agi": 18, "gem_slots": 2, "buy": 0, "sell": 0},
    {"id": "A_PIP_6", "char": 6, "slot": 1, "name": "Bionis Workwear", "tier": 5, "atk": 4, "def": 40, "ether": 45, "agi": 25, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_PIP_7", "char": 6, "slot": 1, "name": "Mechonis Overalls", "tier": 6, "atk": 6, "def": 52, "ether": 65, "agi": 35, "gem_slots": 3, "buy": 0, "sell": 0},
    {"id": "A_PIP_8", "char": 6, "slot": 1, "name": "World Artisan Gear", "tier": 7, "atk": 10, "def": 68, "ether": 90, "agi": 48, "gem_slots": 3, "buy": 0, "sell": 0},

    # Accessories
    {"id": "AC_1", "char": -1, "slot": 2, "name": "Wooden Charm", "tier": 0, "atk": 0, "def": 0, "ether": 0, "agi": 1, "gem_slots": 0, "buy": 30, "sell": 6, "hp_bonus": 0, "talent_bonus": 0},
    {"id": "AC_2", "char": -1, "slot": 2, "name": "Iron Pendant", "tier": 1, "atk": 1, "def": 1, "ether": 0, "agi": 1, "gem_slots": 0, "buy": 200, "sell": 40, "hp_bonus": 10, "talent_bonus": 0},
    {"id": "AC_3", "char": -1, "slot": 2, "name": "Ether Crystal", "tier": 1, "atk": 0, "def": 0, "ether": 3, "agi": 0, "gem_slots": 0, "buy": 200, "sell": 40, "hp_bonus": 0, "talent_bonus": 5},
    {"id": "AC_4", "char": -1, "slot": 2, "name": "Agility Anklet", "tier": 2, "atk": 0, "def": 0, "ether": 0, "agi": 5, "gem_slots": 0, "buy": 800, "sell": 160, "hp_bonus": 0, "talent_bonus": 0},
    {"id": "AC_5", "char": -1, "slot": 2, "name": "HP Ring", "tier": 2, "atk": 0, "def": 2, "ether": 0, "agi": 0, "gem_slots": 0, "buy": 800, "sell": 160, "hp_bonus": 30, "talent_bonus": 0},
    {"id": "AC_6", "char": -1, "slot": 2, "name": "Talent Brooch", "tier": 2, "atk": 0, "def": 0, "ether": 2, "agi": 0, "gem_slots": 0, "buy": 800, "sell": 160, "hp_bonus": 0, "talent_bonus": 15},
    {"id": "AC_7", "char": -1, "slot": 2, "name": "Power Wrist", "tier": 3, "atk": 4, "def": 0, "ether": 0, "agi": 0, "gem_slots": 1, "buy": 3000, "sell": 600, "hp_bonus": 0, "talent_bonus": 0},
    {"id": "AC_8", "char": -1, "slot": 2, "name": "Guardian Ring", "tier": 3, "atk": 0, "def": 5, "ether": 0, "agi": -1, "gem_slots": 1, "buy": 3000, "sell": 600, "hp_bonus": 20, "talent_bonus": 0},
    {"id": "AC_9", "char": -1, "slot": 2, "name": "Ether Amulet", "tier": 3, "atk": 0, "def": 0, "ether": 8, "agi": 2, "gem_slots": 1, "buy": 3000, "sell": 600, "hp_bonus": 0, "talent_bonus": 10},
    {"id": "AC_10", "char": -1, "slot": 2, "name": "Swift Feather", "tier": 4, "atk": 2, "def": 0, "ether": 0, "agi": 10, "gem_slots": 1, "buy": 0, "sell": 0, "hp_bonus": 0, "talent_bonus": 0},
    {"id": "AC_11", "char": -1, "slot": 2, "name": "Life Gem", "tier": 4, "atk": 0, "def": 3, "ether": 0, "agi": 0, "gem_slots": 1, "buy": 0, "sell": 0, "hp_bonus": 50, "talent_bonus": 0},
    {"id": "AC_12", "char": -1, "slot": 2, "name": "Talent Crown", "tier": 4, "atk": 0, "def": 0, "ether": 5, "agi": 0, "gem_slots": 1, "buy": 0, "sell": 0, "hp_bonus": 0, "talent_bonus": 25},
    {"id": "AC_13", "char": -1, "slot": 2, "name": "Bionis Blessing", "tier": 5, "atk": 3, "def": 3, "ether": 5, "agi": 3, "gem_slots": 2, "buy": 0, "sell": 0, "hp_bonus": 30, "talent_bonus": 15},
    {"id": "AC_14", "char": -1, "slot": 2, "name": "Mechonis Curse", "tier": 5, "atk": 5, "def": -3, "ether": 10, "agi": 5, "gem_slots": 2, "buy": 0, "sell": 0, "hp_bonus": 0, "talent_bonus": 0},  # cursed
    {"id": "AC_15", "char": -1, "slot": 2, "name": "Monado Pendant", "tier": 6, "atk": 5, "def": 5, "ether": 15, "agi": 8, "gem_slots": 2, "buy": 0, "sell": 0, "hp_bonus": 40, "talent_bonus": 20},
    {"id": "AC_16", "char": -1, "slot": 2, "name": "True Monado Charm", "tier": 7, "atk": 8, "def": 8, "ether": 25, "agi": 12, "gem_slots": 3, "buy": 0, "sell": 0, "hp_bonus": 60, "talent_bonus": 35},
]

# ================================================================ ITEMS / COLLECTIBLES
ITEMS = [
    # Healing items
    {"id": "ITEM_HEAL_SMALL", "name": "Healing Potion", "type": 0, "value": 50, "price": 20, "desc": "Restores 50 HP"},
    {"id": "ITEM_HEAL_MED", "name": "High Potion", "type": 0, "value": 150, "price": 80, "desc": "Restores 150 HP"},
    {"id": "ITEM_HEAL_LARGE", "name": "Max Potion", "type": 0, "value": 999, "price": 300, "desc": "Restores all HP"},
    {"id": "ITEM_TALENT_SMALL", "name": "Ether Syrup", "type": 1, "value": 20, "price": 30, "desc": "Restores 20 Talent Gauge"},
    {"id": "ITEM_TALENT_LARGE", "name": "Ether Elixir", "type": 1, "value": 50, "price": 120, "desc": "Restores 50 Talent Gauge"},
    {"id": "ITEM_REVIVE", "name": "Revive Orb", "type": 2, "value": 1, "price": 500, "desc": "Revives fallen ally with 50% HP"},
    {"id": "ITEM_CURE", "name": "Cleanse Water", "type": 3, "value": 0, "price": 40, "desc": "Cures all status effects"},

    # Battle items
    {"id": "ITEM_ATK_UP", "name": "Power Oil", "type": 4, "value": 25, "price": 60, "desc": "Boosts physical damage for battle"},
    {"id": "ITEM_ETH_UP", "name": "Ether Oil", "type": 5, "value": 25, "price": 60, "desc": "Boosts ether damage for battle"},
    {"id": "ITEM_DEF_UP", "name": "Guard Oil", "type": 6, "value": 25, "price": 60, "desc": "Boosts defense for battle"},
    {"id": "ITEM_SPD_UP", "name": "Speed Oil", "type": 7, "value": 25, "price": 60, "desc": "Boosts agility for battle"},

    # Crafting materials
    {"id": "ITEM_SCRAP_METAL", "name": "Scrap Metal", "type": 8, "value": 0, "price": 15, "desc": "Common crafting material"},
    {"id": "ITEM_QUALITY_PART", "name": "Quality Part", "type": 8, "value": 0, "price": 100, "desc": "Uncommon crafting material"},
    {"id": "ITEM_FACED_CORE", "name": "Faced Core", "type": 8, "value": 0, "price": 1000, "desc": "Rare crafting material"},
    {"id": "ITEM_BUNNIT_MEAT", "name": "Bunnit Meat", "type": 8, "value": 0, "price": 8, "desc": "Cooking ingredient"},
    {"id": "ITEM_POISON_SAC", "name": "Poison Sac", "type": 8, "value": 0, "price": 50, "desc": "Crafting material"},
    {"id": "ITEM_SPIDER_SILK", "name": "Spider Silk", "type": 8, "value": 0, "price": 80, "desc": "Crafting material"},
    {"id": "ITEM_DINO_SCALE", "name": "Dino Scale", "type": 8, "value": 0, "price": 300, "desc": "Rare crafting material"},
    {"id": "ITEM_FIRE_GLAND", "name": "Fire Gland", "type": 8, "value": 0, "price": 120, "desc": "Crafting material"},
    {"id": "ITEM_SPORE_CAP", "name": "Spore Cap", "type": 8, "value": 0, "price": 60, "desc": "Crafting material"},
    {"id": "ITEM_FOG_ESSENCE", "name": "Fog Essence", "type": 8, "value": 0, "price": 400, "desc": "Rare crafting material"},
    {"id": "ITEM_ADVANCED_CIRCUIT", "name": "Advanced Circuit", "type": 8, "value": 0, "price": 500, "desc": "Rare crafting material"},
    {"id": "ITEM_M42_CORE", "name": "M42 Core", "type": 8, "value": 0, "price": 800, "desc": "Rare crafting material"},
    {"id": "ITEM_M82_CHIP", "name": "M82 Chip", "type": 8, "value": 0, "price": 1200, "desc": "Rare crafting material"},
    {"id": "ITEM_ENTIA_MEDAL", "name": "Entia Medal", "type": 8, "value": 0, "price": 1500, "desc": "Rare crafting material"},
    {"id": "ITEM_TELETHIA_FANG", "name": "Telethia Fang", "type": 8, "value": 0, "price": 5000, "desc": "Legendary crafting material"},
    {"id": "ITEM_XORD_HAMMER", "name": "Xord's Hammer", "type": 8, "value": 0, "price": 3000, "desc": "Boss drop"},
    {"id": "ITEM_METAL_FACE_PLATE", "name": "Metal Face Plate", "type": 8, "value": 0, "price": 5000, "desc": "Boss drop"},
    {"id": "ITEM_EGIL_CORE", "name": "Egil's Core", "type": 8, "value": 0, "price": 10000, "desc": "Boss drop"},
    {"id": "ITEM_MONADO_SHARD", "name": "Monado Shard", "type": 8, "value": 0, "price": 0, "desc": "Final boss drop"},

    # Collectibles (for Collectipedia)
    {"id": "COL_FLOWER_1", "name": "Bionis Blossom", "type": 9, "value": 0, "price": 50, "area": "Colony 9", "desc": "A flower that blooms on the Bionis"},
    {"id": "COL_FLOWER_2", "name": "Gaur Lily", "type": 9, "value": 0, "price": 80, "area": "Gaur Plain", "desc": "Golden lily of the plains"},
    {"id": "COL_FLOWER_3", "name": "Makna Orchid", "type": 9, "value": 0, "price": 120, "area": "Makna Forest", "desc": "Rare forest orchid"},
    {"id": "COL_FLOWER_4", "name": "Satorl Glowcap", "type": 9, "value": 0, "price": 200, "area": "Satorl Marsh", "desc": "Bioluminescent mushroom"},
    {"id": "COL_FLOWER_5", "name": "Eryth Sea Rose", "type": 9, "value": 0, "price": 300, "area": "Eryth Sea", "desc": "Rose that grows on water"},
    {"id": "COL_FLOWER_6", "name": "Alcamoth Iris", "type": 9, "value": 0, "price": 400, "area": "Alcamoth", "desc": "High Entia royal flower"},
    {"id": "COL_FLOWER_7", "name": "Mechonis Gear Flower", "type": 9, "value": 0, "price": 500, "area": "Mechonis Field", "desc": "Mechanical flower"},
    {"id": "COL_FLOWER_8", "name": "Memory Space Bloom", "type": 9, "value": 0, "price": 1000, "area": "Memory Space", "desc": "Transcendent flower"},

    {"id": "COL_INSECT_1", "name": "Colony Beetle", "type": 9, "value": 0, "price": 30, "area": "Colony 9", "desc": "Common beetle"},
    {"id": "COL_INSECT_2", "name": "Gaur Butterfly", "type": 9, "value": 0, "price": 60, "area": "Gaur Plain", "desc": "Colorful plains butterfly"},
    {"id": "COL_INSECT_3", "name": "Makna Mantis", "type": 9, "value": 0, "price": 100, "area": "Makna Forest", "desc": "Praying mantis variant"},
    {"id": "COL_INSECT_4", "name": "Satorl Water Strider", "type": 9, "value": 0, "price": 150, "area": "Satorl Marsh", "desc": "Skims across marsh water"},
    {"id": "COL_INSECT_5", "name": "Eryth Skyfish", "type": 9, "value": 0, "price": 250, "area": "Eryth Sea", "desc": "Flying fish of the sea"},
    {"id": "COL_INSECT_6", "name": "Alcamoth Moth", "type": 9, "value": 0, "price": 350, "area": "Alcamoth", "desc": "Giant luminous moth"},
    {"id": "COL_INSECT_7", "name": "Mechonis Drone Bee", "type": 9, "value": 0, "price": 450, "area": "Mechonis Field", "desc": "Mechanical pollinator"},
    {"id": "COL_INSECT_8", "name": "Memory Butterfly", "type": 9, "value": 0, "price": 800, "area": "Memory Space", "desc": "Exists across time"},

    {"id": "COL_MINERAL_1", "name": "Colony Iron", "type": 9, "value": 0, "price": 40, "area": "Colony 9", "desc": "Basic iron ore"},
    {"id": "COL_MINERAL_2", "name": "Tephra Crystal", "type": 9, "value": 0, "price": 90, "area": "Tephra Cave", "desc": "Volcanic crystal"},
    {"id": "COL_MINERAL_3", "name": "Bionis Leg Quartz", "type": 9, "value": 0, "price": 140, "area": "Bionis Leg", "desc": "Clear quartz from the leg"},
    {"id": "COL_MINERAL_4", "name": "Gaur Gold", "type": 9, "value": 0, "price": 200, "area": "Gaur Plain", "desc": "Gold dust from the river"},
    {"id": "COL_MINERAL_5", "name": "Makna Emerald", "type": 9, "value": 0, "price": 300, "area": "Makna Forest", "desc": "Green gem of the forest"},
    {"id": "COL_MINERAL_6", "name": "Satorl Moonstone", "type": 9, "value": 0, "price": 400, "area": "Satorl Marsh", "desc": "Glows at night"},
    {"id": "COL_MINERAL_7", "name": "Eryth Coral", "type": 9, "value": 0, "price": 500, "area": "Eryth Sea", "desc": "Living coral gem"},
    {"id": "COL_MINERAL_8", "name": "Mechonis Alloy", "type": 9, "value": 0, "price": 800, "area": "Mechonis Field", "desc": "Advanced mechon metal"},
    {"id": "COL_MINERAL_9", "name": "Prison Island Steel", "type": 9, "value": 0, "price": 1000, "area": "Prison Island", "desc": "High Entia forged steel"},
    {"id": "COL_MINERAL_10", "name": "Monado Crystal", "type": 9, "value": 0, "price": 2000, "area": "Memory Space", "desc": "Crystallized Monado energy"},

    # Gift items (new category: IT_GIFT = 10)
    {"id": "GIFT_MECHANICAL_TOY", "name": "Mechanical Toy", "type": 10, "value": 0, "price": 200, "desc": "A wind-up toy. Pip loves this.", "pref": [6]},
    {"id": "GIFT_SHINY_GEAR", "name": "Shiny Gear", "type": 10, "value": 0, "price": 300, "desc": "Polished to a mirror sheen. Pip loves this.", "pref": [6]},
    {"id": "GIFT_OLD_BLUEPRINT", "name": "Old Blueprint", "type": 10, "value": 0, "price": 500, "desc": "Faded schematics. Pip likes this.", "pref": [6]},
    {"id": "GIFT_ENERGY_DRINK", "name": "Energy Drink", "type": 10, "value": 0, "price": 150, "desc": "Keeps you alert on long watches. Tess likes this.", "pref": [5]},
    {"id": "GIFT_TARGET_DUMMY", "name": "Target Dummy", "type": 10, "value": 0, "price": 400, "desc": "For marksmanship practice. Tess loves this.", "pref": [5]},
    {"id": "GIFT_MEDICAL_JOURNAL", "name": "Medical Journal", "type": 10, "value": 0, "price": 350, "desc": "Field medicine research. Tess likes this.", "pref": [5]},
    {"id": "GIFT_MONADO_REPLICA", "name": "Monado Replica", "type": 10, "value": 0, "price": 1000, "desc": "A decorative replica. Shulk loves this.", "pref": [0]},
    {"id": "GIFT_ANCIENT_TEXT", "name": "Ancient Text", "type": 10, "value": 0, "price": 800, "desc": "Cryptic research notes. Shulk likes this.", "pref": [0]},
    {"id": "GIFT_ETHER_CRYSTAL", "name": "Ether Crystal", "type": 10, "value": 0, "price": 600, "desc": "Pure ether residue. Shulk likes this.", "pref": [0]},
    {"id": "GIFT_MEAT_BUN", "name": "Meat Bun", "type": 10, "value": 0, "price": 80, "desc": "Steaming hot. Reyn loves this.", "pref": [1]},
    {"id": "GIFT_SPICY_SAUCE", "name": "Spicy Sauce", "type": 10, "value": 0, "price": 120, "desc": "Burns twice. Reyn likes this.", "pref": [1]},
    {"id": "GIFT_WEIGHTS", "name": "Training Weights", "type": 10, "value": 0, "price": 300, "desc": "Heavy iron. Reyn likes this.", "pref": [1]},
    {"id": "GIFT_FLOWER_CROWN", "name": "Flower Crown", "type": 10, "value": 0, "price": 100, "desc": "Hand-woven blossoms. Fiora loves this.", "pref": [2]},
    {"id": "GIFT_WIND_CHIME", "name": "Wind Chime", "type": 10, "value": 0, "price": 150, "desc": "Sings in the breeze. Fiora likes this.", "pref": [2]},
    {"id": "GIFT_HERBAL_TEA", "name": "Herbal Tea", "type": 10, "value": 0, "price": 90, "desc": "Calming blend. Fiora likes this.", "pref": [2]},
    {"id": "GIFT_KATANA_POLISH", "name": "Katana Polish", "type": 10, "value": 0, "price": 250, "desc": "For blade maintenance. Dunban loves this.", "pref": [3]},
    {"id": "GIFT_TRAVEL_LOG", "name": "Travel Log", "type": 10, "value": 0, "price": 200, "desc": "Journey records. Dunban likes this.", "pref": [3]},
    {"id": "GIFT_MEDITATION_BEADS", "name": "Meditation Beads", "type": 10, "value": 0, "price": 300, "desc": "Aids focus. Dunban likes this.", "pref": [3]},
    {"id": "GIFT_STAR_MAP", "name": "Star Map", "type": 10, "value": 0, "price": 400, "desc": "Celestial chart. Melia loves this.", "pref": [4]},
    {"id": "GIFT_ENTIA_TEA", "name": "Entia Tea", "type": 10, "value": 0, "price": 250, "desc": "High Entia blend. Melia likes this.", "pref": [4]},
    {"id": "GIFT_ETHER_CONDUCTOR", "name": "Ether Conductor", "type": 10, "value": 0, "price": 600, "desc": "Amplifies ether. Melia likes this.", "pref": [4]},

    # Art Books (new category: IT_ARTBOOK = 11)
    {"id": "ARTBOOK_BACK_SLASH", "name": "Art Book: Back Slash", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Back Slash or raises its cap to Lv5", "art": 0, "char": 0},
    {"id": "ARTBOOK_SLIT_EDGE", "name": "Art Book: Slit Edge", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Slit Edge or raises its cap to Lv5", "art": 1, "char": 0},
    {"id": "ARTBOOK_STREAM_EDGE", "name": "Art Book: Stream Edge", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Stream Edge or raises its cap to Lv5", "art": 2, "char": 0},
    {"id": "ARTBOOK_WIDE_SWING", "name": "Art Book: Wide Swing", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Wide Swing or raises its cap to Lv5", "art": 0, "char": 1},
    {"id": "ARTBOOK_ANGER", "name": "Art Book: Anger", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Anger or raises its cap to Lv5", "art": 1, "char": 1},
    {"id": "ARTBOOK_BONE_UPPER", "name": "Art Book: Bone Upper", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Bone Upper or raises its cap to Lv5", "art": 2, "char": 1},
    {"id": "ARTBOOK_DOUBLE_WIND", "name": "Art Book: Double Wind", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Double Wind or raises its cap to Lv5", "art": 0, "char": 2},
    {"id": "ARTBOOK_EDGE_THUNDER", "name": "Art Book: Edge Thunder", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Edge Thunder or raises its cap to Lv5", "art": 1, "char": 2},
    {"id": "ARTBOOK_DANCER", "name": "Art Book: Dancer", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Dancer or raises its cap to Lv5", "art": 2, "char": 2},
    {"id": "ARTBOOK_BLOSSOM", "name": "Art Book: Blossom Dance", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Blossom Dance or raises its cap to Lv5", "art": 0, "char": 3},
    {"id": "ARTBOOK_WORLDLY", "name": "Art Book: Worldly Slash", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Worldly Slash or raises its cap to Lv5", "art": 1, "char": 3},
    {"id": "ARTBOOK_SOARING", "name": "Art Book: Soaring Tempest", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Soaring Tempest or raises its cap to Lv5", "art": 2, "char": 3},
    {"id": "ARTBOOK_SUMMON_FLARE", "name": "Art Book: Summon Flare", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Summon Flare or raises its cap to Lv5", "art": 0, "char": 4},
    {"id": "ARTBOOK_SUMMON_AQUA", "name": "Art Book: Summon Aqua", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Summon Aqua or raises its cap to Lv5", "art": 1, "char": 4},
    {"id": "ARTBOOK_SUMMON_WIND", "name": "Art Book: Summon Wind", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Summon Wind or raises its cap to Lv5", "art": 2, "char": 4},
    {"id": "ARTBOOK_MARKSMAN", "name": "Art Book: Marksman", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Marksman or raises its cap to Lv5", "art": 0, "char": 5},
    {"id": "ARTBOOK_HEAL_BOLT", "name": "Art Book: Heal Bolt", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Heal Bolt or raises its cap to Lv5", "art": 1, "char": 5},
    {"id": "ARTBOOK_TRICK_SHOT", "name": "Art Book: Trick Shot", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Trick Shot or raises its cap to Lv5", "art": 2, "char": 5},
    {"id": "ARTBOOK_WRENCH_SWING", "name": "Art Book: Wrench Swing", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Wrench Swing or raises its cap to Lv5", "art": 0, "char": 6},
    {"id": "ARTBOOK_GEAR_TOSS", "name": "Art Book: Gear Toss", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Gear Toss or raises its cap to Lv5", "art": 1, "char": 6},
    {"id": "ARTBOOK_TURBO_CHARGE", "name": "Art Book: Turbo Charge", "type": 11, "value": 0, "price": 5000, "desc": "Teaches Turbo Charge or raises its cap to Lv5", "art": 2, "char": 6},

    # Crafting materials
    {"id": "MAT_ETHER_CRYSTAL_SMALL", "name": "Small Ether Crystal", "type": 8, "value": 0, "price": 50, "desc": "Gem crafting material"},
    {"id": "MAT_ETHER_CRYSTAL_LARGE", "name": "Large Ether Crystal", "type": 8, "value": 0, "price": 500, "desc": "Gem crafting material"},
    {"id": "MAT_REFINED_METAL", "name": "Refined Metal", "type": 8, "value": 0, "price": 200, "desc": "Gem crafting material"},
    {"id": "MAT_PURE_ESSENCE", "name": "Pure Essence", "type": 8, "value": 0, "price": 1000, "desc": "Gem crafting material"},
    {"id": "MAT_FURNACE_CORE", "name": "Furnace Core", "type": 8, "value": 0, "price": 2000, "desc": "Ether furnace fuel"},

    # New enemy drops (for Glassvein, Halcyon, Mirror Lake, Windgate, Skyreach areas)
    {"id": "ITEM_CRYSTAL_SHARD", "name": "Crystal Shard", "type": 8, "value": 0, "price": 300, "desc": "Shard from a Crystal Golem"},
    {"id": "ITEM_LUMINOUS_ANTLER", "name": "Luminous Antler", "type": 8, "value": 0, "price": 200, "desc": "Antler from a Luminous Deer"},
    {"id": "ITEM_WYRM_SCALE", "name": "Wyrm Scale", "type": 8, "value": 0, "price": 400, "desc": "Scale from a Valley Wyrm"},
    {"id": "ITEM_HERMIT_SHELL", "name": "Hermit Shell", "type": 8, "value": 0, "price": 150, "desc": "Shell from a Hermit Crab"},
    {"id": "ITEM_MIRROR_ESSENCE", "name": "Mirror Essence", "type": 8, "value": 0, "price": 250, "desc": "Essence from a Mirror Spirit"},
    {"id": "ITEM_SERPENT_FANG", "name": "Serpent Fang", "type": 8, "value": 0, "price": 350, "desc": "Fang from a Lake Serpent"},
    {"id": "ITEM_MIRROR_SHARD", "name": "Mirror Shard", "type": 8, "value": 0, "price": 300, "desc": "Shard from a Reflection"},
    {"id": "ITEM_HAWK_FEATHER", "name": "Hawk Feather", "type": 8, "value": 0, "price": 100, "desc": "Feather from a Wind Hawk"},
    {"id": "ITEM_STORM_CORE", "name": "Storm Core", "type": 8, "value": 0, "price": 500, "desc": "Core from a Storm Elemental"},
    {"id": "ITEM_ANCIENT_CORE", "name": "Ancient Core", "type": 8, "value": 0, "price": 800, "desc": "Core from an Ancient Automaton"},
    {"id": "ITEM_VOID_ESSENCE", "name": "Void Essence", "type": 8, "value": 0, "price": 1000, "desc": "Essence from a Void Sentinel"},
    {"id": "ITEM_GUARDIAN_CORE", "name": "Guardian Core", "type": 8, "value": 0, "price": 2000, "desc": "Core from the Skyreach Guardian"},

    # Abyssal Colossus drops
    {"id": "ITEM_ABYSSAL_CORE", "name": "Abyssal Core", "type": 8, "value": 0, "price": 5000, "desc": "Core from the Abyssal Colossus"},
    {"id": "ITEM_ABYSSAL_HEART", "name": "Abyssal Heart", "type": 8, "value": 0, "price": 10000, "desc": "Pulsing heart of the Abyssal Colossus"},

    # Void Architect drops
    {"id": "ITEM_VOID_KEY", "name": "Void Key", "type": 8, "value": 0, "price": 8000, "desc": "Key from the Void Architect"},
    {"id": "ITEM_VOID_CROWN", "name": "Void Crown", "type": 8, "value": 0, "price": 15000, "desc": "Crown of the Void Architect"},
    {"id": "ITEM_VOID_HEART", "name": "Void Heart", "type": 8, "value": 0, "price": 12000, "desc": "Heart of the Void Architect"},

    # Rare drops from unique enemies
    {"id": "ITEM_BLESSED_ANTLER", "name": "Blessed Antler", "type": 8, "value": 0, "price": 3000, "desc": "Antler blessed by the valley spirits"},
    {"id": "ITEM_GOLDEN_SHELL", "name": "Golden Shell", "type": 8, "value": 0, "price": 2500, "desc": "Shell of a Hermit Crab touched by gold"},
    {"id": "ITEM_PRISTINE_MIRROR", "name": "Pristine Mirror", "type": 8, "value": 0, "price": 3000, "desc": "Flawless mirror from a Mirror Spirit"},
    {"id": "ITEM_PURE_CRYSTAL", "name": "Pure Crystal", "type": 8, "value": 0, "price": 4000, "desc": "Perfect crystal from a Crystal Golem"},
    {"id": "ITEM_SERPENT_PEARL", "name": "Serpent Pearl", "type": 8, "value": 0, "price": 3500, "desc": "Pearl from a Lake Serpent's heart"},
    {"id": "ITEM_WIND_FEATHER", "name": "Wind Feather", "type": 8, "value": 0, "price": 1500, "desc": "Feather carrying the wind's spirit"},
    {"id": "ITEM_WYRM_HEART", "name": "Wyrm Heart", "type": 8, "value": 0, "price": 5000, "desc": "Heart of a Valley Wyrm"},
]

# ================================================================ SKILL PASSIVES
SKILLS = [
    {"id": "SK_FIRST_STRIKE", "name": "First Strike", "desc": "Chance to act first in battle", "cost": 100, "unique": False},
    {"id": "SK_EARLY_BIRD", "name": "Early Bird", "desc": "AGI +10% at battle start", "cost": 150, "unique": False},
    {"id": "SK_COUNTER", "name": "Counter", "desc": "10% chance to counter physical attacks", "cost": 200, "unique": False},
    {"id": "SK_CRITICAL_EYE", "name": "Critical Eye", "desc": "Critical rate +15%", "cost": 250, "unique": False},
    {"id": "SK_EVASION", "name": "Evasion", "desc": "Physical evasion +10%", "cost": 200, "unique": False},
    {"id": "SK_ETHER_UP", "name": "Ether Up", "desc": "Ether stat +15%", "cost": 200, "unique": False},
    {"id": "SK_STRENGTH_UP", "name": "Strength Up", "desc": "Physical attack +15%", "cost": 200, "unique": False},
    {"id": "SK_HP_UP", "name": "HP Up", "desc": "Max HP +20%", "cost": 250, "unique": False},
    {"id": "SK_AGILITY_UP", "name": "Agility Up", "desc": "Agility +20%", "cost": 200, "unique": False},
    {"id": "SK_TALENT_BOOST", "name": "Talent Boost", "desc": "Talent gauge fill rate +25%", "cost": 300, "unique": False},
    {"id": "SK_DAZE_RESIST", "name": "Daze Resist", "desc": "Daze duration -50%", "cost": 200, "unique": False},
    {"id": "SK_TOPPLE_RESIST", "name": "Topple Resist", "desc": "Topple duration -50%", "cost": 200, "unique": False},
    {"id": "SK_BREAK_RESIST", "name": "Break Resist", "desc": "Break duration -50%", "cost": 200, "unique": False},
    {"id": "SK_POISON_RESIST", "name": "Poison Resist", "desc": "Poison damage -75%", "cost": 150, "unique": False},
    {"id": "SK_BURN_RESIST", "name": "Burn Resist", "desc": "Burn damage -75%", "cost": 150, "unique": False},
    {"id": "SK_SLOW_RESIST", "name": "Slow Resist", "desc": "Slow duration -50%", "cost": 150, "unique": False},
    {"id": "SK_ARTS_SEAL_RESIST", "name": "Arts Seal Resist", "desc": "Arts Seal duration -50%", "cost": 200, "unique": False},
    {"id": "SK_AUTO_HEAL", "name": "Auto Heal", "desc": "Recover 5% HP each turn", "cost": 400, "unique": False},
    {"id": "SK_MP_SAVER", "name": "MP Saver", "desc": "Art cooldown -10%", "cost": 300, "unique": False},
    {"id": "SK_CHAIN_BOOST", "name": "Chain Boost", "desc": "Chain attack multiplier +25%", "cost": 400, "unique": False},
    {"id": "SK_VISION_EXTEND", "name": "Vision Extend", "desc": "Vision duration +50%", "cost": 300, "unique": False},
    {"id": "SK_SHIELD_MASTER", "name": "Shield Master", "desc": "Monado Shield duration +50%", "cost": 300, "unique": False},
    {"id": "SK_SPEED_MASTER", "name": "Speed Master", "desc": "Monado Speed duration +50%", "cost": 300, "unique": False},
    {"id": "SK_BUSTER_MASTER", "name": "Buster Master", "desc": "Monado Buster damage +50%", "cost": 350, "unique": False},
    {"id": "SK_PURGE_MASTER", "name": "Purge Master", "desc": "Monado Purge cleanses all debuffs", "cost": 350, "unique": False},
    {"id": "SK_HEALER_GIFT", "name": "Healer's Gift", "desc": "Healing arts +30% potency", "cost": 300, "unique": False},
    {"id": "SK_TANK_STANCE", "name": "Tank Stance", "desc": "Threat generation +50%", "cost": 250, "unique": False},
    {"id": "SK_DPS_FOCUS", "name": "DPS Focus", "desc": "Damage +20% when above 50% HP", "cost": 300, "unique": False},
    {"id": "SK_SUPPORT_AURA", "name": "Support Aura", "desc": "Party ether defense +15%", "cost": 300, "unique": False},
    {"id": "SK_GEM_SLOTS", "name": "Gem Slots", "desc": "Equipment gem slots +1", "cost": 400, "unique": False},
    {"id": "SK_EXP_BOOST", "name": "EXP Boost", "desc": "EXP gained +15%", "cost": 350, "unique": False},
    {"id": "SK_GOLD_BOOST", "name": "Gold Boost", "desc": "Gold gained +20%", "cost": 350, "unique": False},
    {"id": "SK_DROP_BOOST", "name": "Drop Boost", "desc": "Item drop rate +25%", "cost": 350, "unique": False},
    {"id": "SK_CRIT_BOOST", "name": "Crit Boost", "desc": "Critical damage +25%", "cost": 400, "unique": False},
    {"id": "SK_TENSION_GAIN", "name": "Tension Gain", "desc": "Tension builds 20% faster", "cost": 300, "unique": False},
    {"id": "SK_CHAIN_GAUGE", "name": "Chain Gauge", "desc": "Chain attack gauge +15%", "cost": 350, "unique": False},

    # Character-unique skills
    {"id": "SK_MONADO_MASTERY", "name": "Monado Mastery", "desc": "All Monado arts cooldown -20%", "cost": 500, "unique": True, "char": 0},
    {"id": "SK_HEAVY_HITTER", "name": "Heavy Hitter", "desc": "Physical arts ignore 25% defense", "cost": 400, "unique": True, "char": 1},
    {"id": "SK_SWIFT_WINGS", "name": "Swift Wings", "desc": "Evasion +25%, counter rate +15%", "cost": 450, "unique": True, "char": 2},
    {"id": "SK_PEERLESS", "name": "Peerless", "desc": "Evade all attacks when below 25% HP (once per battle)", "cost": 500, "unique": True, "char": 3},
    {"id": "SK_STARLIGHT_BLESSING", "name": "Starlight Blessing", "desc": "Ether arts heal party for 10% of damage", "cost": 450, "unique": True, "char": 4},
    {"id": "SK_DEADEYE", "name": "Deadeye", "desc": "Ranged arts never miss, crit +20%", "cost": 500, "unique": True, "char": 5},
    {"id": "SK_TINKER", "name": "Tinker", "desc": "Gem crafting success +20%, repair items", "cost": 450, "unique": True, "char": 6},
]

def main():
    e = Emitter("item_data", includes=("gba.h", "assets.h"))

    # ===== ITEM ID ENUM =====
    e.raw_h("enum {")
    item_ids = ["ITEM_NONE"]
    for it in ITEMS:
        item_ids.append(it["id"])
    e.raw_h("    " + ",\n    ".join(item_ids) + ",\n    ITEM_COUNT\n};")

    # ===== GEM DATA =====
    e.raw_h("""
typedef struct {
    const char *name;
    u8 type;        // 0=atk, 1=ether, 2=agi, 3=hp, 4=talent, 5=def, 6=crit, 7=block, 8=heal
    u8 tier;        // 0-5 (I-VI)
    u16 value;      // stat bonus
    u16 price;
} GemDef;
""")

    e.raw_c("const GemDef g_gem_defs[] = {")
    type_map = {"GEM_ATTACK": 0, "GEM_ETHER": 1, "GEM_AGILITY": 2, "GEM_HP": 3, "GEM_TALENT": 4,
                "GEM_DEFENSE": 5, "GEM_CRITICAL": 6, "GEM_BLOCK": 7, "GEM_HEALING": 8}
    for gt in GEM_TYPES:
        for tier in range(6):
            val = GEM_TIER_VALUES[gt["id"]][tier]
            price = (tier + 1) * (tier + 1) * 500
            e.raw_c("    { \"%s %s\", %d, %d, %d, %d }," % (gt["name"], ["I", "II", "III", "IV", "V", "VI"][tier], type_map[gt["id"]], tier, val, price))
    e.raw_c("    { 0 }")
    e.raw_c("};")
    e.raw_c("#define GEM_COUNT %d" % (len(GEM_TYPES) * 6))

    # ===== EQUIPMENT DATA =====
    e.raw_h("""
typedef struct {
    const char *name;
    u8 char_id;     // 0-4 for specific, 255 for universal
    u8 slot;        // 0=weapon, 1=armor, 2=accessory
    u8 tier;        // 0-7
    s16 atk, def, ether, agi;
    u8 gem_slots;
    u16 buy_price, sell_price;
    s16 hp_bonus;
    s16 talent_bonus;
} EquipDef;
""")

    e.raw_c("const EquipDef g_equip_defs[] = {")
    for eq in EQUIPMENT:
        char_id = eq["char"] if eq["char"] >= 0 else 255
        hp_bonus = eq.get("hp_bonus", 0)
        talent_bonus = eq.get("talent_bonus", 0)
        e.raw_c("    { \"%s\", %d, %d, %d, %d, %d, %d, %d, %d, %d, %d, %d, %d }," % (
            eq["name"], char_id, eq["slot"], eq["tier"],
            eq["atk"], eq["def"], eq["ether"], eq["agi"],
            eq["gem_slots"], eq["buy"], eq["sell"], hp_bonus, talent_bonus))
    e.raw_c("    { 0 }")
    e.raw_c("};")
    e.raw_c("#define EQUIP_COUNT %d" % len(EQUIPMENT))

    # ===== ITEM DATA =====
    e.raw_h("""
typedef struct {
    const char *name;
    u8 type;        // 0=heal HP, 1=heal talent, 2=revive, 3=cure, 4=atk buff, 5=ether buff, 6=def buff, 7=spd buff, 8=material, 9=collectible, 10=gift, 11=artbook
    u16 value;
    u16 price;
    const char *desc;
    u8 area;        // for collectibles: area index
} ItemDef;
""")

    e.raw_c("const ItemDef g_item_defs[] = {")
    for it in ITEMS:
        area = it.get("area", 0)
        # Map area string to index
        area_map = {
            "Colony 9": 0, "Tephra Cave": 1, "Bionis Leg": 2, "Gaur Plain": 3,
            "Makna Forest": 4, "Satorl Marsh": 5, "Eryth Sea": 6, "Alcamoth": 7,
            "Mechonis Field": 8, "Prison Island": 9, "Memory Space": 10,
            "Frontier Village": 11, "Fallen Arm": 12, "Mechonis Core": 13, "Galahad Fortress": 14
        }
        area_idx = area_map.get(area, 0) if isinstance(area, str) else area
        e.raw_c("    { \"%s\", %d, %d, %d, \"%s\", %d }," % (
            it["name"], it["type"], it["value"], it["price"], it["desc"], area_idx))
    e.raw_c("    { 0 }")
    e.raw_c("};")
    e.raw_c("#define ITEM_COUNT %d" % len(ITEMS))

    # ===== SKILL DATA =====
    e.raw_h("""
typedef struct {
    const char *name;
    const char *desc;
    u16 sp_cost;
    u8 unique;      // 0=shared, 1=character-specific
    u8 char_id;     // if unique: 0=Shulk, 1=Reyn, 2=Fiora, 3=Dunban, 4=Melia
} SkillDef;
""")

    e.raw_c("const SkillDef g_skill_defs[] = {")
    for sk in SKILLS:
        char_id = sk.get("char", 0)
        e.raw_c("    { \"%s\", \"%s\", %d, %d, %d }," % (
            sk["name"], sk["desc"], sk["cost"], 1 if sk["unique"] else 0, char_id))
    e.raw_c("    { 0 }")
    e.raw_c("};")
    e.raw_c("#define SKILL_COUNT %d" % len(SKILLS))

    # Extern declarations for C files
    e.raw_h("extern const GemDef g_gem_defs[];")
    e.raw_h("extern const EquipDef g_equip_defs[];")
    e.raw_h("extern const ItemDef g_item_defs[];")
    e.raw_h("extern const SkillDef g_skill_defs[];")
    e.raw_h("#define GEM_COUNT %d" % (len(GEM_TYPES) * 6))
    e.raw_h("#define EQUIP_COUNT %d" % len(EQUIPMENT))
    e.raw_h("#define ITEM_COUNT %d" % len(ITEMS))
    e.raw_h("#define SKILL_COUNT %d" % len(SKILLS))

    e.write()
    print("item_data: %d gems, %d equipment, %d items, %d skills" % (
        len(GEM_TYPES)*4, len(EQUIPMENT), len(ITEMS), len(SKILLS)))

if __name__ == "__main__":
    main()