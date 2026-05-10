from datetime import datetime, timezone
from backend.models.pet import Pet


class Player:
    def __init__(self, name: str):
        self.name = name
        self.level = 1
        self.experience = 0
        self.coins = 100
        self.gems = 5
        self.pets: list = []
        self.inventory = {"food": 10, "toys": 3, "potions": 1}
        self.achievements: list = []
        self.statistics = {
            "petsCollected": 0,
            "totalPlayTime": 0,
            "foodUsed":      0,
            "gamesPlayed":   0,
        }
        self.created_at = datetime.now(timezone.utc)
        self.last_login = datetime.now(timezone.utc)

    def add_pet(self, pet: Pet) -> str:
        self.pets.append(pet)
        self.statistics["petsCollected"] += 1
        self.gain_experience(20)
        self.check_achievements()
        return f"恭喜！您獲得了新寵物：{pet.name} ({pet.type})！"

    def remove_pet(self, pet_id: str):
        for i, pet in enumerate(self.pets):
            if pet.id == pet_id:
                removed = self.pets.pop(i)
                return f"{removed.name} 已被釋放到野外！"
        return False

    def get_pet(self, pet_id: str):
        return next((p for p in self.pets if p.id == pet_id), None)

    def get_all_pets(self) -> list:
        return [p.get_info() for p in self.pets]

    def gain_experience(self, amount: int):
        self.experience += amount
        self.check_level_up()

    def check_level_up(self) -> dict:
        exp_needed = self.level * 100
        if self.experience >= exp_needed:
            self.level += 1
            self.experience -= exp_needed
            self.coins += 50
            self.gems += 2
            return {"levelUp": True, "newLevel": self.level, "reward": {"coins": 50, "gems": 2}}
        return {"levelUp": False}

    def spend_coins(self, amount: int) -> bool:
        if self.coins >= amount:
            self.coins -= amount
            return True
        return False

    def spend_gems(self, amount: int) -> bool:
        if self.gems >= amount:
            self.gems -= amount
            return True
        return False

    def add_coins(self, amount: int):
        self.coins += amount

    def add_gems(self, amount: int):
        self.gems += amount

    def use_item(self, item_type: str) -> bool:
        if self.inventory.get(item_type, 0) > 0:
            self.inventory[item_type] -= 1
            stat_key = item_type + "Used"
            if stat_key in self.statistics:
                self.statistics[stat_key] += 1
            return True
        return False

    def add_item(self, item_type: str, amount: int = 1):
        self.inventory[item_type] = self.inventory.get(item_type, 0) + amount

    def check_achievements(self) -> list:
        new_achievements = []
        count = self.statistics["petsCollected"]
        if count >= 1  and "first_pet"       not in self.achievements:
            new_achievements.append("first_pet")
        if count >= 5  and "pet_collector"   not in self.achievements:
            new_achievements.append("pet_collector")
        if count >= 20 and "pet_master"      not in self.achievements:
            new_achievements.append("pet_master")
        if self.level >= 10 and "level_10"   not in self.achievements:
            new_achievements.append("level_10")
        if any(p.rarity == "legendary" for p in self.pets) and "legendary_owner" not in self.achievements:
            new_achievements.append("legendary_owner")
        self.achievements.extend(new_achievements)
        return new_achievements

    def get_player_info(self) -> dict:
        return {
            "name":            self.name,
            "level":           self.level,
            "experience":      self.experience,
            "coins":           self.coins,
            "gems":            self.gems,
            "petsCount":       len(self.pets),
            "inventory":       self.inventory,
            "achievements":    self.achievements,
            "statistics":      self.statistics,
            "daysSinceJoined": (datetime.now(timezone.utc) - self.created_at).days + 1,
        }
