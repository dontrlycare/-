# Запусти ОДИН РАЗ, чтобы получить refresh_token для Spotify.
# Нужен только при настройке. Потом этот файл больше не понадобится.

import requests, base64, urllib.parse

# --- ВСТАВЬ СВОИ ДАННЫЕ ИЗ Spotify for Developers ---
CLIENT_ID = "СЮДА_CLIENT_ID"
CLIENT_SECRET = "СЮДА_CLIENT_SECRET"
# Этот же адрес добавь в настройках приложения Spotify в поле Redirect URIs:
REDIRECT_URI = "https://127.0.0.1:8888/callback"
# ----------------------------------------------------

SCOPE = "user-read-currently-playing user-read-playback-state"

params = {
    "client_id": CLIENT_ID,
    "response_type": "code",
    "redirect_uri": REDIRECT_URI,
    "scope": SCOPE,
}
auth_url = "https://accounts.spotify.com/authorize?" + urllib.parse.urlencode(params)

print("\n1) Открой эту ссылку в браузере телефона и нажми Agree:\n")
print(auth_url)
print("\n2) Тебя перекинет на адрес вида:")
print("   https://127.0.0.1:8888/callback?code=ОЧЕНЬ_ДЛИННЫЙ_КОД")
print("   Страница НЕ загрузится — это нормально. Скопируй ВЕСЬ адрес из строки браузера.\n")

redirect_response = input("Вставь сюда этот адрес целиком и нажми Enter:\n").strip()
code = urllib.parse.parse_qs(urllib.parse.urlparse(redirect_response).query)["code"][0]

auth_header = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
resp = requests.post(
    "https://accounts.spotify.com/api/token",
    headers={"Authorization": f"Basic {auth_header}"},
    data={
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": REDIRECT_URI,
    },
    timeout=15,
)
data = resp.json()

if "refresh_token" in data:
    print("\n✅ ГОТОВО. Скопируй и сохрани свой refresh_token:\n")
    print(data["refresh_token"])
    print("\nЕго вставишь в bot.py в поле SPOTIFY_REFRESH_TOKEN.")
else:
    print("\n❌ Что-то пошло не так, ответ Spotify:")
    print(data)
