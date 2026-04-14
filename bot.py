import asyncio
import logging
import os
from aiohttp import web
from bot_instance import bot, dp
from handlers import router
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import scheduler
from database import init_db

logging.basicConfig(level=logging.INFO)

async def handle(request):
    return web.Response(text="Bot is running! Alive & Well.")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    logging.info(f"Dummy Web Server started on port {port} for cloud deployment")

async def main():
    # Initialize the database
    init_db()
    
    # Register the router
    dp.include_router(router)
    
    # Start the task scheduler
    sched = AsyncIOScheduler(timezone='Asia/Tashkent')
    # Schedule the daily test at 9:00 AM every day
    sched.add_job(scheduler.start_daily_test_for_users, 'cron', hour=9, minute=0)
    sched.start()
    
    # Cloud providers like Render require binding to a PORT
    await start_web_server()
    
    logging.info("Starting bot polling...")
    # Drop older updates to avoid spamming on start
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped!")
