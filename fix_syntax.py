#!/usr/bin/env python3
"""Fix f-string escaping issues in AI module files."""
import os

files_to_fix = [
    'backend/apps/ai/generators.py',
    'backend/apps/ai/views.py',
    'backend/apps/ai/serializers.py',
    'backend/apps/ai/tasks.py'
]

for filepath in files_to_fix:
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Fix backslash-escaped double quotes in f-strings
        content = content.replace('f\\"', 'f"')
        content = content.replace("f\\'", "f'")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f'✅ Fixed {filepath}')
    else:
        print(f'⚠️  File not found: {filepath}')

print('\n🎉 All files fixed!')
