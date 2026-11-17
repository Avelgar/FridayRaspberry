# -*- coding: utf-8 -*-
import json
import os
import sys
import urllib.request
import urllib.error
import ssl
from config import API_BASE_URL, ACCOUNT_FILE

def get_ssl_context():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx

def load_account():
    """Загрузка учетных данных из account.json"""
    if not os.path.exists(ACCOUNT_FILE):
        return None
    try:
        with open(ACCOUNT_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return {
                "login": data.get("Login") or data.get("login") or "",
                "token": data.get("Token") or data.get("token") or ""
            }
    except Exception as e:
        print(f"⚠️ Ошибка чтения {ACCOUNT_FILE}: {e}")
        return None

def save_account(login, token):
    """Сохранение учетных данных в account.json (формат совместим с ПК и Android)"""
    try:
        data = {
            "Login": login,
            "Token": token
        }
        with open(ACCOUNT_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"💾 Данные аккаунта успешно сохранены в {ACCOUNT_FILE}")
        return True
    except Exception as e:
        print(f"❌ Ошибка записи {ACCOUNT_FILE}: {e}")
        return False

def http_post_json(endpoint, payload):
    url = f"{API_BASE_URL.rstrip('/')}/{endpoint.lstrip('/')}"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json; charset=utf-8"}
    )
    ctx = get_ssl_context()
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
            resp_data = resp.read().decode("utf-8")
            return resp.status, json.loads(resp_data)
    except urllib.error.HTTPError as e:
        try:
            err_body = e.read().decode("utf-8")
            return e.code, json.loads(err_body)
        except Exception:
            return e.code, {"status": "error", "message": f"HTTP {e.code}: {e.reason}"}
    except Exception as e:
        return 500, {"status": "error", "message": str(e)}

def login_account(login_or_email, password):
    """Авторизация на сервере и получение JWT-токена"""
    print(f"🔐 Выполняется вход для '{login_or_email}'...")
    status, data = http_post_json("login", {"login": login_or_email, "password": password})
    if status == 200 and data.get("status") == "success":
        token = data.get("token")
        user_login = data.get("user_login") or login_or_email
        save_account(user_login, token)
        print(f"✅ Успешный вход! Пользователь: {user_login}")
        return token
    else:
        err = data.get("message", "Неизвестная ошибка")
        print(f"❌ Ошибка входа ({status}): {err}")
        return None

def register_account(email, login, password):
    """Регистрация нового пользователя на сервере"""
    print(f"📝 Отправка запроса на регистрацию аккаунта '{login}' ({email})...")
    status, data = http_post_json("register", {
        "email": email,
        "login": login,
        "password": password
    })
    if status == 201 or data.get("status") == "success":
        print("✅ Регистрация отправлена! Проверьте вашу почту и перейдите по ссылке для активации аккаунта.")
        return True
    else:
        err = data.get("message", "Неизвестная ошибка")
        print(f"❌ Ошибка регистрации ({status}): {err}")
        return False

def get_token():
    """
    Получение токена:
    1. Из account.json
    2. Из переменной окружения FRIDAY_TOKEN
    3. При интерактивном запуске — запрос у пользователя
    """
    acc = load_account()
    if acc and acc.get("token"):
        return acc["token"]

    env_token = os.environ.get("FRIDAY_TOKEN")
    if env_token:
        return env_token

    if sys.stdin.isatty():
        print("\n" + "=" * 50)
        print("🤖 FRIDAY RASPBERRY: АВТОРИЗАЦИЯ АККАУНТА")
        print("=" * 50)
        print("1. Войти по логину и паролю")
        print("2. Зарегистрировать новый аккаунт")
        print("3. Ввести JWT токен вручную")
        print("0. Отмена / пропустить")
        choice = input("Выберите вариант (1-3): ").strip()

        if choice == "1":
            log = input("Логин или Email: ").strip()
            pwd = input("Пароль: ").strip()
            if log and pwd:
                return login_account(log, pwd)
        elif choice == "2":
            em = input("Email: ").strip()
            log = input("Логин: ").strip()
            pwd = input("Пароль: ").strip()
            if em and log and pwd:
                register_account(em, log, pwd)
                print("После подтверждения по email выполните повторный вход.")
        elif choice == "3":
            t = input("Введите токен JWT: ").strip()
            log = input("Логин пользователя: ").strip() or "User"
            if t:
                save_account(log, t)
                return t
    else:
        print(f"⚠️ Файл {ACCOUNT_FILE} не найден или не содержит токена.")
        print("💡 Запустите 'python auth.py' для авторизации или скопируйте account.json с ПК.")

    return None

if __name__ == "__main__":
    acc = load_account()
    if acc and acc.get("token"):
        print(f"📌 Текущий аккаунт: {acc.get('login')}")
        print(f"🔑 Токен: {acc['token'][:25]}...")
    else:
        print("⚠️ Аккаунт не настроен.")
    get_token()
