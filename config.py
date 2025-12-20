CASINO_START_BANK = 5000
MAX_STEPS = 100
SIMULATION_DELAY = 0.1

ROULETTE = {
    "color": (0.49, 2.5),
    "dozen": (0.33, 4),
    "number": (0.03, 40)
}

PANIC_THRESHOLDS = {
    "medium": 0.6,
    "low": 0.3
}

PANIC_CHANGES = {
    "win": -0.2,
    "loss": 0.02,
    "player_attack": -0.1,
    "goose_attack": 0.15,
    "honk": 0.03,
    "mega_honk_factor": 0.1
}

PLAYER = {
    "rage_threshold": 0.3,
    "rage_chance": 0.8,
    "risk_base": 0.1,
    "risk_factor": 0.9
}

GOOSE = {
    "mega_honk_chance": 0.3,
    "merge_chance": 0.05,
    "steal_factor": 3,
    "mega_steal_factor": 2
}
