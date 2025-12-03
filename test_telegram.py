"""Test Telegram connection"""
import asyncio
import sys
sys.path.insert(0, 'src')

from telegram_notifier import TelegramNotifier
from config import config

async def test():
    print("Testing Telegram connection...")
    print(f"Bot Token: {config.TELEGRAM_BOT_TOKEN[:20]}...")
    print(f"Chat ID: {config.TELEGRAM_CHAT_ID}")
    print(f"Enabled: {config.TELEGRAM_ENABLED}")
    print()
    
    notifier = TelegramNotifier(
        bot_token=config.TELEGRAM_BOT_TOKEN,
        chat_id=config.TELEGRAM_CHAT_ID,
        enabled=config.TELEGRAM_ENABLED
    )
    
    result = await notifier.test_connection()
    
    if result:
        print("[SUCCESS] Check your Telegram for the test message!")
    else:
        print("[FAILED] Check your bot token and chat ID.")
    
    return result

if __name__ == "__main__":
    asyncio.run(test())
