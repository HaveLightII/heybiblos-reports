"""彙整各批次審查結果：產生 審查結果/<分類>.csv、統計.md、進度.json。

同題（指紋相同的複製題）沿用原題判定。用法：python3 merge.py
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
work = root / '工作'
batches = json.loads((work / '批次清單.json').read_text())

done, verdicts = [], {}
for b in batches:
    name = b['批次']
    if not (work / '結果' / f'{name}.json').exists():
        continue
    ok = subprocess.run([sys.executable, str(root / '程式' / 'checkResult.py'), name], capture_output=True, text=True)
    if ok.returncode:
        print(f'{name} 結果檔未通過核對，略過：{ok.stdout.strip()[:200]}')
        continue
    done.append({'批次': name, '分類': b['分類'], '題數': b['題數']})
    for r in json.loads((work / '結果' / f'{name}.json').read_text()):
        verdicts[r['題號']] = r
# 與舊快照指紋相同而沿用舊判定的題（prepare.py 產生）
inheritedPath = work / '沿用判定.json'
if inheritedPath.exists():
    for r in json.loads(inheritedPath.read_text()):
        verdicts.setdefault(r['題號'], r)

(root / '進度.json').write_text(json.dumps({
    '批次總數': len(batches),
    '已完成批次數': len(done),
    '已完成批次': [d['批次'] for d in done],
    '未完成批次': [b['批次'] for b in batches if b['批次'] not in {d['批次'] for d in done}],
}, ensure_ascii=False, indent=1))

outDir = root / '審查結果'
outDir.mkdir(exist_ok=True)
stats = []
for bankFile in sorted((root / '題庫').glob('*.json')):
    cat = bankFile.stem
    rows = json.loads(bankFile.read_text())
    s = {'分類': cat, '總題數': len(rows), '已審查': 0, '不合格': 0, '需人工複核': 0, **{k: 0 for k in 'ABCDE'}}
    flagged = []
    for q in rows:
        v = verdicts.get(q['同題'] or q['題號'])
        if not v:
            continue
        s['已審查'] += 1
        if v['判定'] == '合格':
            continue
        items = v.get('不合格項目') or []
        if v['判定'] == '不合格':
            s['不合格'] += 1
        if v['判定'] == '需人工複核' or '需人工複核' in (v.get('建議處理') or ''):
            s['需人工複核'] += 1
        for x in items:
            s[x] += 1
        reasons = v.get('理由') or {}
        reason = '；'.join(f'{k}：{t}' for k, t in reasons.items())
        if q['同題']:
            reason += f'（與 {q["同題"]} 同題，沿用其判定）'
        flagged.append({
            '題號': q['題號'],
            '出處': q['經節出處'] or q['資料來源'],
            '不合格項目': '、'.join(items) if items else '—',
            '理由': reason,
            '建議處理': v.get('建議處理', ''),
        })
    with open(outDir / f'{cat}.csv', 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.DictWriter(fh, fieldnames=['題號', '出處', '不合格項目', '理由', '建議處理'])
        w.writeheader()
        w.writerows(flagged)
    stats.append(s)

order = ['各等級', '福音與救恩', '聖經逐章', '人物之旅', '詩歌副本', '兒童詩歌', '召會歷史副本', '一年七次節期', '聖經之旅', '階段試驗', '看圖說經']
stats.sort(key=lambda s: order.index(s['分類']) if s['分類'] in order else 99)
total = {k: sum(s[k] for s in stats) for k in ['總題數', '已審查', '不合格', '需人工複核', *'ABCDE']}
lines = [
    '# 審查統計',
    '',
    f'新批次已完成 {len(done)}／{len(batches)} 批；與 2026-12-06 舊快照指紋相同者沿用舊判定。複製題（指紋相同者）沿用原題判定，計入各分類的已審查題數。',
    '不合格題可同時有多個不合格項目，所以 A–E 加總會大於不合格題數。需人工複核題數包含「判定為需人工複核」及「不合格但部分項目資料不足」兩種。',
    '',
    '| 分類 | 總題數 | 已審查 | 不合格 | A 概念 | B 正解唯一 | C 可推得 | D 洩題 | E 題幹附經文 | 需人工複核 |',
    '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|',
]
for s in [*stats, {'分類': '**合計**', **total}]:
    lines.append(f'| {s["分類"]} | {s["總題數"]} | {s["已審查"]} | {s["不合格"]} | {s["A"]} | {s["B"]} | {s["C"]} | {s["D"]} | {s["E"]} | {s["需人工複核"]} |')
(root / '統計.md').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
