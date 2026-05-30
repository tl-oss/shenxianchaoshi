import re
import os

def fix_table_args(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    pattern = r'__table_args__\s*=\s*\{([^}]*)\}'
    
    def replace_func(match):
        inner = match.group(1)
        
        has_index = 'Index(' in inner
        has_mysql = 'mysql_' in inner or 'comment' in inner
        
        if has_index and has_mysql:
            lines = [line.strip() for line in inner.strip().split('\n') if line.strip()]
            
            indexes = []
            options = []
            
            for line in lines:
                if line.startswith('Index('):
                    indexes.append(line.rstrip(','))
                elif line.startswith("'") or line.startswith('"'):
                    options.append(line.rstrip(','))
            
            result = '__table_args__ = (\n'
            for idx in indexes:
                result += f'        {idx},\n'
            result += '        {\n'
            for opt in options:
                result += f'            {opt},\n'
            result += '        }\n'
            result += '    )'
            return result
        elif has_index:
            lines = [line.strip() for line in inner.strip().split('\n') if line.strip()]
            indexes = [line.rstrip(',') for line in lines if line.startswith('Index(')]
            
            result = '__table_args__ = (\n'
            for idx in indexes:
                result += f'        {idx},\n'
            result += '    )'
            return result
        else:
            return match.group(0)
    
    new_content = re.sub(pattern, replace_func, content)
    
    if new_content != content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f'Fixed: {file_path}')
        return True
    return False

model_files = [
    'models/user.py',
    'models/product.py',
    'models/order.py',
    'models/inventory.py',
    'models/delivery.py',
    'models/coupon.py',
]

for file_path in model_files:
    if os.path.exists(file_path):
        fix_table_args(file_path)
    else:
        print(f'Not found: {file_path}')

print('Done!')
