# Бот: читает, что играет в Spotify, и подставляет это в конец имени в Telegram.
# Имя выглядит так:  мажор [Artist - Track]
# Когда музыка остановлена — просто:  мажор

import os, time, base64, requests
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.account import UpdateProfileRequest

# ================== НАСТРОЙКИ ==================
# На Railway все значения задаются как Variables (переменные окружения),
# чтобы секреты не лежали в коде на GitHub.

TG_API_ID = int(os.environ.get("TG_API_ID", "0"))        # с my.telegram.org
TG_API_HASH = os.environ.get("TG_API_HASH", "")
TG_SESSION = os.environ.get("TG_SESSION", "")            # строка сессии (сгенеришь в Colab)

SPOTIFY_CLIENT_ID = os.environ.get("SPOTIFY_CLIENT_ID", "")
SPOTIFY_CLIENT_SECRET = os.environ.get("SPOTIFY_CLIENT_SECRET", "")
SPOTIFY_REFRESH_TOKEN = os.environ.get("SPOTIFY_REFRESH_TOKEN", "")

BASE_NAME = os.environ.get("BASE_NAME", "мажор")          # твой обычный ник (first_name)
POLL_SECONDS = int(os.environ.get("POLL_SECONDS", "20"))  # как часто проверять (не меньше 10)
# ===============================================


def get_spotify_token():
    auth = base64.b64encode(f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}".encode()).decode()
    r = requests.post(
        "https://accounts.spotify.com/api/token",
        headers={"Authorization": f"Basic {auth}"},
        data={"grant_type": "refresh_token", "refresh_token": SPOTIFY_REFRESH_TOKEN},
        timeout=15,
    )
    return r.json()["access_token"]


def get_current_track(token):
    r = requests.get(
        "https://api.spotify.com/v1/me/player/currently-playing",
        headers={"Authorization": f"Bearer {token}"},
        timeout=15,
    )
    if r.status_code == 204 or not r.text:   # ничего не играет
        return None
    data = r.json()
    if not data.get("is_playing"):           # на паузе — считаем как остановлено
        return None
    item = data.get("item")
    if not item:
        return None
    title = item["name"]
    artist = ", ".join(a["name"] for a in item["artists"])
    return f"{artist} - {title}"


def make_last_name(track):
    if not track:
        return ""
    s = f"[{track}]"
    if len(s) > 64:                          # лимит Telegram на длину имени
        s = s[:62] + "…]"
    return s


def main():
    if TG_SESSION:
        client = TelegramClient(StringSession(TG_SESSION), TG_API_ID, TG_API_HASH)
    else:
        # файл сессии сохранится на диск (tg_session.session) — повторный вход не потребуется
        client = TelegramClient("tg_session", TG_API_ID, TG_API_HASH)
    client.start()                           # при первом запуске спросит номер и код из Telegram
    print("Бот запущен.")

    token = get_spotify_token()
    token_time = time.time()
    last_set = None

    while True:
        try:
            if time.time() - token_time > 3000:   # токен живёт ~1 час, обновляем заранее
                token = get_spotify_token()
                token_time = time.time()

            track = get_current_track(token)
            new_last = make_last_name(track)

            if new_last != last_set:              # меняем имя ТОЛЬКО когда трек реально сменился
                client(UpdateProfileRequest(first_name=BASE_NAME, last_name=new_last))
                last_set = new_last
                print("Обновил имя:", BASE_NAME, new_last)
        except Exception as e:
            print("Ошибка:", e)

        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
