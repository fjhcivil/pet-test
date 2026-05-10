import uuid
import random
from datetime import datetime, timezone

RARITY_MULTIPLIERS = {
    "common": 1.0,
    "rare": 1.2,
    "epic": 1.5,
    "legendary": 2.0,
}

ABILITIES = {
    "common":    ["撒嬌", "翻滾"],
    "rare":      ["撒嬌", "翻滾", "賣萌"],
    "epic":      ["撒嬌", "翻滾", "賣萌", "治癒術"],
    "legendary": ["撒嬌", "翻滾", "賣萌", "治癒術", "超級可愛光波"],
}


class Pet:
    def __init__(self, name: str, type_: str, rarity: str = "common"):
        self.id = str(uuid.uuid4())
        self.name = name
        self.type = type_
        self.rarity = rarity
        self.level = 1
        self.experience = 0
        self.happiness = 100
        self.energy = 100
        self.stats = {
            "attack":   self._base_stat(10, 20),
            "defense":  self._base_stat(10, 20),
            "speed":    self._base_stat(10, 20),
            "cuteness": self._base_stat(50, 50),
        }
        self.abilities = list(ABILITIES.get(rarity, ABILITIES["common"]))
        self.created_at = datetime.now(timezone.utc)
        self.last_fed = datetime.now(timezone.utc)

    def _base_stat(self, base_min: int, base_range: int) -> int:
        raw = random.randint(base_min, base_min + base_range - 1)
        return int(raw * RARITY_MULTIPLIERS.get(self.rarity, 1.0))

    def feed(self) -> str:
        self.happiness = min(100, self.happiness + 10)
        self.energy = min(100, self.energy + 15)
        self.last_fed = datetime.now(timezone.utc)
        return f"{self.name} 很開心地吃了食物！"

    def play(self) -> str:
        if self.energy < 20:
            return f"{self.name} 太累了，需要休息！"
        self.happiness = min(100, self.happiness + 15)
        self.energy -= 20
        self.experience += 5
        self.check_level_up()
        return f"和 {self.name} 一起玩得很開心！"

    def rest(self) -> str:
        self.energy = min(100, self.energy + 30)
        return f"{self.name} 睡得很香甜！"

    def check_level_up(self) -> bool:
        exp_needed = self.level * 50
        if self.experience >= exp_needed:
            self.level += 1
            self.experience -= exp_needed
            self.level_up_stats()
            return True
        return False

    def level_up_stats(self):
        self.stats["attack"]   += random.randint(1, 5)
        self.stats["defense"]  += random.randint(1, 5)
        self.stats["speed"]    += random.randint(1, 5)
        self.stats["cuteness"] += random.randint(5, 14)

    def get_info(self) -> dict:
        return {
            "id":         self.id,
            "name":       self.name,
            "type":       self.type,
            "rarity":     self.rarity,
            "level":      self.level,
            "experience": self.experience,
            "happiness":  self.happiness,
            "energy":     self.energy,
            "stats":      self.stats,
            "abilities":  self.abilities,
            "age":        (datetime.now(timezone.utc) - self.created_at).days + 1,
        }
