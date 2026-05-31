import telebot
from telebot import types
import requests
import random
import time

# Твой токен
TOKEN = '8932397702:AAFUOGZpBMh2HQ6BvmmNsPIUCzzQYiNHEfs'
bot = telebot.TeleBot(TOKEN)

# Настройки генератора случайных ников
RANDOM_LENGTH = 5  # Длина случайного ника
CHARS = "abcdefghijklmnopqrstuvwxyz0123456789"

# Функция проверки юзернейма в Telegram
def check_username(username):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        url = f"https://t.me/{username}"
        response = requests.get(url, headers=headers, timeout=5)
        if "if you have Telegram" in response.text:
            return True
    except:
        pass
    return False

# Функция для создания и отправки нижней клавиатуры
def send_main_keyboard(chat_id, text_message):
    # resize_keyboard=True делает кнопки аккуратными по размеру, а не огромными
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    btn_random = types.KeyboardButton("🎲 Проверить 1 случайный ник")
    btn_words = types.KeyboardButton("📖 Искать по словарю (words.txt)")
    markup.add(btn_random, btn_words)
    bot.send_message(chat_id, text_message, reply_markup=markup)

# Команда /start или /menu
@bot.message_handler(commands=['start', 'menu'])
def start_command(message):
    send_main_keyboard(
        message.chat.id, 
        f"Привет! Я бот для поиска свободных юзернеймов.\n\nКнопки управления появились внизу экрана вместо твоей клавиатуры. Выбери режим:"
    )

# Обработчик текстовых сообщений с нижней клавиатуры
@bot.message_handler(content_types=['text'])
def handle_text_buttons(message):
    # РЕЖИМ 1: СЛУЧАЙНЫЙ НИК
    if message.text == "🎲 Проверить 1 случайный ник":
        username = "".join(random.choice(CHARS) for _ in range(RANDOM_LENGTH))
        bot.send_message(message.chat.id, f"Генерирую случайный ник из {RANDOM_LENGTH} символов...")
        
        if check_username(username):
            bot.send_message(message.chat.id, f"✅ Свободен: @{username}")
        else:
            bot.send_message(message.chat.id, f"❌ Занят: @{username}")

    # РЕЖИМ 2: ПОИСК ПО СЛОВАРЮ
    elif message.text == "📖 Искать по словарю (words.txt)":
        bot.send_message(message.chat.id, "🚀 Начинаю автоматическую проверку слов из файла words.txt...\n(Буду присылать в чат только свободные варианты)")
        
        try:
            with open('words.txt', 'r', encoding='utf-8') as f:
                for line in f:
                    word = line.strip().lower()
                    
                    # Telegram разрешает публичные ники только от 5 символов
                    if len(word) >= 5:
                        if check_username(word):
                            bot.send_message(message.chat.id, f"✅ Найдено свободное слово: @{word}")
                        
                        # Пауза 3 секунды для защиты от блокировок
                        time.sleep(3.0)
            
            bot.send_message(message.chat.id, "🏁 Проверка всех слов из файла завершена!")
            
        except FileNotFoundError:
            bot.send_message(
                message.chat.id, 
                "❌ Ошибка: файл `words.txt` не найден на GitHub!\n\nПожалуйста, убедись, что создал файл с именем `words.txt` в той же папке, где лежит `bot.py`."
            )
    
    # Если пользователь просто написал что-то от себя, возвращаем клавиатуру
    else:
        send_main_keyboard(message.chat.id, "Используй кнопки на клавиатуре ниже для управления ботом:")

# --- БРОНЕБОЙНАЯ ЗАЩИТА ОТ ОШИБКИ 409 ---
try:
    bot.remove_webhook()
    time.sleep(1)
except:
    pass

print("Бот успешно запущен в облаке с нижней клавиатурой!")
bot.polling(none_stop=True, interval=0, timeout=20)

