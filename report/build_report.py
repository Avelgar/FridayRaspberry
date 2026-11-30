# -*- coding: utf-8 -*-
"""Сборка итогового документа отчёта."""
import os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
import docx_kit as kit
import content1, content2

doc = Document()
kit.setup(doc)
kit.footer_pagenum(doc)
kit.title_page(doc)
kit.toc(doc)

kit.render(doc, content1.BLOCKS)
kit.render(doc, content2.BLOCKS)

# ======================= ПРИЛОЖЕНИЕ А =======================
kit.pagebreak(doc)
kit.h1(doc, 'Приложение А. Кодовая база')
kit.para(doc, 'Ниже приведены ключевые фрагменты программного комплекса. Полные листинги '
              'размещены в репозитории проекта. Версии программного обеспечения: '
              'Raspberry Pi OS (Debian 12), Python 3.11, adafruit-circuitpython-pca9685 1.5.1, '
              'adafruit-blinka 8.50.0, pygame 2.5.2, pyaudio 0.2.14, websockets 12.0. '
              'Версия кода соответствует коммиту 4032c5a репозитория FridayRaspberry.')

kit.h3(doc, 'А.1 Модуль конфигурации (config.py)')
kit.code_block(doc, '''# -*- coding: utf-8 -*-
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
}''')

kit.h3(doc, 'А.2 Инициализация контроллера приводов (peripherals.py)')
kit.code_block(doc, '''class RobotController:
    def __init__(self):
        self.available = False
        self.lock = threading.Lock()
        self.servos = []            # Список кортежей: (kit, channel)
        self.pca1 = None
        self.pca2 = None
        self.current_angles = []
        self._stop_motion_flag = False
        self._active_motion_thread = None

        if ServoKit is None:
            print("Библиотека adafruit_servokit не установлена. Моторы отключены.")
            return

        # 1. Первая плата PCA9685 (0x40) - 9 сервоприводов (MG90S)
        self.pca1 = ServoKit(channels=16, address=0x40)
        for ch in range(9):
            self.pca1.servo[ch].set_pulse_width_range(500, 2500)
            self.servos.append((self.pca1, ch))

        # 2. Вторая плата PCA9685 (0x60) - ещё 9 сервоприводов
        self.pca2 = ServoKit(channels=16, address=0x60)
        for ch in range(9):
            self.pca2.servo[ch].set_pulse_width_range(500, 2500)
            self.servos.append((self.pca2, ch))
        self.current_angles = [90] * len(self.servos)
        self.available = True''')

kit.h3(doc, 'А.3 Установка угла привода с защитой критической секции (peripherals.py)')
kit.code_block(doc, '''    def set_servo_angle(self, index, angle):
        """Установка угла для конкретного сервопривода (0..17)"""
        if not self.available or index < 0 or index >= len(self.servos):
            return
        angle = max(0, min(180, int(angle)))
        kit_, ch = self.servos[index]
        with self.lock:
            try:
                kit_.servo[ch].angle = angle
                self.current_angles[index] = angle
            except Exception:
                pass

    def center_all(self):
        """Возврат всех 18 сервоприводов в нейтральное положение 90 градусов"""
        if not self.available:
            return
        print("Выставляем все 18 серв в исходное положение 90...")
        self.set_all_angles(90)''')

kit.h3(doc, 'А.4 Авторизация и сетевой обмен (main.py)')
kit.code_block(doc, '''async def websocket_handler(ws_queue, voice_service, token):
    ssl_ctx = ssl.create_default_context()
    ssl_ctx.check_hostname = False
    ssl_ctx.verify_mode = ssl.CERT_NONE

    while True:
        try:
            async with websockets.connect(URI, ssl=ssl_ctx) as ws:
                if token:
                    auth_data = {
                        "type": "auth", "token": token,
                        "device_name": DEVICE_NAME, "device_type": DEVICE_TYPE
                    }
                    await ws.send(base64.b64encode(
                        json.dumps(auth_data).encode()).decode())

                async def send_loop():
                    while True:
                        data = await ws_queue.get()
                        await ws.send(base64.b64encode(
                            json.dumps(data).encode()).decode())

                async def ping_loop():
                    while True:
                        await asyncio.sleep(PING_INTERVAL)
                        voice_service.put_ws({"type": "ping",
                                              "timestamp": time.time()})

                async def recv_loop():
                    while True:
                        msg = await ws.recv()
                        process_message(base64.b64decode(msg).decode(),
                                        voice_service)

                await asyncio.gather(send_loop(), ping_loop(), recv_loop())
        except Exception:
            await asyncio.sleep(5)''')

kit.h3(doc, 'А.5 Модуль автозапуска (friday-robot.service)')
kit.code_block(doc, '''[Unit]
Description=Friday PiBot robot client
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/FridayRaspberry
ExecStart=/usr/bin/python3 /home/pi/FridayRaspberry/main.py
Restart=always
RestartSec=10
StandardOutput=append:/home/pi/robot.log
StandardError=append:/home/pi/robot.log

[Install]
WantedBy=multi-user.target''')

# ======================= ПРИЛОЖЕНИЕ Б =======================
kit.pagebreak(doc)
kit.h1(doc, 'Приложение Б. Схемы, чертежи и материалы испытаний')
kit.para(doc, 'В приложении приведены изображения, дополняющие основной текст: аксонометрия '
              'деталей узла качалки, фотографии узла и стенда, а также места для размещения '
              'снимков экрана с результатами диагностических команд.')
kit.figure(doc, os.path.join(kit.FIG, 'parts_isometric.png'),
           'Рисунок Б.1 – Аксонометрия деталей узла качалки: арка, коробка, втулка', 16.0)
kit.figure(doc, os.path.join(kit.IMG, 'uzel_krupno.jpg'),
           'Рисунок Б.2 – Узел качалки: вид сбоку, виден подшипник в ухе арки', 10.0)

kit.para(doc, 'Рисунок Б.3 – Результат выполнения команды i2cdetect -y 1: адреса 0x40 и 0x60. '
              '[Вставить снимок экрана терминала.]')
kit.para(doc, 'Рисунок Б.4 – Результат выполнения команды jstest /dev/input/js0: '
              'состояния осей и кнопок геймпада. [Вставить снимок экрана терминала.]')
kit.para(doc, 'Рисунок Б.5 – Журнал работы робота: детектирование речи, передача кадров камеры, '
              'выполнение команды движения. [Вставить снимок экрана.]')
kit.para(doc, 'Таблица Б.1 – Протокол проверки каналов приводов. [Заполнить по результатам '
              'поочерёдной установки углов 0, 90 и 180 градусов для каждого из 18 каналов.]')

out = os.path.join(BASE, 'Отчёт_по_практике_PiBot.docx')
doc.save(out)

# оценка объёма
chars = 0
for b in content1.BLOCKS + content2.BLOCKS:
    if b[0] == 'p':
        chars += len(b[1])
print("saved:", out)
print("символов основного текста:", chars, "≈ страниц:", round(chars / 1800, 1))
