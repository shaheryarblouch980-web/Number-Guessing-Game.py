import random

from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
game = {"secret": random.randint(1, 10), "tries": 0}

PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Number Guessing Game</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; display: grid; place-items: center;
         background: #14532d; font-family: "Trebuchet MS", sans-serif; color: #fff; }
  main { width: min(94vw, 460px); text-align: center; }
  h1 { font-size: 2.2rem; margin: 0 0 8px; }
  #message { font-size: 1.3rem; min-height: 2em; color: #fde047; }
  .board { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }
  .board button { aspect-ratio: 1; font-size: 1.8rem; font-weight: bold; border: 0;
         border-radius: 50%; background: #fff; color: #14532d; cursor: pointer; }
  .board button:disabled { opacity: .25; cursor: default; }
  .board button.win { opacity: 1; background: #fde047; }
  #again { margin-top: 24px; padding: 12px 28px; font-size: 1rem; border: 2px solid #fff;
         border-radius: 8px; background: transparent; color: #fff; cursor: pointer; }
</style>
</head>
<body>
<main>
  <h1>Guess my number</h1>
  <p id="message" aria-live="polite">Pick a number from 1 to 10</p>
  <div class="board" id="board"></div>
  <p>Tries: <span id="tries">0</span></p>
  <button id="again">New game</button>
</main>
<script>
const board = document.getElementById("board");
const message = document.getElementById("message");
const tries = document.getElementById("tries");

function drawBoard() {
  board.innerHTML = "";
  for (let n = 1; n <= 10; n++) {
    const b = document.createElement("button");
    b.textContent = n;
    b.onclick = () => guess(n);
    board.appendChild(b);
  }
}

async function guess(n) {
  const res = await fetch("/guess", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({number: n})
  });
  const data = await res.json();
  tries.textContent = data.tries;
  [...board.children].forEach((b, i) => {
    const value = i + 1;
    if (data.result === "low" && value <= n) b.disabled = true;
    if (data.result === "high" && value >= n) b.disabled = true;
    if (data.result === "win") {
      b.disabled = true;
      if (value === n) b.classList.add("win");
    }
  });
  message.textContent = {
    low: n + " is too small. Go higher.",
    high: n + " is too big. Go lower.",
    win: "You got it! The number was " + n + "."
  }[data.result];
}

document.getElementById("again").onclick = async () => {
  await fetch("/new", {method: "POST"});
  tries.textContent = 0;
  message.textContent = "Pick a number from 1 to 10";
  drawBoard();
};

document.getElementById("again").click();
</script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(PAGE)


@app.route("/guess", methods=["POST"])
def guess():
    number = request.get_json()["number"]
    game["tries"] += 1
    if number < game["secret"]:
        result = "low"
    elif number > game["secret"]:
        result = "high"
    else:
        result = "win"
    return jsonify(result=result, tries=game["tries"])


@app.route("/new", methods=["POST"])
def new_game():
    game["secret"] = random.randint(1, 10)
    game["tries"] = 0
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(debug=True)