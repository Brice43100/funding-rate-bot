"""
Telegram Notifier - Send real-time notifications to Telegram.
"""

import aiohttp
import asyncio
from typing import Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Send notifications via Telegram bot."""
    
    def __init__(self, bot_token: str, chat_id: str, enabled: bool = True):
        """
        Initialize Telegram notifier.
        
        Args:
            bot_token: Telegram bot token from BotFather
            chat_id: Your Telegram chat/user ID
            enabled: Whether notifications are enabled
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.enabled = enabled
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        
        if self.enabled and (not bot_token or not chat_id):
            logger.warning("Telegram notifications enabled but credentials missing")
            self.enabled = False
    
    async def send_message(self, message: str, parse_mode: str = 'Markdown') -> bool:
        """
        Send a message to Telegram.
        
        Args:
            message: Message text to send
            parse_mode: 'Markdown' or 'HTML'
        
        Returns:
            True if sent successfully
        """
        if not self.enabled:
            return False
        
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': parse_mode
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload) as response:
                    if response.status == 200:
                        logger.debug(f"Telegram notification sent: {message[:50]}...")
                        return True
                    else:
                        error = await response.text()
                        logger.error(f"Telegram API error: {error}")
                        return False
                        
        except Exception as e:
            logger.error(f"Error sending Telegram notification: {e}")
            return False
    
    async def send_position_opened(self, pair: str, side: str, entry_price: float, 
                                   size: float, leverage: int, funding_rate: float):
        """Send notification when a position is opened."""
        leverage_text = f" ({leverage}x leverage)" if leverage > 1 else ""
        message = (
            f"🟢 *Position Opened*\n\n"
            f"Pair: *{pair}*\n"
            f"Side: *{side}*{leverage_text}\n"
            f"Entry: ${entry_price:,.2f}\n"
            f"Size: ${size:,.2f}\n"
            f"Funding Rate: {funding_rate*100:.4f}% ({funding_rate*365*100:.1f}% APR)\n"
            f"Time: {datetime.now().strftime('%H:%M:%S')}"
        )
        await self.send_message(message)
    
    async def send_position_closed(self, pair: str, side: str, entry_price: float,
                                   exit_price: float, size: float, pnl: float, 
                                   pnl_pct: float, reason: str, holding_hours: float,
                                   funding_collected: float):
        """Send notification when a position is closed."""
        pnl_emoji = "🟢" if pnl >= 0 else "🔴"
        result = "Profit" if pnl >= 0 else "Loss"
        
        message = (
            f"{pnl_emoji} *Position Closed*\n\n"
            f"Pair: *{pair}* ({side})\n"
            f"Entry: ${entry_price:,.2f}\n"
            f"Exit: ${exit_price:,.2f}\n"
            f"Size: ${size:,.2f}\n\n"
            f"*{result}: ${pnl:+,.2f} ({pnl_pct:+.2f}%)*\n"
            f"Funding Collected: ${funding_collected:,.2f}\n"
            f"Held: {holding_hours:.1f}h\n"
            f"Reason: _{reason}_\n"
            f"Time: {datetime.now().strftime('%H:%M:%S')}"
        )
        await self.send_message(message)
    
    async def send_liquidation_warning(self, pair: str, current_price: float,
                                      liquidation_price: float, distance_pct: float,
                                      leverage: int):
        """Send urgent warning for liquidation risk."""
        message = (
            f"⚠️ *LIQUIDATION RISK WARNING*\n\n"
            f"Pair: *{pair}*\n"
            f"Current: ${current_price:,.2f}\n"
            f"Liquidation: ${liquidation_price:,.2f}\n"
            f"Distance: *{distance_pct:.1f}%*\n"
            f"Leverage: {leverage}x\n\n"
            f"🚨 Position will be auto-closed soon!\n"
            f"Time: {datetime.now().strftime('%H:%M:%S')}"
        )
        await self.send_message(message)
    
    async def send_auto_close_alert(self, pair: str, reason: str):
        """Send notification when auto-close triggers."""
        message = (
            f"⏰ *Auto-Close Triggered*\n\n"
            f"Pair: *{pair}*\n"
            f"Reason: _{reason}_\n"
            f"Time: {datetime.now().strftime('%H:%M:%S')}"
        )
        await self.send_message(message)
    
    async def send_profit_target_reached(self, pair: str, profit: float, target_pct: float):
        """Send notification when profit target is reached."""
        message = (
            f"🎯 *Profit Target Reached!*\n\n"
            f"Pair: *{pair}*\n"
            f"Profit: ${profit:,.2f}\n"
            f"Target: {target_pct*100:.2f}%\n"
            f"Time: {datetime.now().strftime('%H:%M:%S')}"
        )
        await self.send_message(message)
    
    async def send_emergency_alert(self, message_text: str):
        """Send urgent emergency alert."""
        message = (
            f"🚨 *EMERGENCY ALERT*\n\n"
            f"{message_text}\n\n"
            f"Time: {datetime.now().strftime('%H:%M:%S')}"
        )
        await self.send_message(message)
    
    async def send_daily_summary(self, total_pnl: float, positions_opened: int,
                                 positions_closed: int, funding_collected: float):
        """Send daily performance summary."""
        emoji = "🟢" if total_pnl >= 0 else "🔴"
        message = (
            f"{emoji} *Daily Summary*\n\n"
            f"Total P&L: *${total_pnl:+,.2f}*\n"
            f"Funding Collected: ${funding_collected:,.2f}\n"
            f"Positions Opened: {positions_opened}\n"
            f"Positions Closed: {positions_closed}\n"
            f"Date: {datetime.now().strftime('%Y-%m-%d')}"
        )
        await self.send_message(message)
    
    async def test_connection(self) -> bool:
        """Test Telegram bot connection."""
        message = "✅ *Telegram Bot Connected!*\n\nFunding Rate Arbitrage Bot is ready."
        return await self.send_message(message)
