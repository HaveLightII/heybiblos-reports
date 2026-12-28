"""整理網站題庫：正規化欄位、補經文與註解原文、依題目指紋去重、切成審查批次。

用法：python3 prepare.py <heybiblos-reports 資料夾>

2026-12-28 更新：納入詩歌／召會歷史第二、三難度、兒童詩歌、信徒（二）、
看圖說經；指紋改為「題幹＋排序後選項＋正解文字」，與舊快照（2026-12-06，
位於 ../heybiblos/全題庫審查/題庫/）指紋相同者沿用舊判定，寫入
工作/沿用判定.json，不進新批次；其餘不重複題切成 n 開頭的新批次。
另產生 關卡題數.csv。
"""
import csv
import json
import re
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
    ('hymn', '詩歌副本', '第一難度'), ('hymn2', '詩歌副本', '第二難度'), ('hymn3', '詩歌副本', '第三難度'),
    ('kidhymn', '兒童詩歌', '兒童詩歌'),
    ('history', '召會歷史副本', '第一難度'), ('history2', '召會歷史副本', '第二難度'), ('history3', '召會歷史副本', '第三難度'),
    ('abraham', '一年七次節期', tierName.get('abraham', '列祖（訓練綱目）')),
    ('songs', '一年七次節期', tierName.get('songs', '雅歌（特會綱目）')),
    ('believers2', '一年七次節期', '信徒（二）（訓練綱目）'),
    *[(f'bj{i:02d}', '聖經之旅', tierName.get(f'bj{i:02d}', f'第{i}冊')) for i in range(1, 16)],
    ('chapters', '聖經逐章', None),
    ('trial', '階段試驗', None),
    ('emoji1', '看圖說經', '第一難度'), ('emoji2', '看圖說經', '第二難度'),
    ('emoji3', '看圖說經', '第三難度'), ('emojiv', '看圖說經', '經文看圖'),
]


def fingerprint(stem, options, answerText):
    return json.dumps([stem, sorted(options), answerText], ensure_ascii=False)


# 舊判定：舊題庫指紋 -> 舊判定（同題沿用原題判定）
oldBankDir = root.parent / 'heybiblos' / '全題庫審查' / '題庫'
oldVerdicts = {}
for p in sorted((root / '工作' / '結果').glob('b*.json')):
    for r in json.loads(p.read_text()):
        oldVerdicts[r['題號']] = r
inheritedByFp = {}
if oldBankDir.exists():
    for p in sorted(oldBankDir.glob('*.json')):
        for r in json.loads(p.read_text()):
            v = oldVerdicts.get(r.get('同題') or r['題號'])
            if v:
                inheritedByFp.setdefault(fingerprint(r['題幹'], r['選項'], r['正解']), v)

trialThemes = json.loads((rawDir / 'trial.json').read_text())['themes']
records = []
stageRows = []
for fname, category, level in sources:
    data = json.loads((rawDir / f'{fname}.json').read_text())
    themes = data.get('themes') or {}
    groups = [(f'persona_{jid}', j['stages'], j.get('themes') or {}) for jid, j in data['journeys'].items()] if 'journeys' in data else [(None, data['stages'], themes)]
    for jid, stages, gThemes in groups:
        for stage, items in stages.items():
            lv0 = journeyName.get(jid, jid) if jid else level
            if fname == 'chapters':
                b, c = chapterOf[int(stage) - 1]
                lv0 = bookName[b]
            stageRows.append({'分類': category, '等級或副本': lv0 or '', '題庫代號': jid or fname,
                              '關卡': stage, '篇次': '', '關卡主題': gThemes.get(stage, ''), '題數': len(items)})
            for i, q in enumerate(items):
                lv = lv0
                if fname == 'trial':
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
                options = q.get('options', [])
                answerIdx = q.get('answer')
                reveal = q.get('explain') or q.get('reveal') or ''
                if q.get('choices'):
                    # 看圖說經打字題：choices/choice 為四選一形狀，word 為正解，desc 為揭曉說明
                    options = q['choices']
                    answerIdx = q.get('choice')
                    reveal = q.get('desc') or reveal
                    quote = '；'.join(str(p.get('via', '')) for p in q.get('parts') or [])
                    source = f"看圖說經 類別 {q.get('cat', '')} 字數 {len(str(q.get('word', '')))}"
                    if q.get('aliases'):
                        source += f" 別名 {'、'.join(q['aliases'])}"
                elif fname.startswith('emoji'):
                    reveal = q.get('desc') or reveal
                    source = f"看圖說經 類別 {q.get('cat', '')}"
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
                    '選項': options,
                    '正解': options[answerIdx] if isinstance(answerIdx, int) and 0 <= answerIdx < len(options) else q.get('word') or q.get('answer'),
                    '正解索引': answerIdx,
                    '揭曉說明': reveal,
                    '註解題': isNote,
                    '缺欄位': missing,
                    '來源檔': fname,
                    '複製自': q.get('from', ''),
                })

canon = {}
for r in records:
    fp = fingerprint(r['題幹'], r['選項'], r['正解'])
    if fp in canon:
        r['同題'] = canon[fp]
    else:
        canon[fp] = r['題號']
        r['同題'] = ''
    r['沿用舊判定'] = fp in inheritedByFp

bankDir = root / '題庫'
bankDir.mkdir(exist_ok=True)
byCat = {}
for r in records:
    byCat.setdefault(r['分類'], []).append(r)
for cat, rows in byCat.items():
    (bankDir / f'{cat}.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1))

with open(root / '關卡題數.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=['分類', '等級或副本', '題庫代號', '關卡', '篇次', '關卡主題', '題數'])
    w.writeheader()
    w.writerows(stageRows)

uniq = [r for r in records if not r['同題']]
inherited = []
for r in uniq:
    v = inheritedByFp.get(fingerprint(r['題幹'], r['選項'], r['正解']))
    if v:
        inherited.append({**v, '題號': r['題號'], '沿用自舊題號': v['題號']})
(root / '工作' / '沿用判定.json').write_text(json.dumps(inherited, ensure_ascii=False, indent=1))

todo = [r for r in uniq if not r['沿用舊判定']]
batchDir = root / '工作' / '批次'
batchDir.mkdir(parents=True, exist_ok=True)
for old in batchDir.glob('n*.json'):
    old.unlink()
keep = ['題號', '分類', '等級', '關卡', '題型', '經節出處', '經節本文', '註解編號', '註解原文', '題目引文', '資料來源', '題幹', '選項', '正解', '揭曉說明', '註解題', '缺欄位']
batches = []
n = 0
for cat in byCat:
    rows = [r for r in todo if r['分類'] == cat]
    for k in range(0, len(rows), batchSize):
        n += 1
        name = f'n{n:04d}'
        chunk = [{x: r[x] for x in keep} for r in rows[k:k + batchSize]]
        (batchDir / f'{name}.json').write_text(json.dumps(chunk, ensure_ascii=False, indent=1))
        batches.append({'批次': name, '分類': cat, '題數': len(chunk)})
(root / '工作' / '批次清單.json').write_text(json.dumps(batches, ensure_ascii=False, indent=1))

print('總題數', len(records), '不重複', len(uniq), '沿用舊判定', len(inherited), '待審', len(todo), '新批次', len(batches), '關卡列', len(stageRows))
for cat, rows in byCat.items():
    print(cat, len(rows), '不重複', sum(1 for r in rows if not r['同題']),
          '待審', sum(1 for r in todo if r['分類'] == cat),
          '缺經文', sum(1 for r in rows if not r['經節本文']), '註解題', sum(1 for r in rows if r['註解題']),
          '註解題缺註解原文', sum(1 for r in rows if r['註解題'] and not r['註解原文']))
