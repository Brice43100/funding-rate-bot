"""
Precise indentation fix for arbitrage_engine.py
Based on actual file structure observed
"""

with open('src/arbitrage_engine.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Define exact indentation for each line
indent_map = {
    226: 12,  # max_retries = 3
    227: 12,  # retry_delay = 1.0
    228: 12,  # order_success = False
    229: 12,  # for attempt in range(max_retries):
    230: 16,  #     try:
    231: 20,  #         # Uncomment...
    232: 20,  #         # order_result...
    233: 20,  #         # if order_result...
    234: 20,  #         #     order_success...
    235: 20,  #         #     break
    236: 20,  #         
    237: 20,  #         # Simulated success
    238: 20,  #         print(...)
    239: 20,  #         order_success = True
    240: 20,  #         break
    241: 20,  #         
    242: 16,  #     except Exception as api_error:
    243: 20,  #         print(...)
    244: 20,  #         if attempt < max_retries - 1:
    245: 24,  #             await asyncio.sleep(retry_delay)
    246: 24,  #             retry_delay *= 2
    247: 20,  #         else:
    248: 24,  #             return
    249: 12,  # if not order_success:
    250: 16,  #     return
    251: 12,  # # Only add position if order succeeded
    252: 12,  # position = self.position_manager.add_position(...)
}

fixed_lines = []
for i, line in enumerate(lines):
    line_num = i + 1
    
    if line_num in indent_map:
        stripped = line.lstrip()
        if stripped:  # Not empty line
            indent = indent_map[line_num]
            fixed_lines.append(' ' * indent + stripped)
        else:
            fixed_lines.append(line)
    else:
        fixed_lines.append(line)

# Write back
with open('src/arbitrage_engine.py', 'w', encoding='utf-8') as f:
    f.writelines(fixed_lines)

print("Precise indentation fix applied!")
