"""整理網站題庫：正規化欄位、補經文與註解原文、依題目指紋去重、切成審查批次。

用法：python3 prepare.py <全題庫審查資料夾>
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

root = Path(sys.argv[1])
rawDir = root / '原始資料'
batchSize = 50
from bibleRef import *  # noqa: F401,F403

cats = json.loads((rawDir / '_分類結構.json').read_text())
journeyName = {s['id']: s['name'] + '之旅' for c in cats['cats'] if c['id'] == 'journeys' for s in c['subs']}
tierName = {t['id']: t['name'] for d in cats['dungeons'] for t in d['tiers']}
levelName = {'beginner': '初級', 'intermediate': '中級', 'advanced': '高級', 'overcomer': '得勝級', 'zion': '錫安級'}
chapterOf = []
for b in sorted(chapterCount):
    for c in range(1, chapterCount[b] + 1):
        chapterOf.append((b, c))

sources = [
    *[(f, '各等級', levelName[f.removeprefix('expand_')]) for f in ['beginner', 'expand_beginner', 'intermediate', 'expand_intermediate', 'advanced', 'expand_advanced', 'overcomer', 'zion']],
    ('entry', '福音與救恩', '我需要救恩'), ('expand_entry', '福音與救恩', '我需要救恩'),
    ('mystery', '福音與救恩', '人生的奧祕'), ('biblemystery', '福音與救恩', '聖經的奧祕'), ('gospeljourney', '福音與救恩', '福音之旅'),
    ('persona', '人物之旅', None),
    ('hymn', '詩歌副本', tierName['hymn']), ('history', '召會歷史副本', tierName['history']),
    ('abraham', '一年七次節期', tierName['abraham']), ('songs', '一年七次節期', tierName['songs']),
    *[(f'bj{i:02d}', '聖經之旅', tierName[f'bj{i:02d}']) for i in range(1, 16)],
    ('chapters', '聖經逐章', None),
    ('trial', '階段試驗', None),
]

trialThemes = json.loads((rawDir / 'trial.json').read_text())['themes']
records = []
for fname, category, level in sources:
    data = json.loads((rawDir / f'{fname}.json').read_text())
    groups = [(f'persona_{jid}', j['stages']) for jid, j in data['journeys'].items()] if 'journeys' in data else [(None, data['stages'])]
    for jid, stages in groups:
        for stage, items in stages.items():
            for i, q in enumerate(items):
                lv = level
                if jid:
                    lv = journeyName.get(jid, jid)
                elif fname == 'chapters':
                    b, c = chapterOf[int(stage) - 1]
                    lv = bookName[b]
                elif fname == 'trial':
                    lv = trialThemes.get(stage, '')
                stageLabel = f'{lv} 第{c}章' if fname == 'chapters' else stage
                source = q.get('source', '')
                refStr = str(q.get('ref', ''))
                spans = parseRef(refStr)
                for extra in q.get('refs') or []:
                    spans += parseRef(extra)
                noteId, noteText = footnote(source)
                quote = q.get('quote', '')
                quote = '\n'.join(quote) if isinstance(quote, list) else str(quote or '')
                isNote = bool(re.search(r'註\d', str(source))) or q.get('kind') == 'note' or q.get('cat') == 'note'
                missing = []
                if not spans:
                    missing.append('經節本文（出處非聖經經節或無法解析）')
                if isNote and not noteText and not quote:
                    missing.append('註解原文')
                records.append({
                    '題號': f'{jid or fname}:{stage}:{i}',
                    '分類': category,
                    '等級': lv,
                    '關卡': stageLabel,
                    '題型': '／'.join(x for x in [str(q.get('type') or q.get('kind') or ''), str(q.get('qtype') or '')] if x),
                    '經節出處': refStr + ('；' + '；'.join(q['refs']) if q.get('refs') else ''),
                    '經節本文': verseText(spans) if spans else '',
                    '註解編號': noteId or (source if isNote else ''),
                    '註解原文': noteText,
                    '題目引文': quote,
                    '資料來源': source,
                    '題幹': q.get('q', ''),
                    '選項': q.get('options', []),
                    '正解': q['options'][q['answer']] if isinstance(q.get('answer'), int) and 0 <= q['answer'] < len(q.get('options', [])) else q.get('answer'),
                    '正解索引': q.get('answer'),
                    '揭曉說明': q.get('explain') or q.get('reveal') or '',
                    '註解題': isNote,
                    '缺欄位': missing,
                    '來源檔': fname,
                    '複製自': q.get('from', ''),
                })

canon = {}
for r in records:
    fp = json.dumps([r['題幹'], r['選項'], r['正解索引']], ensure_ascii=False)
    if fp in canon:
        r['同題'] = canon[fp]
    else:
        canon[fp] = r['題號']
        r['同題'] = ''

bankDir = root / '題庫'
bankDir.mkdir(exist_ok=True)
byCat = {}
for r in records:
    byCat.setdefault(r['分類'], []).append(r)
for cat, rows in byCat.items():
    (bankDir / f'{cat}.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1))

uniq = [r for r in records if not r['同題']]
batchDir = root / '工作' / '批次'
batchDir.mkdir(parents=True, exist_ok=True)
keep = ['題號', '分類', '等級', '關卡', '題型', '經節出處', '經節本文', '註解編號', '註解原文', '題目引文', '資料來源', '題幹', '選項', '正解', '揭曉說明', '註解題', '缺欄位']
batches = []
n = 0
for cat in byCat:
    rows = [r for r in uniq if r['分類'] == cat]
    for k in range(0, len(rows), batchSize):
        n += 1
        name = f'b{n:04d}'
        chunk = [{x: r[x] for x in keep} for r in rows[k:k + batchSize]]
        (batchDir / f'{name}.json').write_text(json.dumps(chunk, ensure_ascii=False, indent=1))
        batches.append({'批次': name, '分類': cat, '題數': len(chunk)})
(root / '工作' / '批次清單.json').write_text(json.dumps(batches, ensure_ascii=False, indent=1))

print('總題數', len(records), '不重複', len(uniq), '批次', len(batches))
for cat, rows in byCat.items():
    print(cat, len(rows), '不重複', sum(1 for r in rows if not r['同題']),
          '缺經文', sum(1 for r in rows if not r['經節本文']), '註解題', sum(1 for r in rows if r['註解題']),
          '註解題缺註解原文', sum(1 for r in rows if r['註解題'] and not r['註解原文']))
