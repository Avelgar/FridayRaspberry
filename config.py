# -*- coding: utf-8 -*-
import os

URI = "wss://friday-assistant.ru/ws"
API_BASE_URL = "https://friday-assistant.ru"
MUSIC_FOLDER = "/home/avelgar/music"
PING_INTERVAL = 30

# Идентификация устройства в экосистеме Friday
DEVICE_NAME = "PiBot"
DEVICE_TYPE = "robot"
ACCOUNT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "account.json")

# Глобальные переменные состояния
state = {
    "bot_name": "пятница",
    "voice_name": "Aoede"
}
