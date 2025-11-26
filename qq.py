import requests
import time

BOT_TOKEN = "8471290559:AAEm9VWniUjY5uof1D8HcR0u4OrKzBMpB9I"


def get_chat_id():
    print("🤖 Ожидаю сообщение в бота...")
    print("📱 Напиши ЛЮБОЕ сообщение своему боту в Telegram")
    print("⏳ Ожидаю 30 секунд...")

    last_update_id = 0

    try:
        while True:
            # Получаем обновления
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
            params = {'offset': last_update_id + 1, 'timeout': 30}

            response = requests.get(url, params=params, timeout=35)
            data = response.json()

            if data.get('ok') and data['result']:
                for update in data['result']:
                    last_update_id = update['update_id']

                    if 'message' in update:
                        chat_id = update['message']['chat']['id']
                        first_name = update['message']['chat'].get('first_name', '')
                        username = update['message']['chat'].get('username', '')

                        print("\n" + "=" * 50)
                        print("✅ Chat ID найден!")
                        print("=" * 50)
                        print(f"🆔 Твой Chat ID: {chat_id}")
                        print(f"👤 Имя: {first_name}")
                        print(f"📱 Username: @{username}")
                        print("=" * 50)
                        print("\n📋 Скопируй этот Chat ID и вставь в app.py:")
                        print(f"TELEGRAM_CHAT_ID = \"{chat_id}\"")
                        print("=" * 50)
                        return

                    elif 'callback_query' in update:
                        chat_id = update['callback_query']['message']['chat']['id']
                        first_name = update['callback_query']['from'].get('first_name', '')
                        username = update['callback_query']['from'].get('username', '')

                        print("\n" + "=" * 50)
                        print("✅ Chat ID найден (из callback)!")
                        print("=" * 50)
                        print(f"🆔 Твой Chat ID: {chat_id}")
                        print(f"👤 Имя: {first_name}")
                        print(f"📱 Username: @{username}")
                        print("=" * 50)
                        print("\n📋 Скопируй этот Chat ID и вставь в app.py:")
                        print(f"TELEGRAM_CHAT_ID = \"{chat_id}\"")
                        print("=" * 50)
                        return

            print("❌ Сообщение не получено. Попробуй еще раз...")
            time.sleep(5)

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        print("Проверь токен бота и интернет соединение")


if __name__ == '__main__':
    get_chat_id()