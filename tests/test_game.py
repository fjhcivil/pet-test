import pytest
from app import app, players
from backend.models.pet import Pet
from backend.models.player import Player


@pytest.fixture(autouse=True)
def clear_players():
    players.clear()
    yield
    players.clear()


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def create_test_player(client, name="測試玩家"):
    client.post("/api/player/create", json={"playerName": name})
    return name


# ── 健康檢查 ──────────────────────────────────────────────────────────────────

def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "OK"
    assert data["service"] == "Pet Collector Game"


# ── 玩家管理 ──────────────────────────────────────────────────────────────────

def test_create_player(client):
    res = client.post("/api/player/create", json={"playerName": "小明"})
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["player"]["name"] == "小明"
    assert data["player"]["level"] == 1
    assert data["player"]["coins"] == 100
    assert data["player"]["gems"] == 5


def test_create_player_missing_name(client):
    res = client.post("/api/player/create", json={})
    assert res.status_code == 400
    assert "error" in res.get_json()


# ── 抽寵物 ────────────────────────────────────────────────────────────────────

def test_gacha_returns_valid_rarity(client):
    create_test_player(client)
    res = client.post("/api/player/測試玩家/gacha")
    assert res.status_code == 200
    data = res.get_json()
    assert data["success"] is True
    assert data["pet"]["rarity"] in {"common", "rare", "epic", "legendary"}


# ── Pet 模型 ──────────────────────────────────────────────────────────────────

def test_pet_feed_increases_happiness_energy():
    pet = Pet("小橘貓", "cat", "common")
    pet.happiness = 50
    pet.energy = 50
    pet.feed()
    assert pet.happiness == 60
    assert pet.energy == 65


def test_pet_play_decreases_energy_increases_exp():
    pet = Pet("柴犬", "dog", "common")
    pet.energy = 100
    before_exp = pet.experience
    result = pet.play()
    assert pet.energy == 80
    assert pet.experience == before_exp + 5
    assert "開心" in result


def test_pet_play_fails_low_energy():
    pet = Pet("倉鼠", "hamster", "common")
    pet.energy = 10
    result = pet.play()
    assert "太累" in result
    assert pet.energy == 10


# ── Player 模型 ───────────────────────────────────────────────────────────────

def test_player_creation_defaults():
    player = Player("玩家A")
    assert player.level == 1
    assert player.coins == 100
    assert player.gems == 5
    assert player.inventory["food"] == 10
    assert player.pets == []


def test_player_add_pet_gains_experience():
    player = Player("玩家B")
    before_exp = player.experience
    pet = Pet("波斯貓", "cat", "rare")
    player.add_pet(pet)
    assert player.experience == before_exp + 20
    assert len(player.pets) == 1


def test_player_spend_coins_success():
    player = Player("玩家C")
    result = player.spend_coins(50)
    assert result is True
    assert player.coins == 50


def test_player_spend_coins_insufficient():
    player = Player("玩家D")
    result = player.spend_coins(200)
    assert result is False
    assert player.coins == 100
