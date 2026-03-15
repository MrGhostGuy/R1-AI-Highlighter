with open('modules/api.py', 'r', encoding='utf-8') as f:
    content = f.read()

old = 'elif score >= 0.65: return "medium"'
new = 'elif score >= 0.50: return "medium"'
content = content.replace(old, new)

with open('modules/api.py', 'w', encoding='utf-8') as f:
    f.write(content)

# Verify
import py_compile
py_compile.compile('modules/api.py', doraise=True)
print('Fixed qrating: medium threshold 0.65 -> 0.50')
print('api.py compile: OK')
