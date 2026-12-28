"""核對一個批次的審查結果檔是否完整、格式正確。用法：python3 checkResult.py b0001

歷史結果可含已移除的 D 項目，彙整時由 merge.py 忽略；新審查只判 A、B、C、E。
"""
import json
import sys
from pathlib import Path

work = Path(__file__).resolve().parent.parent / '工作'
name = sys.argv[1]
questions = json.loads((work / '批次' / f'{name}.json').read_text())
path = work / '結果' / f'{name}.json'
try:
    results = json.loads(path.read_text())
except (OSError, json.JSONDecodeError) as e:
    sys.exit(f'FAIL 無法讀取 {path}: {e}')

errors = []
ids = [q['題號'] for q in questions]
got = [r.get('題號') for r in results]
if got != ids:
    missing = [i for i in ids if i not in got]
    extra = [i for i in got if i not in ids]
    errors.append(f'題號不符：缺 {missing[:10]}，多 {extra[:10]}，或順序不同')
isNote = {q['題號']: q['註解題'] for q in questions}
for r in results:
    rid = r.get('題號')
    if r.get('判定') not in ('合格', '不合格', '需人工複核'):
        errors.append(f'{rid} 判定值無效：{r.get("判定")}')
    if not r.get('概念'):
        errors.append(f'{rid} 缺概念')
    items = r.get('不合格項目') or []
    if any(x not in 'ABCDE' or len(x) != 1 for x in items):
        errors.append(f'{rid} 不合格項目無效：{items}')
    if 'E' in items and not isNote.get(rid):
        errors.append(f'{rid} 非註解題不可判 E')
    if r.get('判定') == '不合格' and not items:
        errors.append(f'{rid} 判不合格但沒有不合格項目')
    if r.get('判定') == '合格' and items:
        errors.append(f'{rid} 判合格卻有不合格項目')
    if r.get('判定') != '合格':
        reasons = r.get('理由') or {}
        if not reasons or any(x not in reasons for x in items):
            errors.append(f'{rid} 理由缺漏')
        if not r.get('建議處理'):
            errors.append(f'{rid} 缺建議處理')
if errors:
    print('FAIL')
    print('\n'.join(errors[:30]))
    sys.exit(1)
print(f'OK {name} {len(results)} 題')
