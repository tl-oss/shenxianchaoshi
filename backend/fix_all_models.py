import re
import os

def fix_table_args_in_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    pattern = r'__table_args__\s*=\s*\{([^}]+)\}'
    
    def fix_block(match):
        inner = match.group(1)
        lines = [line.strip() for line in inner.strip().split('\n') if line.strip()]
        
        indexes = []
        options = []
        
        for line in lines:
            clean_line = line.rstrip(',')
            if clean_line.startswith('Index('):
                indexes.append(clean_line)
            elif clean_line.startswith("'") or clean_line.startswith('"'):
                options.append(clean_line)
        
        if indexes and options:
            result = '__table_args__ = (\n'
            for idx in indexes:
                result += f'        {idx},\n'
            result += '        {\n'
            for opt in options:
                result += f'            {opt},\n'
            result += '        }\n'
            result += '    )'
            return result
        elif indexes:
            result = '__table_args__ = (\n'
            for idx in indexes:
                result += f'        {idx},\n'
            result += '    )'
            return result
        else:
            return match.group(0)
    
    new_content = re.sub(pattern, fix_block, content)
    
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

for mf in model_files:
    full_path = os.path.join(os.path.dirname(__file__), mf)
    if os.path.exists(full_path):
        fix_table_args_in_file(full_path)

print('Done!')
