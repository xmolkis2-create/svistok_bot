import os, asyncio
from aiogram import Bot, Dispatcher, types, F
from yt_dlp import YoutubeDL

# Берем токен из настроек сервера
TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(F.text.contains("tiktok.com") | F.text.contains("twitch.tv"))
async def download_video(message: types.Message):
    url = message.text
    # Ищем саму ссылку в тексте сообщения
    link = next((w for w in url.split() if "tiktok.com" in w or "twitch.tv" in w), None)
    
    if not link:
        return

    status_msg = await message.reply("⏳ Начинаю загрузку видео...")
    
    ydl_opts = {
        'format': 'best',
        'outtmpl': 'video.mp4',
        'quiet': True,
        'no_warnings': True,
    }

    try:
        # Запускаем скачивание
        await asyncio.to_thread(lambda: YoutubeDL(ydl_opts).download([link]))
        
        video = types.FSInputFile("video.mp4")
        
        # Твой текст: @ник_юзера отправил TikTok/Clip
        caption_text = f"@{message.from_user.username} отправил [TikTok/Clip]({link})"
        
        await message.reply_video(video, caption=caption_text, parse_mode="Markdown")
        await status_msg.delete()
        
        # Удаляем файл с сервера после отправки
        if os.path.exists("video.mp4"):
            os.remove("video.mp4")
    except Exception as e:
        await status_msg.edit_text(f"❌ Не удалось скачать видео.")
        print(f"Error: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
