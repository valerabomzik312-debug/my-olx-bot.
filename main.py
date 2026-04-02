import asyncio
import requests
import random
import time
from bs4 import BeautifulSoup
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

# Твій токен
API_TOKEN = "8724900606:AAFie034KDBTUeYWjVbLdnXR5NVTjVFS2jk"
user_max_price = 0 

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

def get_olx_data(query, max_price=0):
    # Формуємо посилання
    url = f"https://www.olx.ua/uk/list/q-{query.replace(' ', '-')}/?search%5Bsort%5D=created_at%3Adesc"
    if max_price > 0:
        url += f"&search%5Bfilter_float_price%3Ato%5D={max_price}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "uk-UA,uk;q=0.9"
    }
    
    try:
        # Пауза для обходу блокувань
        time.sleep(random.uniform(1.0, 2.0))
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code != 200:
            return "❌ OLX обмежив доступ. Спробуйте пізніше."

        soup = BeautifulSoup(response.text, 'html.parser')
        cards = soup.find_all('div', attrs={'data-cy': 'l-card'})
        
        if not cards:
            return "🤷‍♂️ Нічого не знайдено."

        results = []
        for card in cards[:5]:
            title_tag = card.find('h6') or card.find('h3')
            title = title_tag.text.strip() if title_tag else "Товар"
            
            price_tag = card.find(attrs={'data-cy': 'ad-price'})
            price = price_tag.text.strip() if price_tag else "Ціна не вказана"
            
            link_tag = card.find('a')
            link = link_tag['href'] if link_tag else "#"
            if link.startswith('/'): link = "https://www.olx.ua" + link

            results.append(f"📦 *{title}*\n💰 {price}\n🔗 [Відкрити]({link})")
        
        return "\n\n".join(results)
    except Exception as e:
        return f"⚠ Помилка: {e}"

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("🤖 Бот запущений на сервері і працює 24/7!")

@dp.message(Command("addprice"))
async def cmd_addprice(message: types.Message):
    global user_max_price
    args = message.text.split()
    if len(args) > 1 and args[1].isdigit():
        user_max_price = int(args[1])
        await message.answer(f"✅ Фільтр: до {user_max_price} грн.")
    else:
        await message.answer("Приклад: `/addprice 1000`")

@dp.message()
async def handle_search(message: types.Message):
    await message.answer(f"🔎 Шукаю '{message.text}'...")
    data = get_olx_data(message.text, user_max_price)
    await message.answer(data, parse_mode="Markdown")

async def main():
    print("🚀 Бот стартує...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
  
