import re

# Read the file
with open('src/arbitrage_engine.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and fix the problematic section around line 320-340
fixed_lines = []
in_close_position = False
skip_next = False

for i, line in enumerate(lines):
    if skip_next:
        skip_next = False
        continue
        
    # Detect the _close_position method
    if 'async def _close_position' in line:
        in_close_position = True
    
    # Fix the notification section
    if in_close_position and 'Send Telegram notification' in line:
        # Ensure proper indentation (12 spaces for inside try block)
        fixed_lines.append('            # Send Telegram notification\n')
        continue
    
    if in_close_position and 'if config.NOTIFY_ON_CLOSE:' in line:
        fixed_lines.append('            if config.NOTIFY_ON_CLOSE:\n')
        continue
    
    if in_close_position and 'await self.telegram.send_position_closed(' in line:
        # Ensure proper indentation (16 spaces for inside if block)
        fixed_lines.append('                await self.telegram.send_position_closed(\n')
        continue
    
    # For lines inside the send_position_closed call
    if in_close_position and i > 0 and 'await self.telegram.send_position_closed(' in lines[i-1]:
        # Check if this is a parameter line
        if 'pair=' in line or 'side=' in line or 'entry_price=' in line or 'exit_price=' in line or 'size=' in line or 'pnl=' in line or 'reason=' in line or 'holding_hours=' in line or 'funding_collected=' in line:
            fixed_lines.append('                    ' + line.strip() + '\n')
            continue
        elif ')' in line and line.strip() == ')':
            fixed_lines.append('                )\n')
            in_close_position = False
            continue
    
    # Keep other lines as is
    fixed_lines.append(line)

# Write back
with open('src/arbitrage_engine.py', 'w', encoding='utf-8') as f:
    f.writelines(fixed_lines)

print(f"Fixed {len(fixed_lines)} lines")
