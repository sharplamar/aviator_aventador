from flask import Flask, render_template, request, Response, jsonify
from hashlib import sha256
import hmac, secrets, time, json

app = Flask(__name__)

# ---------------- In-memory store (demo only) ----------------
balances = {"player": 1000.0}
rounds = {}  # round_id -> state

# ---------------- Provably-fair helpers ----------------
def hmac_sha256(key: str, message: str) -> str:
    return hmac.new(key.encode(), message.encode(), "sha256").hexdigest()

def hash_sha256(value: str) -> str:
    return sha256(value.encode()).hexdigest()

def hex_to_fraction(hexstr: str) -> float:
    # first 13 hex chars ~ 52 bits
    n = int(hexstr[:13], 16)
    return n / float(1 << 52)

def compute_bust_multiplier(server_seed: str, client_seed: str, nonce: int) -> float:
    # HMAC(server_seed, client_seed:nonce) -> heavy-tailed crash point
    msg = f"{client_seed}:{nonce}"
    digest = hmac_sha256(server_seed, msg)
    x = hex_to_fraction(digest)  # 0..1
    # 1% "instant 1.00x" edge case
    if int(digest[-2:], 16) % 100 == 0:
        return 1.00
    # heavy-tail: 1 / (1 - x), capped at 100x, rounded 2dp
    m = 1.0 / max(1e-12, (1.0 - x))
    m = min(m, 100.0)
    return round(m, 2)

def make_commitment(server_seed: str, client_seed: str, nonce: int) -> str:
    clear = f"{server_seed}:{client_seed}:{nonce}"
    return hash_sha256(clear)

# ---------------- SSE headers ----------------
def sse_headers():
    return {
        "Content-Type": "text/event-stream",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "X-Accel-Buffering": "no",
    }

# ---------------- Routes ----------------
@app.route("/")
def index():
    return render_template("index.html", balance=round(balances["player"], 2))

@app.post("/api/start_round")
def start_round():
    data = request.get_json(force=True)
    bet = float(data.get("bet", 0))
    client_seed = (data.get("client_seed") or "demo-seed").strip()

    if bet <= 0:
        return jsonify({"error": "Bet must be > 0"}), 400
    if bet > balances["player"]:
        return jsonify({"error": "Insufficient balance"}), 400

    balances["player"] -= bet
    round_id = secrets.token_hex(8)
    server_seed = secrets.token_hex(16)
    nonce = 1
    bust = compute_bust_multiplier(server_seed, client_seed, nonce)
    commit = make_commitment(server_seed, client_seed, nonce)

    rounds[round_id] = {
        "bet": bet,
        "client_seed": client_seed,
        "server_seed": server_seed,
        "nonce": nonce,
        "commit": commit,
        "bust": bust,
        "state": "running",
        "cashout_mult": None,
        "last_mult": 1.0,
        "created": time.time(),
    }

    return jsonify({
        "round_id": round_id,
        "commitment": commit,
        "balance": round(balances["player"], 2),
    })

@app.get("/api/stream/<round_id>")
def stream(round_id: str):
    if round_id not in rounds:
        return "Not found", 404

    def event_stream():
        mult = 1.00
        while True:
            r = rounds.get(round_id)
            if not r:
                yield "event: end\ndata: {}\n\n"
                break

            if r["state"] != "running":
                payload = {
                    "type": "end",
                    "state": r["state"],
                    "bust": r["bust"],
                    "cashout_mult": r["cashout_mult"],
                }
                yield f"event: end\ndata: {json.dumps(payload)}\n\n"
                break

            # growth step (exponential-ish)
            growth = 0.01 + (mult ** 1.02) * 0.002
            mult = round(mult + growth, 2)
            r["last_mult"] = mult

            # send tick
            payload = {"type": "tick", "mult": mult}
            yield f"data: {json.dumps(payload)}\n\n"

            # check crash
            if mult >= r["bust"]:
                r["state"] = "crashed"
                payload = {
                    "type": "end",
                    "state": r["state"],
                    "bust": r["bust"],
                    "cashout_mult": r["cashout_mult"],
                }
                yield f"event: end\ndata: {json.dumps(payload)}\n\n"
                break

            time.sleep(0.07)  # ~14 FPS
    return Response(event_stream(), headers=sse_headers())

@app.post("/api/cashout")
def cashout():
    data = request.get_json(force=True)
    round_id = data.get("round_id")
    r = rounds.get(round_id)
    if not r:
        return jsonify({"error": "Invalid round_id"}), 400
    if r["state"] != "running":
        return jsonify({"error": f"Round not running (state={r['state']})"}), 400

    current_mult = r["last_mult"]
    r["state"] = "cashed"
    r["cashout_mult"] = current_mult
    win = round(r["bet"] * current_mult, 2)
    balances["player"] += win

    return jsonify({
        "ok": True,
        "cashout_mult": current_mult,
        "win": win,
        "balance": round(balances['player'], 2),
    })

@app.post("/api/reveal")
def reveal():
    data = request.get_json(force=True)
    round_id = data.get("round_id")
    r = rounds.get(round_id)
    if not r:
        return jsonify({"error": "Invalid round_id"}), 400
    if r["state"] not in ("cashed", "crashed"):
        return jsonify({"error": "Round not finished yet"}), 400

    clear = f"{r['server_seed']}:{r['client_seed']}:{r['nonce']}"
    return jsonify({
        "server_seed": r["server_seed"],
        "client_seed": r["client_seed"],
        "nonce": r["nonce"],
        "commitment": r["commit"],
        "recomputed_bust": r["bust"],
        "commitment_check": sha256(clear.encode()).hexdigest(),
    })

if __name__ == "__main__":
    app.run(port=5000, debug=True)
