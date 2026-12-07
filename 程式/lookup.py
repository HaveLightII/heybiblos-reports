"""查恢復本經文或註解。用法：python3 lookup.py 羅八28～30 [註1]"""
import sys

from bibleRef import bookAbbr, db, footnote, parseRef, verseText

ref = ' '.join(sys.argv[1:])
spans = parseRef(ref)
if not spans:
    sys.exit(f'無法解析出處：{ref}')
if '註' in ref:
    noteId, text = footnote(ref)
    print(noteId, text or '（查無此註）')
else:
    print(verseText(spans, limit=4000) or '（查無經文）')
    b, c, v, _, _ = spans[0]
    seqs = [r[0] for r in db.execute("select seq from footnote where language='big5' and book_index=? and chapter=? and section=? order by seq", (b, c, v))]
    if seqs:
        print(f'（{bookAbbr[b]}{c}:{v} 有註 {seqs}）')
