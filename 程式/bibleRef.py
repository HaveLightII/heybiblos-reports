"""恢復本經文與註解查詢（唯讀 bible.db）。"""
import re
import sqlite3
from pathlib import Path

_base = Path(__file__).resolve().parents[2]
dbPath = _base / '經文資料庫' / 'bible.db'
if not dbPath.exists():
    dbPath = _base / 'heybiblos' / '經文資料庫' / 'bible.db'
digits = '〇一二三四五六七八九'
cnValues = {ch: i for i, ch in enumerate(digits)} | {'○': 0, '零': 0}

db = sqlite3.connect(f'file:{dbPath}?mode=ro', uri=True)
books = db.execute("select book_index, acronym_name, name from book_name where language='big5' order by book_index").fetchall()
bookIndex = {abbr: idx for idx, abbr, _ in books}
bookName = {idx: name for idx, _, name in books}
bookAbbr = {idx: abbr for idx, abbr, _ in books}
acronyms = sorted(bookIndex, key=len, reverse=True)
verses = {}
for b, c, v, t in db.execute("select book_index, chapter, section, content from content where language='big5' order by book_index, chapter, section, flag, _id"):
    verses[(b, c, v)] = verses.get((b, c, v), '') + t
chapterCount = dict(db.execute("select book_index, max(chapter) from content where language='big5' group by book_index").fetchall())
singleChapter = {b for b, n in chapterCount.items() if n == 1}


def cnNumber(text):
    if not text:
        return None
    if '十' not in text and '百' not in text:
        return int(''.join(str(cnValues[ch]) for ch in text))
    total = 0
    if '百' in text:
        head, text = text.split('百')
        total += (cnValues[head] if head else 1) * 100
    if '十' in text:
        head, tail = text.split('十')
        total += (cnValues[head] if head else 1) * 10 + (sum(cnValues[ch] for ch in tail) if tail else 0)
    elif text:
        total += int(''.join(str(cnValues[ch]) for ch in text))
    return total


cnChars = '〇○零一二三四五六七八九十百'
segPattern = re.compile(rf'^([{cnChars}]*)(\d+)(?:[上下])?(?:[～~\-–]([{cnChars}]*)(\d+)(?:[上下])?)?')


def parseRef(ref):
    """把「創一1～3，二4」這類出處轉成 [(書卷, 章, 節起, 章訖, 節訖)]；無法解析時回傳 []。"""
    ref = re.sub(r'^(恢復本|和合本)\s*', '', str(ref or '').strip())
    ref = re.sub(r'\s*註\d+.*$', '', ref)
    book = next((a for a in acronyms if ref.startswith(a)), None)
    if not book:
        return []
    b = bookIndex[book]
    rest = ref[len(book):].strip()
    out = []
    chapter = None
    for seg in re.split(r'[，,、；;]\s*', rest):
        seg = seg.strip()
        if not seg:
            continue
        nb = next((a for a in acronyms if seg.startswith(a)), None)
        if nb:
            b, seg, chapter = bookIndex[nb], seg[len(nb):].strip(), None
        m = segPattern.match(seg)
        if not m:
            mc = re.fullmatch(rf'([{cnChars}]+)(?:[～~]([{cnChars}]+))?', seg)
            if mc:
                c1 = cnNumber(mc.group(1))
                c2 = cnNumber(mc.group(2)) if mc.group(2) else c1
                out.append((b, c1, 1, c2, 999))
                chapter = c2
            continue
        c1 = cnNumber(m.group(1)) if m.group(1) else (chapter or (1 if b in singleChapter else None))
        if c1 is None:
            continue
        v1 = int(m.group(2))
        c2 = cnNumber(m.group(3)) if m.group(3) else c1
        v2 = int(m.group(4)) if m.group(4) else v1
        out.append((b, c1, v1, c2, v2))
        chapter = c2
    return out


def verseText(spans, limit=600):
    parts = []
    for b, c1, v1, c2, v2 in spans:
        for c in range(c1, c2 + 1):
            start = v1 if c == c1 else 1
            end = v2 if c == c2 else 999
            for v in range(start, end + 1):
                t = verses.get((b, c, v))
                if t is None:
                    if v > start:
                        break
                    continue
                parts.append(f'{bookAbbr[b]}{c}:{v} {t}')
    text = ' '.join(parts)
    return text if len(text) <= limit else text[:limit] + '…（截斷）'


def footnote(source):
    m = re.search(r'註(\d+)', str(source or ''))
    spans = parseRef(source)
    if not m or not spans:
        return '', ''
    b, c, v, _, _ = spans[0]
    row = db.execute("select note from footnote where language='big5' and book_index=? and chapter=? and section=? and seq=?", (b, c, v, int(m.group(1)))).fetchone()
    return f'{bookAbbr[b]}{c}:{v} 註{m.group(1)}', (row[0] if row else '')


