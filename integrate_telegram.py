"""
Carefully integrate Telegram notifications into arbitrage_engine.py
"""
import re

# Read the file
with open('src/arbitrage_engine.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Integration 1: After position opened (in _execute_trade method)
# Find: self.trades_executed += 1
# Add notification after the if/else block that follows

pattern1 = r'(self\.trades_executed \+= 1\s+if leverage > 1:.*?else:\s+print\(f"\[OK\] Trade executed.*?"\)\s+)'
replacement1 = r'''\1
        # Send Telegram notification
        if config.NOTIFY_ON_OPEN:
            await self.telegram.send_position_opened(
                pair=pair, side=side, entry_price=price,
                size=leveraged_size, leverage=leverage,
                funding_rate=funding_rate
            )
        
'''

content = re.sub(pattern1, replacement1, content, flags=re.DOTALL)

# Integration 2: After position closed (in _close_position method)  
# Find the print statement for position closed
# Add notification before the except block

pattern2 = r'(print\(f"\[OK\] Position closed\. P&L: \$\{pnl:,\.2f\}"\)\s+)'
replacement2 = r'''\1
            # Send Telegram notification
            if config.NOTIFY_ON_CLOSE:
                await self.telegram.send_position_closed(
                    pair=pair, side=position.side,
                    entry_price=position.entry_price,
                    exit_price=current_price, size=position.size,
                    pnl=pnl, pnl_pct=pnl_pct, reason=reason,
                    holding_hours=position.get_holding_time() / 3600,
                    funding_collected=position.funding_collected
                )
            
'''

content = re.sub(pattern2, replacement2, content)

# Integration 3: Liquidation warning
pattern3 = r'(print\(f"\[AUTO-CLOSE\] \{pair\}: \{reason_liq\}"\)\s+)'
replacement3 = r'''\1
            # Send Telegram liquidation warning
            if config.NOTIFY_ON_LIQUIDATION_RISK:
                await self.telegram.send_liquidation_warning(
                    pair=pair, current_price=position.current_price,
                    liquidation_price=position.get_liquidation_price(),
                    distance_pct=position.get_liquidation_distance_pct(),
                    leverage=position.leverage
                )
            
'''

content = re.sub(pattern3, replacement3, content)

# Write back
with open('src/arbitrage_engine.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Telegram notifications integrated successfully!")
