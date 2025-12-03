"""
Script to remove emojis from Python source files for Windows compatibility.
"""

import os
import re

# Emoji replacements
EMOJI_REPLACEMENTS = {
    '🚀': '[START]',
    '✅': '[OK]',
    '❌': '[ERROR]',
    '⚠️': '[WARNING]',
    '💡': '[OPPORTUNITY]',
    '💰': '[PROFIT]',
    '📊': '[STATS]',
    '🎮': '[SIMULATION]',
    '🌐': '[API]',
    '🛑': '[STOP]',
    '📝': '[LOG]',
    '📈': '[CHART]',
    '🔴': '[LIVE]',
    '🧪': '[TEST]',
    '📍': '[POSITION]',
    '📜': '[HISTORY]',
    '🎯': '[TARGET]',
    '🤖': '[BOT]',
}

def remove_emojis_from_file(filepath):
    """Remove emojis from a Python file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Replace each emoji
        for emoji, replacement in EMOJI_REPLACEMENTS.items():
            content = content.replace(emoji, replacement)
        
        # Only write if changes were made
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Updated: {filepath}")
            return True
        return False
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return False

def main():
    """Remove emojis from all Python files in src directory."""
    src_dir = os.path.join(os.path.dirname(__file__), '..', 'src')
    
    print("Removing emojis from Python files...")
    print("=" * 60)
    
    updated_count = 0
    for filename in os.listdir(src_dir):
        if filename.endswith('.py'):
            filepath = os.path.join(src_dir, filename)
            if remove_emojis_from_file(filepath):
                updated_count += 1
    
    print("=" * 60)
    print(f"Updated {updated_count} files")
    print("Bot is now ready to run!")

if __name__ == '__main__':
    main()
