# -*- coding: utf-8 -*-
import json
import base64
import threading

def process_message(message_json, voice_service):
    try:
        data = json.loads(message_json)
        msg_type = data.get("type")
        user_msg_id = data.get("user_msg_id")

        if msg_type == "account_sync_success":
            user_login = data.get("user_login", "Пользователь")
            print(f"✅ [AUTH] Робот успешно авторизован! Аккаунт: {user_login}")
            dialog_id = data.get("dialog_id")
            if dialog_id:
                print(f"💬 [AUTH] Подключен к диалогу #{dialog_id}")
            return

        elif msg_type == "auth_error":
            err_msg = data.get("message", "Неизвестная ошибка")
            print(f"❌ [AUTH ERROR] Ошибка авторизации на сервере: {err_msg}")
            return

        elif msg_type == "user_transcription":
            text = data.get("text", "")
            if text and "Аудиосообщение" not in text:
                print(f"🗣️ [ВЫ СКАЗАЛИ]: {text}")

        elif msg_type == "new_message":
            actions = data.get("actions", [])
            text = data.get("text", "")
            sender = data.get("sender", "Бот")

            is_final = not text and not actions

            if actions:
                for act in actions:
                    a_type = act.get("action_type", "")
                    a_val = act.get("action_value", "")
                    print(f"⚙️ [ДЕЙСТВИЕ]: {a_type} -> '{a_val}'")
                    voice_service.process_action(a_type, a_val, user_msg_id)

            if text:
                print(f"🤖 [{sender}]: {text.strip()}")

            audio_b64 = data.get("audio_base64", "")
            if audio_b64:
                voice_service.play_audio_chunk(base64.b64decode(audio_b64))

            if is_final:
                print("✅ [СЕРВЕР]: Ход завершен, микрофон разблокирован.")
                voice_service.server_finished_response()

        elif msg_type == "audio_chunk":
            chunk = base64.b64decode(data.get("audio_base64", ""))
            voice_service.play_audio_chunk(chunk)

        elif msg_type == "delete_message":
            print("🗑️ [СЕРВЕР]: Сообщение удалено (пустой ответ).")
            voice_service.server_finished_response()

    except Exception as e:
        print(f"❌ Ошибка обработки JSON: {e}")
