from telethon import TelegramClient, events, Button
from PIL import Image
import pytesseract
import asyncio
import random
import re
import os

# اطلاعات ورود
api_id = 32102132  # ← جایگزین کن
api_hash = 'b4838ca023dba3afe0b4787b7e2329ab'  # ← جایگزین کن
phone = '+12708454185'  # ← جایگزین کن
group_id = -3434688453  # ← آیدی عددی گروه

client = TelegramClient('session', api_id, api_hash)

# پیام‌های انقلابی
random_messages = ['یا حسین', 'یا علی', 'مرگ بر امریکا']

# قالب‌های پاسخ طبیعی
reply_templates = [
    "{}",
    "{},
    "{}",
    "{},
    "{}",
    "{}",
    "{}"
]

# تابع OCR و حل معادله
def solve_captcha(image_path):
    img = Image.open(image_path)
    text = pytesseract.image_to_string(img, config='--psm 7 digits')
    text = text.strip().replace('×', '*').replace('x', '*')
    match = re.findall(r'\d+\s*[\+\-\*]\s*\d+|\d{4}', text)
    if not match:
        return None
    expr = match[0]
    try:
        return str(eval(expr))
    except:
        return None

# مانیتور پیام‌های گروه
@client.on(events.NewMessage(chats=group_id))
async def handler(event):
    if event.photo:
        path = await event.download_media()
        answer = solve_captcha(path)
        if not answer:
            return

        await asyncio.sleep(random.randint(9, 22))  # تأخیر طبیعی

        # اگر دکمه داشت
        if event.reply_markup and isinstance(event.reply_markup.rows[0].buttons[0], Button):
            for row in event.reply_markup.rows:
                for btn in row.buttons:
                    if btn.text.strip() == answer:
                        await event.click(text=btn.text)
                        await event.respond("زدمش، ببینیم چی میشه 😅")
                        await event.forward_to('me')
                        return

        # اگر معادله بود → ریپلای کن
        reply_text = random.choice(reply_templates).format(answer)
        await event.reply(reply_text)
        await event.forward_to('me')

# ارسال پیام‌های انقلابی
async def spam_loop():
    await client.start(phone=phone)
    while True:
        await asyncio.sleep(random.randint(180, 300))  # 3 تا 5 دقیقه
        msg = random.choice(random_messages)
        sent = await client.send_message(group_id, msg)

        # منتظر پاسخ بات بمون و ذخیره کن
        @client.on(events.NewMessage(chats=group_id))
        async def catch_bot_response(resp):
            if resp.sender and 'admin' in str(resp.sender.username or '').lower():
                await asyncio.sleep(2)
                await resp.forward_to('me')

# اجرای همزمان
async def main():
    await client.start(phone=phone)
    await asyncio.gather(client.run_until_disconnected(), spam_loop())

client.loop.run_until_complete(main())