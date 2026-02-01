import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from database import Database
from outline import OutlineVPN
from handlers import router
import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize bot and dispatcher
bot = Bot(
    token=config.BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

# Initialize database and outline
db = Database()
outline = OutlineVPN(config.OUTLINE_API_URL, config.OUTLINE_CERT_SHA256)


async def on_startup():
    """Execute on startup"""
    logger.info("Starting Quazar VPN Bot...")
    await db.init_db()
    logger.info("Database initialized")

    # Test Outline connection
    server_info = await outline.get_server_info()
    if server_info:
        logger.info(f"Connected to Outline server: {server_info.get('name', 'Unknown')}")
    else:
        logger.warning("Could not connect to Outline server - check configuration")


async def on_shutdown():
    """Execute on shutdown"""
    logger.info("Shutting down Quazar VPN Bot...")
    await bot.session.close()


async def main():
    """Main bot execution"""
    # Register router
    dp.include_router(router)

    # Pass dependencies to handlers
    dp["db"] = db
    dp["outline"] = outline

    # Middleware to inject dependencies
    @dp.update.outer_middleware()
    async def inject_deps(handler, event, data):
        data["db"] = db
        data["outline"] = outline
        return await handler(event, data)

    # Startup actions
    await on_startup()

    try:
        # Start polling
        logger.info("Bot started successfully!")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await on_shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
