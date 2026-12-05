from flask import Flask, request, session, redirect, url_for
import random

app = Flask(__name__)
app.secret_key = "change-me-to-random-string"  # нужен для session

LEVELS = {
    "1": {"name": "Лёгкий",  "min": 1, "max": 50,  "attempts": 15},
    "2": {"name": "Средний", "min": 1, "max": 100, "attempts": 7},
    "3": {"name": "Сложный", "min": 1, "max": 400, "attempts": 5},
    "4": {"name": "Хардкор", "min": 1, "max": 600, "attempts": 3},
}

PAGE = """
<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8">
<title>Угадай число</title>
<style>
 body {{ font-family: Arial; background: #667eea; display:flex;
        justify-content:center; align-items:center; min-height:100vh; margin:0; }}
 .box {{ background:#fff; padding:30px; border-radius:16px; width:360px;
        box-shadow:0 20px 60px rgba(0,0,0,.3); text-align:center; }}
 h1 {{ margin:0 0 15px; }}
 input {{ padding:10px; font-size:16px; width:80%; text-align:center;
         border:2px solid #ddd; border-radius:8px; }}
 button {{ padding:10px 20px; font-size:16px; background:#667eea; color:#fff;
          border:none; border-radius:8px; cursor:pointer; margin-top:8px; }}
 .msg {{ margin:12px 0; padding:10px; border-radius:8px; font-weight:bold; }}
 .info {{ color:#555; font-size:14px; margin:6px 0; }}
 a {{ color:#667eea; }}
</style></head><body><div class="box">{body}</div></body></html>
"""


def render(body):
    return PAGE.format(body=body)


@app.route("/")
def index():
    # Сброс игры при заходе на главную
    session.clear()
    buttons = "".join(
        f'<p><a href="{url_for("start", level=k)}">'
        f'{v["name"]} — 1–{v["max"]}, попыток: {v["attempts"]}</a></p>'
        for k, v in LEVELS.items()
    )
    return render(f"<h1>🎯 Угадай число</h1><p>Выбери уровень:</p>{buttons}")


@app.route("/start/<level>")
def start(level):
    if level not in LEVELS:
        return redirect(url_for("index"))
    cfg = LEVELS[level]
    session["level"] = level
    session["secret"] = random.randint(cfg["min"], cfg["max"])
    session["attempts_left"] = cfg["attempts"]
    session["low"] = cfg["min"]
    session["high"] = cfg["max"]
    session["msg"] = ""
    return redirect(url_for("game"))


@app.route("/game", methods=["GET", "POST"])
def game():
    if "secret" not in session:
        return redirect(url_for("index"))

    cfg = LEVELS[session["level"]]
    msg = session.get("msg", "")
    finished = session["attempts_left"] <= 0

    if request.method == "POST" and not finished:
        raw = request.form.get("guess", "").strip()
        try:
            guess = int(raw)
            if not (cfg["min"] <= guess <= cfg["max"]):
                raise ValueError
        except ValueError:
            msg = f"Введи число от {cfg['min']} до {cfg['max']}"
        else:
            session["attempts_left"] -= 1
            secret = session["secret"]

            if guess == secret:
                used = cfg["attempts"] - session["attempts_left"]
                msg = f"🎉 Победа! Число {secret}, попыток: {used}"
                session["attempts_left"] = 0
            elif session["attempts_left"] == 0:
                msg = f"😢 Проигрыш. Было загадано {secret}"
            elif guess < secret:
                session["low"] = max(session["low"], guess + 1)
                diff = secret - guess
                temp = "🔥 ГОРЯЧО" if diff <= 2 else "🌡️ Тепло" if diff <= 5 else "❄️ Прохладно" if diff <= 15 else "🧊 Холодно"
                msg = f"⬆️ БОЛЬШЕ! {guess} меньше загаданного. {temp}"
            else:
                session["high"] = min(session["high"], guess - 1)
                diff = guess - secret
                temp = "🔥 ГОРЯЧО" if diff <= 2 else "🌡️ Тепло" if diff <= 5 else "❄️ Прохладно" if diff <= 15 else "🧊 Холодно"
                msg = f"⬇️ МЕНЬШЕ! {guess} больше загаданного. {temp}"

            session["msg"] = msg
            return redirect(url_for("game"))

    finished = session["attempts_left"] <= 0

    form = "" if finished else f"""
        <form method="post">
          <input name="guess" type="number" placeholder="Твоё число" autofocus required>
          <button type="submit">Угадать</button>
        </form>
    """

    body = f"""
      <h1>🎯 {cfg['name']}</h1>
      <div class="info">Диапазон: {session['low']}–{session['high']}</div>
      <div class="info">Осталось попыток: {session['attempts_left']}</div>
      <div class="msg">{msg}</div>
      {form}
      <p><a href="{url_for('index')}">← Сменить уровень</a></p>
    """
    return render(body)


if __name__ == "__main__":
    app.run()