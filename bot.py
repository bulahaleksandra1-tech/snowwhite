import telebot
import time
import threading
import datetime
import google.generativeai as genai
import os

TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')

bot = telebot.TeleBot(TELEGRAM_TOKEN)
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction="Ты — строгий, но заботливый наставник. Твоя цель — мягко мотивировать пользователя учиться, без токсичности. Отвечай коротко, с юмором, но по делу."
)

user_id = None

def ask_ai(prompt):
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Ошибка API: {e}")
        return "Давай, 5 минут учебы, и я отстану!"

def hourly_nudge():
    global user_id
    while True:
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        now_msk = now_utc + datetime.timedelta(hours=3)
        
        # Проверяем время по Москве (с 16:00 до 22:00)
        if 16 <= now_msk.hour <= 22 and user_id:
            prompt = "Задай мне вопрос, учусь ли я, и мягко подтолкни начать. Будь креативным. Не повторяйся."
            message = ask_ai(prompt)
            try:
                bot.send_message(user_id, message)
            except:
                pass
        time.sleep(3600)

@bot.message_handler(commands=['start'])
def start(message):
    global user_id
    user_id = message.chat.id
    bot.reply_to(message, "Привет! Я твой мотиватор. Буду писать тебе с 16:00 до 22:00 по Москве. Погнали!")
    
    thread = threading.Thread(target=hourly_nudge)
    thread.daemon = True
    thread.start()

@bot.message_handler(func=lambda message: True)
def handle_reply(message):
    prompt = f"Пользователь ответил: '{message.text}'. Сгенерируй поддерживающий ответ в стиле gentle nudging. Если отлынивает — предложи начать с 2 минут. Если учится — похвали."
    ai_response = ask_ai(prompt)
    bot.reply_to(message, ai_response)

print("Бот запущен...")
bot.infinity_polling()
