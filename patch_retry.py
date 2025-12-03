"""
Patch script to add retry logic to _execute_trade in arbitrage_engine.py
This prevents orphan positions when API calls fail.
"""

import re

# Read the file
with open('src/arbitrage_engine.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the _execute_trade method's order placement section
old_pattern = r'''        # In testnet mode, we simulate the order
        # In production, uncomment the actual order placement
        # order_result = await self\.client\.place_order\(
        #     symbol=pair,
        #     is_buy=\(side == 'LONG'\),
        #     size=leveraged_size / price,  # Convert USD to contracts
        #     price=None,  # Market order
        #     leverage=leverage
        # \)
        
        # For now, simulate successful order
        print\(f"\[LOG\] Simulating \{side\} order for \{pair\} with \{leverage\}x leverage"\)
        
        # Add position to position manager with leverage
        position = self\.position_manager\.add_position\(
            pair=pair,
            side=side,
            entry_price=price,
            size=leveraged_size,
            funding_rate=funding_rate,
            leverage=leverage
        \)'''

new_code = '''        # Place order with retry logic
        max_retries = 3
        retry_delay = 1.0
        order_success = False
        
        for attempt in range(max_retries):
            try:
                # In testnet mode, we simulate the order
                # In production, uncomment the actual order placement
                # order_result = await self.client.place_order(
                #     symbol=pair,
                #     is_buy=(side == 'LONG'),
                #     size=leveraged_size / price,  # Convert USD to contracts
                #     price=None,  # Market order
                #     leverage=leverage
                # )
                
                # For now, simulate successful order
                print(f"[LOG] Simulating {side} order for {pair} with {leverage}x leverage")
                order_success = True  # Simulated success
                
                # In production, check order_result here:
                # if order_result and order_result.get('status') == 'ok':
                #     order_success = True
                
                break  # Success, exit retry loop
                
            except Exception as api_error:
                print(f"[WARNING] Order attempt {attempt + 1}/{max_retries} failed: {api_error}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                else:
                    print(f"[ERROR] All order attempts failed for {pair}")
                    return  # Exit without adding position
        
        if not order_success:
            print(f"[ERROR] Order failed for {pair}, position not created")
            return
        
        # Only add position if order succeeded
        position = self.position_manager.add_position(
            pair=pair,
            side=side,
            entry_price=price,
            size=leveraged_size,
            funding_rate=funding_rate,
            leverage=leverage
        )'''

# Apply the replacement
content_new = re.sub(old_pattern, new_code, content, flags=re.MULTILINE)

if content_new == content:
    print("ERROR: Pattern not found, no changes made")
else:
    # Write back
    with open('src/arbitrage_engine.py', 'w', encoding='utf-8') as f:
        f.write(content_new)
    print("SUCCESS: Retry logic added to _execute_trade")
