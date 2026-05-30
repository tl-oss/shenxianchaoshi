import requests
import json

try:
    response = requests.get('http://127.0.0.1:7777/logs', timeout=5)
    logs = response.json()
    if len(logs) == 0:
        print('暂无日志，请在前端进行登录操作...')
    else:
        print(f'共 {len(logs)} 条日志:')
        print('=' * 60)
        for log in logs:
            print(f"[{log.get('level')}] {log.get('message')}")
            print(f"  位置: {log.get('location')}")
            print(f"  假设: {log.get('hypothesisId')}")
            if log.get('data'):
                print(f"  数据: {json.dumps(log.get('data'), ensure_ascii=False)}")
            print()
except Exception as e:
    print(f'获取日志失败: {e}')
