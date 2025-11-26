# app.py
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import sqlite3
import os
import requests
import re
from datetime import datetime
from functools import wraps
from flask_compress import Compress

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_this_for_production'

Compress(app)

ADMIN_PASSWORD = "admin123"

TELEGRAM_BOT_TOKEN = "8471290559:AAEm9VWniUjY5uof1D8HcR0u4OrKzBMpB9I"
TELEGRAM_CHAT_ID = "6696995398"

COMPANY_PHONE = "+7 (495) 123-45-67"
COMPANY_EMAIL = "info@zagranexpress.ru"
COMPANY_ADDRESS = "Москва, ул. Тверская, д. 10"
TELEGRAM_MANAGER = "@your_manager"
WHATSAPP_NUMBER = "+79991234567"


def init_db():
    conn = sqlite3.connect('passport_service.db')
    c = conn.cursor()

    # Таблица заявок с сайта
    c.execute('''CREATE TABLE IF NOT EXISTS applications
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  phone TEXT NOT NULL,
                  email TEXT NOT NULL,
                  service_type TEXT NOT NULL,
                  urgency TEXT NOT NULL,
                  region TEXT NOT NULL,
                  ip_address TEXT,
                  created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

    # Таблица обратной связи
    c.execute('''CREATE TABLE IF NOT EXISTS contacts
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  email TEXT NOT NULL,
                  phone TEXT NOT NULL,
                  message TEXT NOT NULL,
                  ip_address TEXT,
                  created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

    # Таблица для заявок из Telegram бота
    c.execute('''CREATE TABLE IF NOT EXISTS telegram_applications
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  username TEXT,
                  name TEXT NOT NULL,
                  phone TEXT NOT NULL,
                  service TEXT NOT NULL,
                  created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

    # Таблица для ограничений по IP
    c.execute('''CREATE TABLE IF NOT EXISTS ip_limits
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  ip_address TEXT NOT NULL,
                  request_count INTEGER DEFAULT 0,
                  last_request_date DATE,
                  UNIQUE(ip_address))''')

    # Проверяем существование столбцов и добавляем их если нужно
    try:
        c.execute("SELECT ip_address FROM applications LIMIT 1")
    except sqlite3.OperationalError:
        c.execute("ALTER TABLE applications ADD COLUMN ip_address TEXT")

    try:
        c.execute("SELECT ip_address FROM contacts LIMIT 1")
    except sqlite3.OperationalError:
        c.execute("ALTER TABLE contacts ADD COLUMN ip_address TEXT")

    conn.commit()
    conn.close()


init_db()


def validate_name(name):
    if not name or len(name.strip()) < 2:
        return False, "ФИО должно содержать минимум 2 символа"

    pattern = r'^[a-zA-Zа-яА-ЯёЁ\s\-\.\']+$'
    if not re.match(pattern, name.strip()):
        return False, "ФИО может содержать только буквы, пробелы, дефисы и точки"

    if len(name.strip()) > 100:
        return False, "ФИО слишком длинное"

    return True, ""


def validate_phone(phone):
    if not phone:
        return False, "Телефон обязателен"

    clean_phone = re.sub(r'[\s\(\)\-]', '', phone)
    pattern = r'^(\+?\d{1,3})?[\s\-]?\(?\d{1,4}\)?[\s\-]?\d{1,4}[\s\-]?\d{1,4}[\s\-]?\d{1,9}$'
    if not re.match(pattern, clean_phone):
        return False, "Неверный формат телефона"

    if len(clean_phone) < 10:
        return False, "Телефон слишком короткий"

    return True, ""


def validate_email(email):
    if not email:
        return False, "Email обязателен"

    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, "Неверный формат email"

    return True, ""


def check_ip_limit(ip_address, max_requests=3):
    try:
        conn = sqlite3.connect('passport_service.db')
        c = conn.cursor()

        today = datetime.now().date()

        c.execute("SELECT request_count, last_request_date FROM ip_limits WHERE ip_address = ?", (ip_address,))
        result = c.fetchone()

        if result:
            request_count, last_date = result
            if last_date == str(today):
                if request_count >= max_requests:
                    conn.close()
                    return False
                else:
                    c.execute("UPDATE ip_limits SET request_count = request_count + 1 WHERE ip_address = ?",
                              (ip_address,))
            else:
                c.execute("UPDATE ip_limits SET request_count = 1, last_request_date = ? WHERE ip_address = ?",
                          (today, ip_address))
        else:
            c.execute("INSERT INTO ip_limits (ip_address, request_count, last_request_date) VALUES (?, 1, ?)",
                      (ip_address, today))

        conn.commit()
        conn.close()
        return True

    except Exception as e:
        app.logger.error(f"IP limit check error: {str(e)}")
        return True


def get_client_ip():
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0]
    else:
        return request.remote_addr


def send_telegram_notification(message):
    try:
        if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
            app.logger.warning("Telegram настройки не заданы - уведомления отключены")
            return False

        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            'chat_id': TELEGRAM_CHAT_ID,
            'text': message,
            'parse_mode': 'HTML'
        }

        response = requests.post(url, json=payload, timeout=10)
        return response.status_code == 200

    except Exception as e:
        app.logger.error(f"Ошибка отправки в Telegram: {str(e)}")
        return False


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)

    return decorated_function


@app.after_request
def add_header(response):
    if request.path.startswith('/static/'):
        response.cache_control.max_age = 3600
        response.cache_control.public = True
    return response


@app.route('/')
def index():
    return render_template('index.html',
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           company_address=COMPANY_ADDRESS,
                           telegram_manager=TELEGRAM_MANAGER,
                           whatsapp_number=WHATSAPP_NUMBER)


@app.route('/application', methods=['GET', 'POST'])
def application():
    if request.method == 'POST':
        client_ip = get_client_ip()

        if not check_ip_limit(client_ip):
            flash('Превышено максимальное количество заявок с вашего IP-адреса за сегодня', 'danger')
            return render_template('application.html',
                                   company_phone=COMPANY_PHONE,
                                   telegram_manager=TELEGRAM_MANAGER)

        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        service_type = request.form['service_type']
        urgency = request.form['urgency']
        region = request.form['region']

        name_valid, name_error = validate_name(name)
        phone_valid, phone_error = validate_phone(phone)
        email_valid, email_error = validate_email(email)

        if not all([name_valid, phone_valid, email_valid]):
            errors = []
            if not name_valid: errors.append(name_error)
            if not phone_valid: errors.append(phone_error)
            if not email_valid: errors.append(email_error)

            for error in errors:
                flash(error, 'danger')
            return render_template('application.html',
                                   company_phone=COMPANY_PHONE,
                                   telegram_manager=TELEGRAM_MANAGER)

        conn = sqlite3.connect('passport_service.db')
        c = conn.cursor()
        c.execute(
            "INSERT INTO applications (name, phone, email, service_type, urgency, region, ip_address) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (name, phone, email, service_type, urgency, region, client_ip))
        conn.commit()
        conn.close()

        notification_msg = f"""
🚀 <b>НОВАЯ ЗАЯВКА С САЙТА</b>

👤 <b>Имя:</b> {name}
📞 <b>Телефон:</b> {phone}
📧 <b>Email:</b> {email}
🎯 <b>Услуга:</b> {service_type}
⏱ <b>Срочность:</b> {urgency}
📍 <b>Регион:</b> {region}
🌐 <b>IP:</b> {client_ip}

💬 <i>Свяжись с клиентом в течение 30 минут!</i>
"""
        send_telegram_notification(notification_msg)

        return redirect(url_for('application') + '?success=true')

    return render_template('application.html',
                           company_phone=COMPANY_PHONE,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/info')
def info():
    return render_template('info.html',
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        client_ip = get_client_ip()

        if not check_ip_limit(client_ip):
            flash('Превышено максимальное количество сообщений с вашего IP-адреса за сегодня', 'danger')
            return render_template('contact.html',
                                   company_phone=COMPANY_PHONE,
                                   company_email=COMPANY_EMAIL,
                                   company_address=COMPANY_ADDRESS,
                                   telegram_manager=TELEGRAM_MANAGER)

        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        message = request.form['message']

        name_valid, name_error = validate_name(name)
        phone_valid, phone_error = validate_phone(phone)
        email_valid, email_error = validate_email(email)

        if not all([name_valid, phone_valid, email_valid]):
            errors = []
            if not name_valid: errors.append(name_error)
            if not phone_valid: errors.append(phone_error)
            if not email_valid: errors.append(email_error)

            for error in errors:
                flash(error, 'danger')
            return render_template('contact.html',
                                   company_phone=COMPANY_PHONE,
                                   company_email=COMPANY_EMAIL,
                                   company_address=COMPANY_ADDRESS,
                                   telegram_manager=TELEGRAM_MANAGER)

        conn = sqlite3.connect('passport_service.db')
        c = conn.cursor()
        c.execute("INSERT INTO contacts (name, email, phone, message, ip_address) VALUES (?, ?, ?, ?, ?)",
                  (name, email, phone, message, client_ip))
        conn.commit()
        conn.close()

        notification_msg = f"""
📩 <b>НОВОЕ СООБЩЕНИЕ С САЙТА</b>

👤 <b>Имя:</b> {name}
📞 <b>Телефон:</b> {phone}
📧 <b>Email:</b> {email}
💌 <b>Сообщение:</b>
{message}
🌐 <b>IP:</b> {client_ip}

💬 <i>Ответь клиенту в течение 24 часов!</i>
"""
        send_telegram_notification(notification_msg)

        return redirect(url_for('contact') + '?success=true')

    return render_template('contact.html',
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           company_address=COMPANY_ADDRESS,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/services')
def services():
    return render_template('services.html',
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/services/zagran')
def services_zagran():
    return render_template('services_zagran.html',
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/services/rf')
def services_rf():
    return render_template('services_rf.html',
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/services/visa')
def services_visa():
    return render_template('services_visa.html',
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/services/vnzh')
def services_vnzh():
    return render_template('services_vnzh.html',
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/calculator')
def calculator():
    return render_template('calculator.html',
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/api/telegram_application', methods=['POST'])
def telegram_application():
    try:
        data = request.json

        name_valid, name_error = validate_name(data.get('name', ''))
        phone_valid, phone_error = validate_phone(data.get('phone', ''))

        if not all([name_valid, phone_valid]):
            return jsonify({'status': 'error', 'message': 'Неверные данные'}), 400

        conn = sqlite3.connect('passport_service.db')
        c = conn.cursor()
        c.execute('''INSERT INTO telegram_applications 
                    (user_id, username, name, phone, service) 
                    VALUES (?, ?, ?, ?, ?)''',
                  (data.get('user_id'), data.get('username'),
                   data.get('name'), data.get('phone'), data.get('service')))
        conn.commit()
        conn.close()

        notification_msg = f"""
🤖 <b>НОВАЯ ЗАЯВКА ИЗ TELEGRAM БОТА</b>

👤 <b>Имя:</b> {data.get('name')}
📞 <b>Телефон:</b> {data.get('phone')}
🎯 <b>Услуга:</b> {data.get('service')}
👥 <b>Username:</b> @{data.get('username', 'не указан')}
🆔 <b>User ID:</b> {data.get('user_id')}

💬 <i>Свяжись с клиентом в течение 30 минут!</i>
"""
        send_telegram_notification(notification_msg)

        return jsonify({'status': 'success', 'message': 'Заявка сохранена'})

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/admin/stats')
@admin_required
def api_admin_stats():
    conn = sqlite3.connect('passport_service.db')
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM applications")
    apps_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM telegram_applications")
    telegram_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM contacts")
    contacts_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM applications WHERE DATE(created_date) = DATE('now')")
    new_apps_today = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM telegram_applications WHERE DATE(created_date) = DATE('now')")
    new_telegram_today = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM contacts WHERE DATE(created_date) = DATE('now')")
    new_contacts_today = c.fetchone()[0]

    conn.close()

    return jsonify({
        'apps_count': apps_count,
        'telegram_count': telegram_count,
        'contacts_count': contacts_count,
        'new_apps_today': new_apps_today,
        'new_telegram_today': new_telegram_today,
        'new_contacts_today': new_contacts_today,
        'total_today': new_apps_today + new_telegram_today + new_contacts_today,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/admin/recent_applications')
@admin_required
def api_recent_applications():
    conn = sqlite3.connect('passport_service.db')
    c = conn.cursor()

    c.execute("""
        SELECT 'website' as source, id, name, phone, email, service_type as service, created_date, ip_address
        FROM applications 
        ORDER BY created_date DESC 
        LIMIT 5
        UNION ALL
        SELECT 'telegram' as source, id, name, phone, '' as email, service, created_date, '' as ip_address
        FROM telegram_applications 
        ORDER BY created_date DESC 
        LIMIT 5
        ORDER BY created_date DESC 
        LIMIT 10
    """)

    applications = []
    for row in c.fetchall():
        applications.append({
            'source': row[0],
            'id': row[1],
            'name': row[2],
            'phone': row[3],
            'email': row[4],
            'service': row[5],
            'created_date': row[6],
            'ip_address': row[7]
        })

    conn.close()

    return jsonify(applications)


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        password = request.form['password']
        if password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash('Успешный вход в админ-панель!', 'success')
            return redirect(url_for('admin'))
        else:
            flash('Неверный пароль!', 'danger')
    return render_template('admin_login.html',
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash('Вы вышли из админ-панели', 'info')
    return redirect(url_for('index'))


@app.route('/admin')
@admin_required
def admin():
    conn = sqlite3.connect('passport_service.db')
    c = conn.cursor()

    c.execute("SELECT * FROM applications ORDER BY created_date DESC")
    applications = c.fetchall()

    c.execute("SELECT * FROM contacts ORDER BY created_date DESC")
    contacts = c.fetchall()

    c.execute("SELECT COUNT(*) FROM applications WHERE DATE(created_date) = DATE('now')")
    new_apps_today = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM telegram_applications WHERE DATE(created_date) = DATE('now')")
    new_telegram_today = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM contacts WHERE DATE(created_date) = DATE('now')")
    new_contacts_today = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM applications")
    apps_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM telegram_applications")
    telegram_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM contacts")
    contacts_count = c.fetchone()[0]

    pending_total = apps_count + telegram_count + contacts_count

    conn.close()

    return render_template('admin.html',
                           applications=applications,
                           contacts=contacts,
                           apps_count=apps_count,
                           telegram_count=telegram_count,
                           contacts_count=contacts_count,
                           new_apps_today=new_apps_today,
                           new_telegram_today=new_telegram_today,
                           new_contacts_today=new_contacts_today,
                           pending_total=pending_total,
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/admin/telegram_applications')
@admin_required
def admin_telegram_applications():
    conn = sqlite3.connect('passport_service.db')
    c = conn.cursor()

    c.execute("SELECT * FROM telegram_applications ORDER BY created_date DESC")
    telegram_apps = c.fetchall()

    c.execute("SELECT COUNT(DISTINCT user_id) FROM telegram_applications WHERE user_id IS NOT NULL")
    unique_users = c.fetchone()[0] or 0

    c.execute(
        "SELECT service, COUNT(*) as count FROM telegram_applications GROUP BY service ORDER BY count DESC LIMIT 5")
    popular_services = c.fetchall()

    conn.close()

    return render_template('admin_telegram.html',
                           applications=telegram_apps,
                           unique_users=unique_users,
                           popular_services=popular_services,
                           company_phone=COMPANY_PHONE,
                           company_email=COMPANY_EMAIL,
                           telegram_manager=TELEGRAM_MANAGER)


@app.route('/admin/delete_application/<int:app_id>')
@admin_required
def delete_application(app_id):
    conn = sqlite3.connect('passport_service.db')
    c = conn.cursor()
    c.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()
    flash('Заявка удалена!', 'success')
    return redirect(url_for('admin'))


@app.route('/admin/delete_contact/<int:contact_id>')
@admin_required
def delete_contact(contact_id):
    conn = sqlite3.connect('passport_service.db')
    c = conn.cursor()
    c.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
    conn.commit()
    conn.close()
    flash('Сообщение удалено!', 'success')
    return redirect(url_for('admin'))


@app.route('/admin/delete_telegram_application/<int:app_id>')
@admin_required
def delete_telegram_application(app_id):
    conn = sqlite3.connect('passport_service.db')
    c = conn.cursor()
    c.execute("DELETE FROM telegram_applications WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()
    flash('Заявка из Telegram удалена!', 'success')
    return redirect(url_for('admin_telegram_applications'))


if __name__ == '__main__':
    app.run(debug=True)