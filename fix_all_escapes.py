import os
import re

# Files to fix
files = [
    'backend/apps/ai/generators.py',
    'backend/apps/ai/views.py',
    'backend/apps/ai/serializers.py',
    'backend/apps/ai/tasks.py'
]

for file in files:
    filepath = file
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Fix escaped quotes at end of f-strings and regular strings
        # Pattern: \", → ",
        original = content
        content = content.replace('\\",', '",')
        content = content.replace('\\")', '")') 
        content = content.replace('\\"', '"')
        
        if content != original:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Fixed {filepath}")
        else:
            print(f"⏭️  No changes needed in {filepath}")
    else:
        print(f"❌ File not found: {filepath}")

print("🎉 All files processed!")
