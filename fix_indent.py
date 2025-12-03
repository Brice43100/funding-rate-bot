"""
Fix indentation in arbitrage_engine.py
The retry logic block needs to be indented to be inside the try block
"""

with open('src/arbitrage_engine.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Lines 226-252 need to be indented by 12 spaces (inside the outer try block)
# Current indentation is 0-4, should be 12-16

fixed_lines = []
for i, line in enumerate(lines):
    line_num = i + 1
    
    # Fix lines 226-252 (0-indexed: 225-251)
    if 226 <= line_num <= 252:
        # Count current leading spaces
        stripped = line.lstrip()
        if stripped:  # Not empty line
            current_indent = len(line) - len(stripped)
            # Add 12 spaces to current indent
            if line_num in [226, 227, 228, 229, 249, 250, 251, 252]:
                # These should have 12 spaces base
                fixed_lines.append(' ' * 12 + stripped)
            elif line_num in [230, 242]:
                # try/except keywords should have 16 spaces
                fixed_lines.append(' ' * 16 + stripped)
            else:
                # Content inside try/except should have 20 spaces
                fixed_lines.append(' ' * 20 + stripped)
        else:
            fixed_lines.append(line)
    else:
        fixed_lines.append(line)

# Write back
with open('src/arbitrage_engine.py', 'w', encoding='utf-8') as f:
    f.writelines(fixed_lines)

print("Indentation fixed!")
