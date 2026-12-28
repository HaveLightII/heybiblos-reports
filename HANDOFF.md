# HANDOFF：heybiblos-reports 題庫更新與重審

## 現況（2026-12-28）

- 專案：Ubuntu 主機 `havelight-ubuntu-main` 的 `~/gits/heybiblos-reports/`，origin `git@github.com:HaveLightII/heybiblos-reports.git`，分支 `main`。
- 使用者指示：題庫全部更新並平行重審新增／變更題；其後改為「剩餘驗題部分規劃好，先不實行。原始題庫全部下載完後 commit 即可」。第二輪已展開的 12 路已取消，無部分結果寫入；未經使用者再指示，不續審。
- 原始題庫已全部下載：2026-12-28 約 13:05（台灣時間）自 https://heybiblos.pages.dev/data/questions/ 抓取，存 `原始資料/` 共 49 檔、22 MB（gitignore，不進版控）：
  - 各等級 beginner／intermediate／advanced／overcomer／zion 與 expand_beginner／expand_intermediate／expand_advanced；福音與救恩 entry／expand_entry／mystery／biblemystery／gospeljourney；persona；hymn／hymn2／hymn3；kidhymn；history／history2／history3；abraham／songs／believers2；bj01–bj15；chapters 與 chapters_index；trial；emoji1／emoji2／emoji3／emojiv 與 emoji_manifest；coop。
  - `_分類結構.json` 沿用 2026-12-06 舊版（分類結構來源，未重新擷取）。
  - 46 個題庫 JSON 逐檔 SHA-256 已與抓取副本核對一致，全部可解析。例：`chapters.json` SHA-256 `268709f8572b3ac6a20daacd165290f0405bf89e85078daf1182106cadea9aca`，`persona.json` `5b19bfc85c9034b549e228a4b7f5b84e3ecd4d4398065fe85a938052987a987f`。
  - 未納入：盤面玩法題庫（字裏尋星 `data/xword/`、找詞 `data/wsearch/`、錯字 `data/typo/`、每週拼字），屬伺服器逐動作驗證型，未在本專案審查範圍；是否納入待使用者決定。
- 整理完成：`python3 程式/prepare.py "$PWD"` 已執行，產生 `題庫/`（31 MB，gitignore）、`工作/批次/`（315 批，gitignore）、`工作/批次清單.json`、`工作/沿用判定.json`、`關卡題數.csv`（2,499 列）。
  - 總題數 27,850、不重複 23,864。與 2026-12-06 舊快照（15,424 題）指紋（題幹＋排序後選項＋正解文字）相同 8,332 題沿用舊判定；待審 15,532 題切 315 批（n0001–n0315，每批 50 題，分類尾批不足）。
  - 舊判定來源：`~/gits/heybiblos/全題庫審查/題庫/` 與本專案 `工作/結果/b0001–b0259.json`，唯讀取用，未修改該專案。
  - 經文資料庫：`程式/bibleRef.py` 先找 `../經文資料庫/bible.db`，不存在時改用 `../heybiblos/經文資料庫/bible.db`（唯讀）。
- 已 commit 並 push：`c1c3829`（更新快照、程式、批次清單、沿用判定、關卡題數）、`cf4fce4`（第一輪重審 n0001–n0048）。`cf4fce4` 訊息寫 2366 題為誤，實際 2,336 題；未 force push 更正。

## 已完成審查

- 第七輪（最後一輪）n0289–n0315：1,303 題，合格 1,012、不合格 291、需人工複核 0；A 76、B 33、C 11、D 27、E 183。27 批 checkResult 全數 OK，merge.py 已彙整，累計 315／315 批，全部審查完成。

- 第六輪 n0241–n0288：2,400 題，合格 1,469、不合格 931、需人工複核 0；A 252、B 70、C 164、D 67、E 653。48 批 checkResult 全數 OK，merge.py 已彙整，累計 288／315 批。

- 第五輪 n0193–n0240：2,400 題，合格 1,277、不合格 1,122、需人工複核 1；A 630、B 146、C 183、D 61、E 384。48 批 checkResult 全數 OK，merge.py 已彙整，累計 240／315 批。

- 第四輪 n0145–n0192：2,400 題，合格 1,782、不合格 618、需人工複核 0；A 422、B 37、C 57、D 27、E 154。48 批 checkResult 全數 OK，merge.py 已彙整，累計 192／315 批。

- 第三輪 n0097–n0144：2,359 題，合格 1,497、不合格 840、需人工複核 22；A 247、B 281、C 295、D 25、E 335。48 批 checkResult 全數 OK，merge.py 已彙整，累計 144／315 批。附帶發現 n0129 chapters:155:3 正解選項含亂碼，未改題目。

- 第二輪 n0049–n0096：2,334 題，合格 1,178、不合格 1,127、需人工複核 29；A 754、B 330、C 108、D 98、E 199。48 批 checkResult 全數 OK，merge.py 已彙整，累計 96／315 批。

- 第一輪 n0001–n0048：2,336 題，合格 430、不合格 1,906、需人工複核 0；A 209、B 330、C 394、D 147、E 1,536。48 批 `checkResult.py` 全數 OK，`merge.py` 已彙整（統計.md、進度.json、審查結果/*.csv 為階段結果，含沿用舊判定）。
- 發現正解標錯一題：n0010 `expand_intermediate:28:3`，理由已記錄。
- README.md 仍為舊快照敘述（15,424 題、259 批），尚未更新；全部審完後一併改寫。抽查.md 為舊快照抽查，未重做。

## 剩餘驗題規劃（先不實行）

- 剩餘 267 批、13,196 題：n0049–n0315。
- 分類批次範圍：各等級 n0001–n0032（已完成）、福音與救恩 n0033–n0042（已完成）、人物之旅 n0043–n0063、詩歌副本 n0064–n0072、兒童詩歌 n0073–n0076、召會歷史副本 n0077–n0086、一年七次節期 n0087–n0097、聖經之旅 n0098–n0121、聖經逐章 n0122–n0299、看圖說經 n0300–n0315。
- 建議續作方式（第一輪實測可行）：每輪 12 路平行，每路 4 批（200 題），每輪 48 批；剩餘約 6 輪：
  1. n0049–n0096（人物之旅尾、詩歌、兒童詩歌、召會歷史、一年七次節期開頭）
  2. n0097–n0144（節期尾、聖經之旅、聖經逐章開頭）
  3. n0145–n0192（聖經逐章）
  4. n0193–n0240（聖經逐章）
  5. n0241–n0288（聖經逐章）
  6. n0289–n0315（聖經逐章尾、看圖說經）
- 每路作法：先讀 `程式/審查準則.md`（含 2026-12-28 補充：看圖說經判定方式、詩歌／歷史／節期引文不足判需人工複核），逐批讀 `工作/批次/nXXXX.json`，結果寫 `工作/結果/nXXXX.json`，每批跑 `python3 程式/checkResult.py nXXXX` 至 OK；查經用 `python3 程式/lookup.py <出處>`。各路只寫自己的結果檔，不 commit。
- 每輪整合（單一處執行）：核對該輪全部批次 checkResult、統計合格／不合格／需人工複核與 A–E、跑 `python3 程式/merge.py`、commit（作者 HaveLightII <test0001.wum@gmail.com>，主機 git email 不同，須用 `-c user.name=HaveLightII -c user.email=test0001.wum@gmail.com`）並 push main，回報累計批數。
- 全部完成後：更新 README.md（新快照日期、題數、分類表、擷取方式、沿用判定說明）、重做抽查.md（隨機 20 題複核）、確認統計.md 與審查結果/*.csv 為最終版、更新本 HANDOFF，commit 並 push。
- 注意：`原始資料/`、`題庫/`、`工作/批次/` 在 .gitignore 內，換機或重建時須先備妥原始 JSON 與 `../heybiblos/經文資料庫/bible.db`，再跑 prepare.py；重跑 prepare 會重切批次並覆寫批次清單，審查進行中不要重跑。
