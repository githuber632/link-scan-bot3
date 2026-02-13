import os
import sys
import subprocess

# --- АВТО-УСТАНОВКА ЗАВИСИМОСТЕЙ (КОСТЫЛЬ ДЛЯ СЕРВЕРА) ---
def install_packages():
    packages = ["telethon", "requests", "cryptg", "hachoir"]
    for package in packages:
        try:
            __import__(package)
        except ImportError:
            print(f"📦 Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])

try:
    import telethon
except ImportError:
    print("⚠️ Telethon not found. Starting auto-install...")
    install_packages()
    print("✅ Packages installed. Restarting script...")
    os.execv(sys.executable, ['python'] + sys.argv)

# --- ОСНОВНОЙ КОД ---
import re
import time
import asyncio
import json
import hashlib
import requests
from datetime import datetime
from telethon import TelegramClient, events, types
from telethon.tl.types import KeyboardButtonCallback, ReplyKeyboardMarkup, KeyboardButton, KeyboardButtonRow
from telethon import Button

# --- 1. НАСТРОЙКИ И КЛЮЧИ ---
API_ID = 32900701
API_HASH = "a21bf02b688abe26cb666a994fe378c1"
BOT_TOKEN = "7687831973:AAGbSvCWGJ_19R3TlbsqcYDbcYmUqyUng8o"
ADMIN_ID = 7517039097

# Ключи API
VT_API_KEY = "e03047b6bca2a89fbe8fd48f314b926ccd8df917d18ba554ff7f0aa4adaa0a22"
URLSCAN_API_KEY = "0195b3db-a4d7-766a-8cd0-0b7838ea529a"
METADEFENDER_API_KEY = "fe8ae372ade03fc4c048945d5b7629d2"

DATA_FILE = "user_data.json"
CONFIG_FILE = "config.json"
MAX_FILE_SIZE = 50 * 1024 * 1024 # 50 MB Limit
TEMP_DIR = "downloads"

if not os.path.exists(TEMP_DIR):
    os.makedirs(TEMP_DIR)

# --- 2. ТЕКСТЫ ---
MESSAGES = {
    'ru': {
        'welcome': "👋 **Добро пожаловать!**\n\nЯ бот-защитник. Я проверяю файлы и ссылки через топовые мировые антивирусы.\n\nПожалуйста, выберите язык:",
        'language_selected': "🇷🇺 Язык установлен. Вы в главном меню.",
        'btn_buy_pro': "💎 Купить Pro",
        'btn_about': "ℹ️ О боте",
        'btn_support': "👨‍💻 Поддержка",
        'btn_lang': "🌐 Сменить язык",
        'btn_profile': "👤 Профиль",
        'btn_admin': "👑 Админ-панель",
        'about_text': "🤖 **Link Checker Bot v2.0**\n\nЯ использую мощности **VirusTotal, URLScan и MetaDefender**.\nМоя цель — защитить ваше устройство от скрытых угроз.\n\nПросто отправьте мне файл или ссылку!",
        'support_text': "💬 **Поддержка**\n\nПо всем вопросам пишите создателю:\n👉 @tofr_uz",
        'ad_text': "🚀 **LINK CHECKER PRO**\n\nЗачем рисковать безопасностью?\n\n⚡️ **Моментальная проверка**\nМы используем выделенные сервера для Pro-пользователей.\n\n🛡 **Тройная защита**\nВаш файл проверяется сразу через 3 мощнейших движка:\n1. VirusTotal (70+ антивирусов)\n2. URLScan.io (Глубокий анализ ссылок)\n3. MetaDefender (Корпоративная защита)\n\n🌍 **Дополнительно**\nДоступ к английскому языку и приоритетная поддержка.\n\n💎 **Цена: всего {} Stars** (навсегда)",
        'btn_pay': "Купить за {} ⭐️",
        'pro_title': "Link Checker PRO",
        'pro_desc': "Доступ ко всем функциям защиты",
        'pro_thanks': "🎉 **Поздравляем!**\nВы стали Pro-пользователем. Теперь вы под максимальной защитой.",
        'pro_already': "✅ У вас уже активирован Pro-статус.",
        'scan_started': "🔍 **Инициализация...**",
        'downloading': "📥 **Скачивание из Telegram:** {}%",
        'hashing': "🔢 **Сверка хеш-суммы...**",
        'uploading': "☁️ **Загрузка в антивирус...**",
        'analyzing': "⏳ **Анализ данных...**",
        'report_safe': "🟢 **БЕЗОПАСНО**",
        'report_danger': "🔴 **ОБНАРУЖЕНА УГРОЗА**",
        'report_error': "🟡 **Ошибка проверки**",
        'file_too_big': "❌ **Файл слишком большой!**\nЛимит: 50 МБ.",
        'profile_text': "👤 **Ваш профиль**\n\n🆔 ID: `{}`\n🔰 Статус: **{}**\n📅 Регистрация: {}\n🌐 Язык: {}",
        'danger_warning': "\n⛔️ **НЕ ОТКРЫВАЙТЕ ЭТОТ ФАЙЛ!** ⛔️"
    },
    'uz': {
        'welcome': "👋 **Xush kelibsiz!**\n\nMen himoyachi botman. Fayllar va havolalarni eng yaxshi antiviruslar orqali tekshiraman.\n\nIltimos, tilni tanlang:",
        'language_selected': "🇺🇿 Til tanlandi. Asosiy menyudasiz.",
        'btn_buy_pro': "💎 Pro sotib olish",
        'btn_about': "ℹ️ Bot haqida",
        'btn_support': "👨‍💻 Qo'llab-quvvatlash",
        'btn_lang': "🌐 Tilni o'zgartirish",
        'btn_profile': "👤 Profil",
        'btn_admin': "👑 Admin Panel",
        'about_text': "🤖 **Link Checker Bot v2.0**\n\nMen **VirusTotal, URLScan va MetaDefender** quvvatidan foydalanaman.\nMaqsadim — qurilmangizni yashirin xavflardan himoya qilish.\n\nShunchaki menga fayl yoki havola yuboring!",
        'support_text': "💬 **Yordam**\n\nBarcha savollar bo'yicha yaratuvchiga yozing:\n👉 @tofr_uz",
        'ad_text': "🚀 **LINK CHECKER PRO**\n\nXavfsizlik bilan tavakkal qilmang!\n\n⚡️ **Tezkor tekshiruv**\nPro-foydalanuvchilar uchun alohida serverlar.\n\n🛡 **Uch karra himoya**\nFaylingiz birdaniga 3 ta kuchli tizim orqali tekshiriladi:\n1. VirusTotal (70+ antiviruslar)\n2. URLScan.io (Havolalar tahlili)\n3. MetaDefender (Korporativ himoya)\n\n🌍 **Qo'shimcha**\nIngliz tili va ustuvor yordam.\n\n💎 **Narxi: atigi {} Stars** (bir umrga)",
        'btn_pay': "{} ⭐️ ga sotib olish",
        'pro_title': "Link Checker PRO",
        'pro_desc': "Barcha himoya funksiyalariga kirish",
        'pro_thanks': "🎉 **Tabriklaymiz!**\nSiz Pro-foydalanuvchi bo'ldingiz. Endi siz maksimal himoyadasiz.",
        'pro_already': "✅ Sizda Pro-status allaqachon mavjud.",
        'scan_started': "🔍 **Boshlanmoqda...**",
        'downloading': "📥 **Telegramdan yuklanmoqda:** {}%",
        'hashing': "🔢 **Xesh tekshirilmoqda...**",
        'uploading': "☁️ **Antivirusga yuklanmoqda...**",
        'analyzing': "⏳ **Tahlil qilinmoqda...**",
        'report_safe': "🟢 **XAVFSIZ**",
        'report_danger': "🔴 **XAVF ANIQLANDI**",
        'report_error': "🟡 **Tekshirish xatosi**",
        'file_too_big': "❌ **Fayl juda katta!**\nLimit: 50 MB.",
        'profile_text': "👤 **Sizning profilingiz**\n\n🆔 ID: `{}`\n🔰 Status: **{}**\n📅 Ro'yxatdan o'tish: {}\n🌐 Til: {}",
        'danger_warning': "\n⛔️ **BU FAYLNI OCHMANG!** ⛔️"
    },
    'en': {
        'welcome': "👋 **Welcome!**",
        'language_selected': "🇬🇧 Language selected.",
        'btn_buy_pro': "💎 Buy Pro",
        'btn_about': "ℹ️ About Bot",
        'btn_support': "👨‍💻 Support",
        'btn_lang': "🌐 Change Language",
        'btn_profile': "👤 Profile",
        'btn_admin': "👑 Admin Panel",
        'about_text': "🤖 **Link Checker Bot v2.0**\n\nI use **VirusTotal, URLScan, and MetaDefender**.\nSend me a file or link!",
        'support_text': "💬 **Support**\n\nContact the creator:\n👉 @tofr_uz",
        'ad_text': "🚀 **LINK CHECKER PRO**\n\n⚡️ **Instant Scan**\n🛡 **Triple Protection**\n\n💎 **Price: {} Stars**",
        'btn_pay': "Buy for {} ⭐️",
        'pro_title': "Link Checker PRO",
        'pro_desc': "Full Access",
        'pro_thanks': "🎉 **Congratulations!** You are now a Pro user.",
        'pro_already': "✅ You already have Pro status.",
        'scan_started': "🔍 **Initializing...**",
        'downloading': "📥 **Downloading from Telegram:** {}%",
        'hashing': "🔢 **Checking hash...**",
        'uploading': "☁️ **Uploading to Antivirus...**",
        'analyzing': "⏳ **Analyzing...**",
        'report_safe': "🟢 **SAFE**",
        'report_danger': "🔴 **THREAT DETECTED**",
        'report_error': "🟡 **Scan Error**",
        'file_too_big': "❌ **File too big!**\nLimit: 50 MB.",
        'profile_text': "👤 **Your Profile**\n\n🆔 ID: `{}`\n🔰 Status: **{}**\n📅 Registered: {}\n🌐 Language: {}",
        'danger_warning': "\n⛔️ **DO NOT OPEN THIS FILE!** ⛔️"
    }
}

# --- 3. ХРАНИЛИЩЕ ДАННЫХ (JSON) ---
user_data = {}
config_data = {"pro_price": 100}
admin_states = {}

def load_data():
    global user_data, config_data
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                user_data = {int(k): v for k, v in data.items()}
        except Exception as e:
            print(f"Error loading user data: {e}")
            user_data = {}
    
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")

def save_data():
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(user_data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Error saving user data: {e}")

def save_config():
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Error saving config: {e}")

def is_user_pro(user_id):
    if user_id == ADMIN_ID: return True
    return user_data.get(user_id, {}).get('is_pro', False)

def get_lang(user_id):
    return user_data.get(user_id, {}).get('lang', 'ru')

def get_text(key, user_id):
    lang = get_lang(user_id)
    return MESSAGES.get(lang, MESSAGES['ru']).get(key)

# Функция обновления данных пользователя (имя, юзернейм)
def update_user_info(user):
    if user.id not in user_data:
        user_data[user.id] = {
            'lang': 'ru', 
            'is_pro': False, 
            'reg_date': datetime.now().strftime("%Y-%m-%d")
        }
    
    # Собираем полное имя
    first = user.first_name or ""
    last = user.last_name or ""
    full_name = (first + " " + last).strip() or "User"
    
    user_data[user.id]['name'] = full_name
    user_data[user.id]['username'] = user.username or ""
    save_data()

# --- 4. ЛОГИКА АНТИВИРУСОВ ---

def sanitize_filename(filename):
    return re.sub(r'[^\w\._-]', '_', filename)

def calculate_sha256(file_path):
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

# --- LOCAL GUARD ---
async def scan_local_guard_file(file_path):
    try:
        ext = os.path.splitext(file_path)[1].lower()
        dangerous_exts = ['.exe', '.bat', '.cmd', '.vbs', '.ps1', '.scr', '.com', '.apk']
        suspicious_patterns = [b'powershell', b'cmd.exe', b'eval(', b'base64_decode', b'WScript.Shell']
        
        with open(file_path, 'rb') as f:
            head = f.read(4096)
            for pattern in suspicious_patterns:
                if pattern in head:
                    return "Local Guard: ⚠️ **Suspicious code detected!**"
        
        if ext in dangerous_exts:
            return f"Local Guard: ⚠️ **Caution:** Executable file ({ext})"
        return "Local Guard: 🟢 Clean"
    except: return "Local Guard: Error"

async def scan_local_guard_url(url):
    try:
        suspicious_words = ['login', 'signin', 'bank', 'secure', 'account', 'update', 'verify', 'wallet']
        if any(word in url.lower() for word in suspicious_words):
            return "Local Guard: ⚠️ **Suspicious URL pattern!** (Phishing check)"
        return "Local Guard: 🟢 Clean"
    except: return "Local Guard: Error"

# --- VIRUSTOTAL ---
async def scan_virustotal(content, is_file=False, status_callback=None):
    base_url = "https://www.virustotal.com/api/v3"
    headers = {"x-apikey": VT_API_KEY}
    try:
        if is_file:
            if status_callback: await status_callback("hashing")
            file_hash = await asyncio.to_thread(calculate_sha256, content)
            
            res = await asyncio.to_thread(requests.get, f"{base_url}/files/{file_hash}", headers=headers)
            if res.status_code == 200:
                stats = res.json()["data"]["attributes"]["last_analysis_stats"]
                if stats["malicious"] > 0: return f"VirusTotal (Database): 🔴 {stats['malicious']} threats found!"
                return "VirusTotal (Database): 🟢 Clean"
            
            if status_callback: await status_callback("uploading")
            with open(content, "rb") as f:
                files = {"file": (os.path.basename(content), f)}
                response = await asyncio.to_thread(requests.post, f"{base_url}/files", headers=headers, files=files, timeout=120)
        else:
            response = await asyncio.to_thread(requests.post, f"{base_url}/urls", headers=headers, data={"url": content}, timeout=15)
        
        if response.status_code != 200: return f"VirusTotal: Error {response.status_code}"
        analysis_id = response.json()["data"]["id"]
        
        if status_callback: await status_callback("analyzing")
        await asyncio.sleep(10)
        for _ in range(5):
            res = await asyncio.to_thread(requests.get, f"{base_url}/analyses/{analysis_id}", headers=headers, timeout=10)
            if res.status_code == 200:
                data = res.json()["data"]["attributes"]
                if data["status"] == "completed":
                    if data["stats"]["malicious"] > 0: return f"VirusTotal: 🔴 {data['stats']['malicious']} threats!"
                    return "VirusTotal: 🟢 Clean"
            await asyncio.sleep(5)
        return "VirusTotal: ⏳ Timeout (Queue full)"
    except Exception as e: return f"VirusTotal: Error ({str(e)})"

# --- URLSCAN ---
async def scan_urlscan(url):
    headers = {'API-Key': URLSCAN_API_KEY, 'Content-Type': 'application/json'}
    try:
        response = await asyncio.to_thread(requests.post, 'https://urlscan.io/api/v1/scan/', headers=headers, json={"url": url, "visibility": "private"}, timeout=15)
        if response.status_code != 200: return "URLScan: Error"
        result_url = response.json()['api']
        
        for _ in range(12): 
            await asyncio.sleep(5)
            res = await asyncio.to_thread(requests.get, result_url, timeout=10)
            if res.status_code == 200:
                verdicts = res.json().get('verdicts', {})
                if verdicts and verdicts.get('overall', {}).get('malicious'):
                    return "URLScan: 🔴 Malicious"
                return "URLScan: 🟢 Clean"
            if res.status_code == 404: continue 
        return "URLScan: ⏳ Timeout (Slow API)"
    except: return "URLScan: Error"

# --- METADEFENDER ---
async def scan_metadefender_file(file_path):
    headers = {'apikey': METADEFENDER_API_KEY}
    try:
        with open(file_path, 'rb') as f:
            response = await asyncio.to_thread(requests.post, "https://api.metadefender.com/v4/file", headers=headers, data=f, timeout=60)
        if response.status_code != 200: return "MetaDefender: Error (API Limit/Auth)"
        data_id = response.json()['data_id']
        await asyncio.sleep(5)
        for _ in range(10): 
            res = await asyncio.to_thread(requests.get, f"https://api.metadefender.com/v4/file/{data_id}", headers=headers, timeout=10)
            if res.status_code == 200:
                if res.json()['scan_results']['progress_percentage'] == 100:
                    if res.json()['scan_results']['scan_all_result_a'] != "No Threat Detected":
                        return f"MetaDefender: 🔴 Threat Detected"
                    return "MetaDefender: 🟢 Clean"
            await asyncio.sleep(3)
        return "MetaDefender: ⏳ Timeout"
    except: return "MetaDefender: Error"

# --- 5. ЛОГИКА БОТА ---

client = TelegramClient("bot_session", API_ID, API_HASH)

@client.on(events.NewMessage(pattern='/start'))
async def start(event):
    user = await event.get_sender()
    update_user_info(user) 
    
    if event.sender_id in user_data and user_data[event.sender_id].get('lang'):
        await show_main_menu(event)
    else:
        await show_lang_selection(event)

@client.on(events.NewMessage(pattern='/givepro'))
async def give_pro_handler(event):
    user_id = event.sender_id
    if user_id != ADMIN_ID: return
    try:
        target_id = int(event.message.text.split()[1])
        if target_id not in user_data:
            user_data[target_id] = {'lang': 'ru', 'is_pro': True, 'reg_date': datetime.now().strftime("%Y-%m-%d")}
        else:
            user_data[target_id]['is_pro'] = True
        save_data()
        await event.reply(f"✅ Pro status given to user `{target_id}`")
    except: await event.reply("❌ Usage: `/givepro USER_ID`")

async def show_lang_selection(event):
    user_id = event.sender_id
    buttons = [[KeyboardButtonCallback("Русский 🇷🇺", b"lang_ru")], [KeyboardButtonCallback("O'zbekcha 🇺🇿", b"lang_uz")]]
    await event.respond(get_text('welcome', user_id), buttons=buttons)

async def show_main_menu(event):
    user_id = event.sender_id
    btn_pro = KeyboardButton(get_text('btn_buy_pro', user_id))
    btn_about = KeyboardButton(get_text('btn_about', user_id))
    btn_support = KeyboardButton(get_text('btn_support', user_id))
    btn_lang = KeyboardButton(get_text('btn_lang', user_id))
    btn_profile = KeyboardButton(get_text('btn_profile', user_id))
    
    rows = []
    if not is_user_pro(user_id): rows.append(KeyboardButtonRow([btn_pro]))
    rows.append(KeyboardButtonRow([btn_about, btn_support]))
    rows.append(KeyboardButtonRow([btn_profile, btn_lang]))
    
    if user_id == ADMIN_ID:
        rows.append(KeyboardButtonRow([KeyboardButton(get_text('btn_admin', user_id))]))

    await event.respond(get_text('language_selected', user_id), buttons=ReplyKeyboardMarkup(rows=rows, resize=True))

# --- АДМИН ПАНЕЛЬ ---
@client.on(events.NewMessage(func=lambda e: e.text and (e.text == MESSAGES['ru']['btn_admin'] or e.text == MESSAGES['uz']['btn_admin'])))
async def admin_panel_handler(event):
    if event.sender_id != ADMIN_ID: return
    current_price = config_data.get("pro_price", 100)
    buttons = [
        [KeyboardButtonCallback("➕ Выдать Pro", b"admin_give_pro"), KeyboardButtonCallback("➖ Забрать Pro", b"admin_remove_pro")],
        [KeyboardButtonCallback(f"💰 Изменить цену ({current_price} ⭐️)", b"admin_set_price")],
        [KeyboardButtonCallback("📊 База данных", b"admin_db")]
    ]
    await event.respond("👑 **Админ-панель**\nВыберите действие:", buttons=buttons)

@client.on(events.CallbackQuery)
async def callback_handler(event):
    user_id = event.sender_id
    data = event.data.decode('utf-8')
    
    if data.startswith('lang_'):
        lang_code = data.split('_')[1]
        if user_id not in user_data: 
            user_data[user_id] = {'lang': lang_code, 'is_pro': False, 'reg_date': datetime.now().strftime("%Y-%m-%d")}
        else: 
            user_data[user_id]['lang'] = lang_code
        
        user = await event.get_sender()
        update_user_info(user)
        
        await event.delete()
        await show_main_menu(event)
    
    elif data == 'pay_100':
        price = config_data.get("pro_price", 100)
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendInvoice"
        payload = {"chat_id": user_id, "title": get_text('pro_title', user_id), "description": get_text('pro_desc', user_id), "payload": "pro_purchase_100", "provider_token": "", "currency": "XTR", "prices": [{"label": "Pro Access", "amount": price}]}
        await asyncio.to_thread(requests.post, url, json=payload)
    
    elif data == 'admin_give_pro':
        if user_id != ADMIN_ID: return
        admin_states[user_id] = 'waiting_for_id_give'
        await event.respond("✍️ Введите ID пользователя, которому нужно **ВЫДАТЬ** Pro:")

    elif data == 'admin_remove_pro':
        if user_id != ADMIN_ID: return
        admin_states[user_id] = 'waiting_for_id_remove'
        await event.respond("✍️ Введите ID пользователя, у которого нужно **ЗАБРАТЬ** Pro:")
    
    elif data == 'admin_set_price':
        if user_id != ADMIN_ID: return
        admin_states[user_id] = 'waiting_for_price'
        await event.respond("✍️ Введите новую цену для Pro (в звездах):")

    elif data == 'admin_db':
        if user_id != ADMIN_ID: return
        msg_lines = []
        total_users = len(user_data)
        pro_users = sum(1 for u in user_data.values() if u.get('is_pro'))
        
        for uid, info in user_data.items():
            is_pro = info.get('is_pro', False)
            status_icon = "💎" if is_pro else "👤"
            
            name = info.get('name', 'User')
            username = info.get('username', '')
            
            if username:
                user_display = f"[{name}](tg://user?id={uid}) (@{username})"
            else:
                user_display = f"[{name}](tg://user?id={uid})"
            
            line = f"{status_icon} {user_display} | `{uid}`"
            msg_lines.append(line)
        
        header = f"📊 **Статистика**\n👥 Всего: {total_users} | 💎 Pro: {pro_users}\n\n"
        full_text = header + "\n".join(msg_lines)
        
        if len(full_text) > 4000:
            for x in range(0, len(full_text), 4000):
                await event.respond(full_text[x:x+4000])
        else:
            await event.respond(full_text)

# Обработка ввода для админа
@client.on(events.NewMessage(func=lambda e: e.sender_id == ADMIN_ID and admin_states.get(e.sender_id)))
async def admin_input_handler(event):
    state = admin_states.get(event.sender_id)
    
    if state == 'waiting_for_id_give':
        try:
            target_id = int(event.text)
            if target_id not in user_data:
                user_data[target_id] = {'lang': 'ru', 'is_pro': True, 'reg_date': datetime.now().strftime("%Y-%m-%d")}
            else:
                user_data[target_id]['is_pro'] = True
            save_data()
            await event.reply(f"✅ Pro статус **ВЫДАН** пользователю `{target_id}`")
            try: await client.send_message(target_id, "🎉 **Вам выдан Pro-статус администратором!**")
            except: pass
        except ValueError:
            await event.reply("❌ Некорректный ID.")
        finally:
            admin_states[event.sender_id] = None

    elif state == 'waiting_for_id_remove':
        try:
            target_id = int(event.text)
            if target_id in user_data:
                user_data[target_id]['is_pro'] = False
                save_data()
                await event.reply(f"➖ Pro статус **ЗАБРАН** у пользователя `{target_id}`")
                try: await client.send_message(target_id, "📉 **Ваш Pro-статус был отключен администратором.**")
                except: pass
            else:
                await event.reply("❌ Пользователь не найден в базе.")
        except ValueError:
            await event.reply("❌ Некорректный ID.")
        finally:
            admin_states[event.sender_id] = None

    elif state == 'waiting_for_price':
        try:
            new_price = int(event.text)
            if new_price < 1: raise ValueError
            config_data["pro_price"] = new_price
            save_config()
            await event.reply(f"✅ Новая цена Pro установлена: **{new_price} ⭐️**")
        except ValueError:
            await event.reply("❌ Некорректная цена. Введите число больше 0.")
        finally:
            admin_states[event.sender_id] = None

@client.on(events.NewMessage(func=lambda e: e.text and (e.text == MESSAGES['ru']['btn_about'] or e.text == MESSAGES['uz']['btn_about'])))
async def about_handler(event):
    user_id = event.sender_id
    text = get_text('about_text', user_id)
    if os.path.exists("img.png"): await event.respond(text, file="img.png")
    else: await event.respond(text)

@client.on(events.NewMessage(func=lambda e: e.text and (e.text == MESSAGES['ru']['btn_support'] or e.text == MESSAGES['uz']['btn_support'])))
async def support_handler(event): await event.respond(get_text('support_text', event.sender_id))

@client.on(events.NewMessage(func=lambda e: e.text and (e.text == MESSAGES['ru']['btn_lang'] or e.text == MESSAGES['uz']['btn_lang'])))
async def lang_handler(event): await show_lang_selection(event)

@client.on(events.NewMessage(func=lambda e: e.text and (e.text == MESSAGES['ru']['btn_profile'] or e.text == MESSAGES['uz']['btn_profile'])))
async def profile_handler(event):
    user_id = event.sender_id
    status = "Pro 💎" if is_user_pro(user_id) else "Free"
    reg_date = user_data.get(user_id, {}).get('reg_date', 'N/A')
    lang = user_data.get(user_id, {}).get('lang', 'ru').upper()
    await event.respond(get_text('profile_text', user_id).format(user_id, status, reg_date, lang))

@client.on(events.NewMessage(func=lambda e: e.text and (e.text == MESSAGES['ru']['btn_buy_pro'] or e.text == MESSAGES['uz']['btn_buy_pro'])))
async def pro_ad_handler(event):
    user_id = event.sender_id
    if is_user_pro(user_id): await event.respond(get_text('pro_already', user_id)); return
    
    price = config_data.get("pro_price", 100)
    ad_text = get_text('ad_text', user_id).format(price)
    btn_text = get_text('btn_pay', user_id).format(price)
    
    await event.respond(ad_text, buttons=[[Button.inline(btn_text, data=b'pay_100')]])

@client.on(events.Raw)
async def raw_handler(event):
    if isinstance(event, types.UpdateBotPrecheckoutQuery): await client(types.functions.messages.SetBotPrecheckoutResultsRequest(query_id=event.query_id, success=True, error=None))

@client.on(events.NewMessage(func=lambda e: e.message.action and isinstance(e.message.action, types.MessageActionPaymentSentMe)))
async def successful_payment_handler(event):
    user_id = event.sender_id
    user_data[user_id]['is_pro'] = True
    save_data()
    await event.respond(get_text('pro_thanks', user_id))
    await show_main_menu(event)

@client.on(events.NewMessage(incoming=True, func=lambda e: not e.text or (e.text and not e.text.startswith('/'))))
async def scan_handler(event):
    user_id = event.sender_id
    if user_id == ADMIN_ID and admin_states.get(user_id): return 

    user = await event.get_sender()
    update_user_info(user)

    msg_text = event.text or ""
    menu_texts = [MESSAGES['ru']['btn_about'], MESSAGES['uz']['btn_about'], MESSAGES['ru']['btn_support'], MESSAGES['uz']['btn_support'], MESSAGES['ru']['btn_buy_pro'], MESSAGES['uz']['btn_buy_pro'], MESSAGES['ru']['btn_lang'], MESSAGES['uz']['btn_lang'], MESSAGES['ru']['btn_profile'], MESSAGES['uz']['btn_profile'], MESSAGES['ru']['btn_admin'], MESSAGES['uz']['btn_admin']]
    if msg_text in menu_texts: return
    if user_id not in user_data: await start(event); return
    if event.message.action: return

    is_file = event.message.file is not None
    urls = re.findall(r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+', msg_text)
    if not is_file and not urls: return

    msg = await event.reply(get_text('scan_started', user_id))
    is_pro = is_user_pro(user_id)
    results = []

    if is_file:
        if event.message.file.size > MAX_FILE_SIZE: await msg.edit(get_text('file_too_big', user_id)); return
        safe_name = sanitize_filename(event.message.file.name or 'file')
        file_name = f"{TEMP_DIR}/{user_id}_{int(time.time())}_{safe_name}"
        
        last_edit_time = 0
        async def progress_callback(current, total):
            nonlocal last_edit_time
            now = time.time()
            if now - last_edit_time > 2:
                try: await msg.edit(get_text('downloading', user_id).format(int(current * 100 / total))); last_edit_time = now
                except: pass

        try:
            await event.download_media(file=file_name, progress_callback=progress_callback)
            if not os.path.exists(file_name): raise Exception("File not found")
            
            async def update_status(status_key):
                try: await msg.edit(get_text(status_key, user_id))
                except: pass

            tasks = [scan_local_guard_file(file_name), scan_virustotal(file_name, is_file=True, status_callback=update_status)]
            if is_pro: tasks.append(scan_metadefender_file(file_name))
            
            try: results = await asyncio.wait_for(asyncio.gather(*tasks), timeout=120)
            except asyncio.TimeoutError: results = ["⚠️ **Timeout:** Scan took too long."]
        
        except Exception as e:
            await msg.edit(f"❌ Error: {str(e)}")
            return
        finally:
            if os.path.exists(file_name): os.remove(file_name)

    elif urls:
        url = urls[0]
        await msg.edit(get_text('analyzing', user_id))
        tasks = [scan_local_guard_url(url), scan_virustotal(url)]
        if is_pro: tasks.append(scan_urlscan(url))
        
        try: results = await asyncio.wait_for(asyncio.gather(*tasks), timeout=60)
        except asyncio.TimeoutError: results = ["⚠️ **Timeout:** Scan took too long."]

    report = []
    is_danger = False
    for res in results:
        if "🔴" in res or ("⚠️" in res and "Suspicious" in res):
            is_danger = True
            break
    
    for res in results:
        if is_danger and ("Error" in res or "Timeout" in res): continue
        report.append(f"• {res}")
    
    header = get_text('report_danger', user_id) if is_danger else get_text('report_safe', user_id)
    warning = get_text('danger_warning', user_id) if is_danger else ""
    footer = "" if is_pro else "\n\n🔒 *Хотите больше проверок? Купите Pro!*"
    
    await msg.edit(f"{header}\n\n" + "\n".join(report) + warning + footer)

async def main():
    load_data()
    await client.start(bot_token=BOT_TOKEN)
    print("🤖 Бот запущен...")
    await client.run_until_disconnected()

if __name__ == "__main__":
    asyncio.run(main())
