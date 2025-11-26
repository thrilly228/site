import os
import logging
import requests
import json
import re
import time
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import sqlite3

BOT_TOKEN = "8471290559:AAEm9VWniUjY5uof1D8HcR0u4OrKzBMpB9I"
WEBSITE_URL = "http://localhost:5000"

COMPANY_PHONE = "+7 (495) 123-45-67"
COMPANY_EMAIL = "info@zagranexpress.ru"
COMPANY_ADDRESS = "Москва, ул. Тверская, д. 10"
TELEGRAM_MANAGER = "@your_manager"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)


def check_bot_antiflood(user_id, max_requests=15, time_window=300):
    """Антифлуд для Telegram бота"""
    conn = sqlite3.connect('passport_service.db')
    c = conn.cursor()

    now = datetime.now()
    time_ago = now - timedelta(seconds=time_window)

    c.execute("SELECT request_count, last_request FROM bot_antiflood WHERE user_id = ?", (user_id,))
    result = c.fetchone()

    if result:
        request_count, last_request = result
        last_request = datetime.fromisoformat(last_request)

        if now - last_request < timedelta(seconds=time_window):
            if request_count >= max_requests:
                conn.close()
                return False, "⏳ Слишком много запросов. Пожалуйста, подождите 5 минут, либо свяжитесь с нашим меннеджером"
            else:
                c.execute(
                    "UPDATE bot_antiflood SET request_count = request_count + 1, last_request = ? WHERE user_id = ?",
                    (now, user_id))
        else:
            # Сбрасываем счетчик если время вышло
            c.execute("UPDATE bot_antiflood SET request_count = 1, last_request = ? WHERE user_id = ?",
                      (now, user_id))
    else:
        c.execute("INSERT INTO bot_antiflood (user_id, request_count, last_request) VALUES (?, 1, ?)",
                  (user_id, now))

    conn.commit()
    conn.close()
    return True, ""


def validate_name_bot(name):
    if not name or len(name.strip()) < 2:
        return False, "ФИО должно содержать минимум 2 символа"

    # Защита от инъекций
    if any(char in name for char in ['<', '>', '"', "'", ';', '--', '/', '\\']):
        return False, "Недопустимые символы в ФИО"

    pattern = r'^[a-zA-Zа-яА-ЯёЁ\s\-\.\']+$'
    if not re.match(pattern, name.strip()):
        return False, "ФИО может содержать только буквы, пробелы, дефисы и точки"

    if len(name.strip()) > 100:
        return False, "ФИО слишком длинное"

    return True, ""


def validate_phone_bot(phone):
    if not phone:
        return False, "Телефон обязателен"

    clean_phone = re.sub(r'[\s\(\)\-]', '', phone)

    # Проверка на допустимые символы
    if not re.match(r'^[\d\+]+$', clean_phone):
        return False, "Телефон содержит недопустимые символы"

    pattern = r'^(\+?\d{1,3})?[\s\-]?\(?\d{1,4}\)?[\s\-]?\d{1,4}[\s\-]?\d{1,4}[\s\-]?\d{1,9}$'
    if not re.match(pattern, phone):
        return False, "Неверный формат телефона"

    if len(clean_phone) < 10:
        return False, "Телефон слишком короткий"

    return True, ""


async def send_application_to_website(user_data, user_id, username):
    try:
        application_data = {
            'user_id': user_id,
            'username': username,
            'name': user_data['name'],
            'phone': user_data['phone'],
            'service': user_data['service']
        }

        response = requests.post(
            f"{WEBSITE_URL}/api/telegram_application",
            json=application_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )

        if response.status_code == 200:
            return True
        else:
            logging.error(f"Ошибка отправки на сайт: {response.status_code}")
            return False

    except Exception as e:
        logging.error(f"Ошибка подключения к сайту: {e}")
        return False


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start с антифлудом"""
    user_id = update.message.from_user.id

    # Проверка антифлуда
    allowed, message = check_bot_antiflood(user_id)
    if not allowed:
        await update.message.reply_text(message)
        return

    keyboard = [
        [InlineKeyboardButton("🛂 Оформить заявку", callback_data="application")],
        [InlineKeyboardButton("💰 Узнать стоимость", callback_data="prices")],
        [InlineKeyboardButton("📞 Связаться с менеджером", callback_data="contact")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "👋 Добро пожаловать в ЗагранЭкспресс!\n\n"
        "Мы поможем оформить:\n"
        "• Загранпаспорта (5 и 10 лет)\n"
        "• Паспорта РФ\n"
        "• Визы всех стран\n"
        "• ВНЖ и банковские карты\n\n"
        "Выберите действие:",
        reply_markup=reply_markup
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки с антифлудом"""
    query = update.callback_query
    user_id = query.from_user.id

    # Проверка антифлуда
    allowed, message = check_bot_antiflood(user_id)
    if not allowed:
        await query.answer(message, show_alert=True)
        return

    await query.answer()

    if query.data == "application":
        keyboard = [
            [InlineKeyboardButton("📱 Оставить заявку здесь", callback_data="application_here")],
            [InlineKeyboardButton("◀️ Назад", callback_data="back_to_main")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            "📋 *Оформление заявки*\n\n"
            "Вы можете оставить заявку прямо здесь в боте:\n\n"
            "Что предпочитаете?",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

    elif query.data == "application_here":
        context.user_data['waiting_for'] = 'name'
        await query.edit_message_text(
            "📝 *Оформление заявки в боте*\n\n"
            "Для начала введите ваше ФИО (можно только фамилию):\n\n"
            "*Пример:* Иванов Иван Иванович",
            parse_mode='Markdown'
        )

    elif query.data == "prices":
        keyboard = [
            [InlineKeyboardButton("🛂 Загранпаспорта", callback_data="price_passport")],
            [InlineKeyboardButton("📘 Паспорта РФ", callback_data="price_rf")],
            [InlineKeyboardButton("🌍 Визы", callback_data="price_visa")],
            [InlineKeyboardButton("◀️ Назад", callback_data="back_to_main")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            "💰 *Стоимость услуг*\n\n"
            "Выберите категорию для просмотра цен:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

    elif query.data == "price_passport":
        text = (
            "🛂 *Загранпаспорта*\n\n"
            "*Взрослые (10 лет):*\n"
            "• Стандарт (15-20 дней): от 19 000 ₽\n"
            "• Срочное (4-7 дней): от 63 000 ₽\n\n"
            "*Детские:*\n"
            "• На 5 лет: от 17 000 ₽\n"
            "• На 10 лет: от 18 000 ₽\n\n"
            "📞 *Точную стоимость уточняйте у менеджера*"
        )
        keyboard = [[InlineKeyboardButton("◀️ Назад", callback_data="prices")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    elif query.data == "price_rf":
        text = (
            "📘 *Паспорта РФ*\n\n"
            "*Услуги:*\n"
            "• Первичное получение в 14 лет\n"
            "• Замена в 20 и 45 лет\n"
            "• Восстановление при утере\n"
            "• Замена при смене фамилии\n\n"
            "📞 *Стоимость уточняйте у менеджера*"
        )
        keyboard = [[InlineKeyboardButton("◀️ Назад", callback_data="prices")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    elif query.data == "price_visa":
        text = (
            "🌍 *Визы*\n\n"
            "*Направления:*\n"
            "• Европа (Франция, Испания, Италия, Германия)\n"
            "• США\n"
            "• Англия\n"
            "• Азия и другие страны\n\n"
            "📞 *Стоимость зависит от страны и сроков*"
        )
        keyboard = [[InlineKeyboardButton("◀️ Назад", callback_data="prices")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

    elif query.data == "contact":
        keyboard = [
            [InlineKeyboardButton("📞 Позвонить", url=f"tel:{COMPANY_PHONE}")],
            [InlineKeyboardButton("💬 Написать менеджеру", url=f"https://t.me/{TELEGRAM_MANAGER[1:]}")],
            [InlineKeyboardButton("◀️ Назад", callback_data="back_to_main")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            f"📞 *Контакты*\n\n"
            f"Телефон: {COMPANY_PHONE}\n"
            f"Email: {COMPANY_EMAIL}\n"
            f"Адрес: {COMPANY_ADDRESS}\n\n"
            f"🕒 Режим работы:\n"
            f"Пн-Пт: 9:00-20:00\n"
            f"Сб-Вс: 10:00-18:00",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

    elif query.data == "back_to_main":
        keyboard = [
            [InlineKeyboardButton("🛂 Оформить заявку", callback_data="application")],
            [InlineKeyboardButton("💰 Узнать стоимость", callback_data="prices")],
            [InlineKeyboardButton("📞 Связаться с менеджером", callback_data="contact")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            "👋 Добро пожаловать в ЗагранЭкспресс!\n\n"
            "Мы поможем оформить:\n"
            "• Загранпаспорта (5 и 10 лет)\n"
            "• Паспорта РФ\n"
            "• Визы всех стран\n"
            "• ВНЖ и банковские карты\n\n"
            "Выберите действие:",
            reply_markup=reply_markup
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений с антифлудом"""
    user_data = context.user_data
    user_id = update.message.from_user.id
    text = update.message.text

    # Проверка антифлуда
    allowed, message = check_bot_antiflood(user_id)
    if not allowed:
        await update.message.reply_text(message)
        return

    if 'waiting_for' not in user_data:
        await update.message.reply_text("Используйте кнопки для навигации 📱")
        return

    if user_data['waiting_for'] == 'name':
        name_valid, name_error = validate_name_bot(text)
        if not name_valid:
            await update.message.reply_text(
                f"❌ {name_error}\n\n"
                "Пожалуйста, введите корректное ФИО (можно только фамилию):\n"
                "*Пример:* Иванов Иван Иванович",
                parse_mode='Markdown'
            )
            return

        user_data['name'] = text
        user_data['waiting_for'] = 'phone'
        await update.message.reply_text(
            "📱 Теперь введите ваш номер телефона:\n\n"
            "*Пример:* +7 900 123-45-67",
            parse_mode='Markdown'
        )

    elif user_data['waiting_for'] == 'phone':
        phone_valid, phone_error = validate_phone_bot(text)
        if not phone_valid:
            await update.message.reply_text(
                f"❌ {phone_error}\n\n"
                "Пожалуйста, введите корректный номер телефона:\n"
                "*Пример:* +7 900 123-45-67",
                parse_mode='Markdown'
            )
            return

        user_data['phone'] = text
        user_data['waiting_for'] = 'service'

        keyboard = [
            [InlineKeyboardButton("🛂 Загранпаспорт", callback_data="service_passport")],
            [InlineKeyboardButton("📘 Паспорт РФ", callback_data="service_rf")],
            [InlineKeyboardButton("🌍 Виза", callback_data="service_visa")],
            [InlineKeyboardButton("💳 ВНЖ/Карта", callback_data="service_other")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "🎯 Выберите услугу:",
            reply_markup=reply_markup
        )


async def service_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора услуги с антифлудом"""
    query = update.callback_query
    user_id = query.from_user.id

    # Проверка антифлуда
    allowed, message = check_bot_antiflood(user_id)
    if not allowed:
        await query.answer(message, show_alert=True)
        return

    await query.answer()

    service_names = {
        'service_passport': 'Загранпаспорт',
        'service_rf': 'Паспорт РФ',
        'service_visa': 'Виза',
        'service_other': 'ВНЖ/Банковская карта'
    }

    if query.data in service_names:
        context.user_data['service'] = service_names[query.data]
        user_id = query.from_user.id
        username = query.from_user.username

        success = await send_application_to_website(context.user_data, user_id, username)

        keyboard = []
        reply_markup = InlineKeyboardMarkup(keyboard)

        if success:
            await query.edit_message_text(
                "✅ *Заявка принята и сохранена в системе!*\n\n"
                "Наш менеджер свяжется с вами в течение 30 минут.\n\n"
                "Спасибо за обращение!",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
        else:
            await query.edit_message_text(
                "✅ *Заявка принята!*\n\n"
                "Наш менеджер свяжется с вами в течение 30 минут.\n\n"
                "Спасибо за обращение!",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )

        context.user_data.clear()


def main():
    """Запуск бота"""
    application = Application.builder().token(BOT_TOKEN).build()

    # Обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(
        CallbackQueryHandler(button_handler, pattern="^(application|prices|contact|price_|back_to_main)"))
    application.add_handler(CallbackQueryHandler(service_handler, pattern="^service_"))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Запуск
    print("🤖 Бот запущен с системой антифлуда...")
    application.run_polling()


if __name__ == '__main__':
    main()