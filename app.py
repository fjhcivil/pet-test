import os
import random
from datetime import datetime, timezone

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from backend.models.pet import Pet
from backend.models.player import Player

app = Flask(__name__, static_folder="frontend", static_url_path="")
CORS(app)

PORT = int(os.environ.get("PORT", 3000))

players: dict[str, Player] = {}

PET_TEMPLATES = [
    {"name": "小橘貓",     "type": "cat",        "rarity": "common"},
    {"name": "柴犬",       "type": "dog",        "rarity": "common"},
    {"name": "倉鼠",       "type": "hamster",    "rarity": "common"},
    {"name": "波斯貓",     "type": "cat",        "rarity": "rare"},
    {"name": "哈士奇",     "type": "dog",        "rarity": "rare"},
    {"name": "垂耳兔",     "type": "rabbit",     "rarity": "rare"},
    {"name": "緬因貓",     "type": "cat",        "rarity": "epic"},
    {"name": "邊境牧羊犬", "type": "dog",        "rarity": "epic"},
    {"name": "龍貓",       "type": "chinchilla", "rarity": "epic"},
    {"name": "彩虹獨角獸", "type": "unicorn",    "rarity": "legendary"},
    {"name": "九尾狐",     "type": "fox",        "rarity": "legendary"},
    {"name": "鳳凰",       "type": "phoenix",    "rarity": "legendary"},
]


@app.route("/")
def index():
    return send_from_directory("frontend", "index.html")


@app.route("/api/health")
def health():
    return jsonify({
        "status":        "OK",
        "service":       "Pet Collector Game",
        "players":       len(players),
        "petTemplates":  len(PET_TEMPLATES),
        "timestamp":     datetime.now(timezone.utc).isoformat(),
    })


@app.route("/api/player/create", methods=["POST"])
def create_player():
    data = request.get_json(silent=True) or {}
    player_name = data.get("playerName", "").strip()
    if not player_name:
        return jsonify({"error": "請輸入玩家名稱"}), 400

    player = Player(player_name)
    players[player_name] = player

    return jsonify({
        "success": True,
        "message": f"歡迎加入寵物世界，{player_name}！",
        "player":  player.get_player_info(),
    })


@app.route("/api/player/<name>")
def get_player(name):
    player = players.get(name)
    if not player:
        return jsonify({"error": "找不到玩家"}), 404
    return jsonify(player.get_player_info())


@app.route("/api/player/<name>/pets")
def get_player_pets(name):
    player = players.get(name)
    if not player:
        return jsonify({"error": "找不到玩家"}), 404
    return jsonify(player.get_all_pets())


@app.route("/api/player/<name>/gacha", methods=["POST"])
def gacha(name):
    player = players.get(name)
    if not player:
        return jsonify({"error": "找不到玩家"}), 404

    if not player.spend_gems(1):
        return jsonify({"error": "寶石不足！"}), 400

    rand = random.random()
    if rand < 0.50:
        rarity = "common"
    elif rand < 0.80:
        rarity = "rare"
    elif rand < 0.95:
        rarity = "epic"
    else:
        rarity = "legendary"

    pool = [t for t in PET_TEMPLATES if t["rarity"] == rarity]
    template = random.choice(pool)
    new_pet = Pet(template["name"], template["type"], rarity)
    message = player.add_pet(new_pet)

    return jsonify({
        "success": True,
        "message": message,
        "pet":     new_pet.get_info(),
        "player":  player.get_player_info(),
    })


@app.route("/api/player/<name>/pet/<pet_id>/feed", methods=["POST"])
def feed_pet(name, pet_id):
    player = players.get(name)
    if not player:
        return jsonify({"error": "找不到玩家"}), 404

    pet = player.get_pet(pet_id)
    if not pet:
        return jsonify({"error": "找不到寵物"}), 404

    if not player.use_item("food"):
        return jsonify({"error": "食物不足！"}), 400

    message = pet.feed()
    player.gain_experience(5)

    return jsonify({
        "success": True,
        "message": message,
        "pet":     pet.get_info(),
        "player":  player.get_player_info(),
    })


@app.route("/api/player/<name>/pet/<pet_id>/play", methods=["POST"])
def play_pet(name, pet_id):
    player = players.get(name)
    if not player:
        return jsonify({"error": "找不到玩家"}), 404

    pet = player.get_pet(pet_id)
    if not pet:
        return jsonify({"error": "找不到寵物"}), 404

    message = pet.play()
    player.gain_experience(10)
    player.statistics["gamesPlayed"] += 1

    return jsonify({
        "success": True,
        "message": message,
        "pet":     pet.get_info(),
        "player":  player.get_player_info(),
    })


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "找不到頁面"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "伺服器錯誤"}), 500


if __name__ == "__main__":
    print(f"Pet Collector Game server running at http://localhost:{PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=False)
