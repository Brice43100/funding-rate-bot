"""
Demonstration of Telegram notifications with simulated trading events
"""
import asyncio
import sys
sys.path.insert(0, 'src')

from telegram_notifier import TelegramNotifier
from config import config

async def demo():
    print("=" * 60)
    print("TELEGRAM NOTIFICATIONS DEMO")
    print("=" * 60)
    print()
    
    tg = TelegramNotifier(
        bot_token=config.TELEGRAM_BOT_TOKEN,
        chat_id=config.TELEGRAM_CHAT_ID,
        enabled=True
    )
    
    print("[1/5] Sending position opened notification...")
    await tg.send_position_opened(
        pair='BTC',
        side='LONG',
        entry_price=95000.00,
        size=765.00,
        leverage=3,
        funding_rate=0.00015
    )
    await asyncio.sleep(2)
    
    print("[2/5] Sending position closed notification...")
    await tg.send_position_closed(
        pair='BTC',
        side='LONG',
        entry_price=95000.00,
        exit_price=95500.00,
        size=765.00,
        pnl=15.87,
        pnl_pct=2.07,
        reason='Profit target reached',
        holding_hours=2.5,
        funding_collected=2.30
    )
    await asyncio.sleep(2)
    
    print("[3/5] Sending liquidation warning...")
    await tg.send_liquidation_warning(
        pair='ETH',
        current_price=3450.00,
        liquidation_price=3400.00,
        distance_pct=1.4,
        leverage=3
    )
    await asyncio.sleep(2)
    
    print("[4/5] Sending auto-close alert...")
    await tg.send_auto_close_alert(
        pair='SOL',
        reason='Funding rate below threshold'
    )
    await asyncio.sleep(2)
    
    print("[5/5] Sending daily summary...")
    await tg.send_daily_summary(
        total_pnl=45.50,
        positions_opened=5,
        positions_closed=3,
        funding_collected=12.30
    )
    
    print()
    print("=" * 60)
    print("DEMO COMPLETE!")
    print("Check your Telegram - you should have received 5 messages")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(demo())
