# HANDOFF：heybiblos-reports 題庫更新與重審

## 現況（2026-12-28，審查全部完成）

- 專案：Ubuntu 主機 `havelight-ubuntu-main` 的 `~/gits/heybiblos-reports/`，origin `git@github.com:HaveLightII/heybiblos-reports.git`，分支 `main`。
- 使用者指示：題庫全部更新並平行重審新增／變更題；2026-12-28 明確同意「同意，繼續執行審題計畫」，包括執行 repo 內 Python 核對與彙整程式、平行審查剩餘題目、更新 HANDOFF、逐輪 commit 並 push 至 main，不發布、不對外送出。計畫已全部執行完成。
- 原始題庫已全部下載：2026-12-28 約 13:05（台灣時間）自 https://heybiblos.pages.dev/data/questions/ 抓取，存 `原始資料/` 共 49 檔、22 MB（gitignore，不進版控）：
  - 各等級 beginner／intermediate／advanced／overcomer／zion 與 expand_beginner／expand_intermediate／expand_advanced；福音與救恩 entry／expand_entry／mystery／biblemystery／gospeljourney；persona；hymn／hymn2／hymn3；kidhymn；history／history2／history3；abraham／songs／believers2；bj01–bj15；chapters 與 chapters_index；trial；emoji1／emoji2／emoji3／emojiv 與 emoji_manifest；coop。
  - `_分類結構.json` 沿用 2026-12-06 舊版（分類結構來源，未重新擷取）。
  - 46 個題庫 JSON 逐檔 SHA-256 已與抓取副本核對一致，全部可解析。例：`chapters.json` SHA-256 `268709f8572b3ac6a20daacd165290f0405bf89e85078daf1182106cadea9aca`，`persona.json` `5b19bfc85c9034b549e228a4b7f5b84e3ecd4d4398065fe85a938052987a987f`。
  - 未納入：盤面玩法題庫（字裏尋星 `data/xword/`、找詞 `data/wsearch/`、錯字 `data/typo/`、每週拼字），屬伺服器逐動作驗證型，未在本專案審查範圍；是否納入待使用者決定。
- 整理完成：`python3 程式/prepare.py "$PWD"` 已執行，產生 `題庫/`（31 MB，gitignore）、`工作/批次/`（315 批，gitignore）、`工作/批次清單.json`、`工作/沿用判定.json`、`關卡題數.csv`（2,499 列）。
  - 總題數 27,850、不重複 23,864。與 2026-12-06 舊快照（15,424 題）指紋（題幹＋排序後選項＋正解文字）相同 8,332 題沿用舊判定；待審 15,532 題切 315 批（n0001–n0315，每批 50 題，分類尾批不足），已全部審畢。
  - 舊判定來源：`~/gits/heybiblos/全題庫審查/題庫/` 與本專案 `工作/結果/b0001–b0259.json`，唯讀取用，未修改該專案。
  - 經文資料庫：`程式/bibleRef.py` 先找 `../經文資料庫/bible.db`，不存在時改用 `../heybiblos/經文資料庫/bible.db`（唯讀）。
- 最終統計（統計.md、審查結果/*.csv 為最終版）：總題數 27,850、已審查 27,850、合格 16,933、不合格 10,917、需人工複核 0（三者合計 27,850）；A 3,931、B 2,156、C 2,355、E 5,844（不合格題可同時有多個項目，A、B、C、E 加總大於不合格題數）。不合格清單共 10,917 列。
- 人工複核處理（2026-12-29）：原 106 題分組處理。49 題已因 A 不合格（兒童詩歌 46、一年七次節期 2、聖經之旅 1）直接結案，移除 C 資料不足理由與需人工複核建議（bj08:4:10 另移除 C 項目），C 不加記。57 題未定案補原文重判 C：雅歌特會綱目 15 題（台中市召會每日禱讀、logos-rhema 晨興聖言綱目）、信徒（二）14 題（綱目所引生命讀經、新約總論、生命的基本功課、恢復本註解；彙編綱目本身無公開版）、聖經之旅 25 題（logos-rhema 課文全文，bj06:3:10 用同編號鏡像站）、詩篇生命讀經 1 題、維基百科倪柝聲 1 題，皆合格；bj15:4:0 課文說法與史實不符（313 年米蘭敕令僅宗教寬容，380 年狄奧多西一世立尼西亞基督教為國教，大英百科全書）判不合格 C。判定已寫回結果檔與沿用判定（5 題在沿用判定.json，重跑 prepare 會覆寫，勿重跑），受影響 21 批 checkResult 全數 OK，merge.py 重新彙整，統計註記改為需人工複核僅計未定案者。
- D 標準移除（2026-12-28）：使用者確認 A、B、C、E 符合預期，D 洩題不算錯誤。原始五項統計為合格 15,901、不合格 11,892、D 1,360；歷史結果檔（工作/結果/*.json、沿用判定）原樣保留，merge.py 彙整時忽略 D，僅 D 的 976 題改列合格（無一帶需人工複核），D 與其他項目並存的 384 題只依其他項目判定，CSV 不再列 D 項目或理由。各輪段落的 D 數字為當時歷史統計。
- bible.db 對照查證（2026-12-28）：有。prepare.py 經 bibleRef.py 唯讀 ../heybiblos/經文資料庫/bible.db，依題目出處把恢復本經節本文與註解原文預先寫入批次檔；全題庫 24,719／27,850 題有經節本文、6,126／6,128 題註解題有註解原文，本次新審批次 13,661／15,532 題有經節本文、3,476／3,477 題註解題有註解原文。審查準則要求只依批次檔經文、註解、引文判定，B 項引用前以 lookup.py 查恢復本經文，必要時亦可查註解；沿用舊判定的 8,332 題其舊流程同樣以 bible.db 補經文與註解並提供 lookup。未確認：repo 無逐題 lookup 呼叫紀錄，無法證明每一題都另外即時查詢；可確認的是判讀材料已系統性對照 bible.db 預載。缺經文 3,131 題多為詩歌、歷史、綱目等非經節出處，依引文判定或列需人工複核。
- README.md 已改寫為新快照敘述並更新 D 移除後統計；抽查.md 已重做（2026-12-28 自當時 11,949 筆抽 20 題，種子 20261228，6 題調整判定項目、無一題改列合格或需人工複核，調整已套用到結果檔與沿用判定並重新彙整；D 移除後影響已在抽查.md 註明，歷史表保留）。
- 已 commit 並 push：`c1c3829`（更新快照、程式、批次清單、沿用判定、關卡題數）、`cf4fce4`（第一輪 n0001–n0048；訊息寫 2366 題為誤，實際 2,336 題，未 force push 更正）、`96ea79b`（第二輪）、`685ffe1`（第三輪）、`5b3549f`（第四輪）、`6844521`（第五輪）、`aa077e2`（第六輪）、`ef352af`（第七輪，全部 315 批審畢），以及最終收尾 commit（README、抽查與調整套用、HANDOFF；雜湊見 git log）。

## 已完成審查

- 第七輪（最後一輪）n0289–n0315：1,303 題，合格 1,012、不合格 291、需人工複核 0；A 76、B 33、C 11、D 27、E 183。27 批 checkResult 全數 OK，merge.py 已彙整，累計 315／315 批，全部審查完成。

- 第六輪 n0241–n0288：2,400 題，合格 1,469、不合格 931、需人工複核 0；A 252、B 70、C 164、D 67、E 653。48 批 checkResult 全數 OK，merge.py 已彙整，累計 288／315 批。

- 第五輪 n0193–n0240：2,400 題，合格 1,277、不合格 1,122、需人工複核 1；A 630、B 146、C 183、D 61、E 384。48 批 checkResult 全數 OK，merge.py 已彙整，累計 240／315 批。

- 第四輪 n0145–n0192：2,400 題，合格 1,782、不合格 618、需人工複核 0；A 422、B 37、C 57、D 27、E 154。48 批 checkResult 全數 OK，merge.py 已彙整，累計 192／315 批。

- 第三輪 n0097–n0144：2,359 題，合格 1,497、不合格 840、需人工複核 22；A 247、B 281、C 295、D 25、E 335。48 批 checkResult 全數 OK，merge.py 已彙整，累計 144／315 批。附帶發現 n0129 chapters:155:3 正解選項含亂碼，未改題目。

- 第二輪 n0049–n0096：2,334 題，合格 1,178、不合格 1,127、需人工複核 29；A 754、B 330、C 108、D 98、E 199。48 批 checkResult 全數 OK，merge.py 已彙整，累計 96／315 批。

- 第一輪 n0001–n0048：2,336 題，合格 430、不合格 1,906、需人工複核 0；A 209、B 330、C 394、D 147、E 1,536。48 批 `checkResult.py` 全數 OK，`merge.py` 已彙整（統計.md、進度.json、審查結果/*.csv 含沿用舊判定）。
- 發現正解標錯一題：n0010 `expand_intermediate:28:3`，理由已記錄；正解選項含亂碼一題：n0129 `chapters:155:3`。皆未修改題目。

## 待辦與注意事項

- 盤面玩法題庫（字裏尋星、找詞、錯字、每週拼字）是否納入審查，待使用者決定。
- 正解標錯（`expand_intermediate:28:3`）與亂碼（`chapters:155:3`）待題庫方修正，本專案未改題目。
- 注意：`原始資料/`、`題庫/`、`工作/批次/` 在 .gitignore 內，換機或重建時須先備妥原始 JSON 與 `../heybiblos/經文資料庫/bible.db`，再跑 prepare.py；重跑 prepare 會重切批次並覆寫批次清單，不要在既有審查結果上重跑。
- 續審或新快照作法（第一至七輪實測可行）：先讀 `程式/審查準則.md`（含 2026-12-28 補充：看圖說經判定方式、詩歌／歷史／節期引文不足判需人工複核），每輪 12 路平行、每路 4 批，逐批讀 `工作/批次/nXXXX.json`，結果寫 `工作/結果/nXXXX.json`，每批跑 `python3 程式/checkResult.py nXXXX` 至 OK；查經用 `python3 程式/lookup.py <出處>`。各路只寫自己的結果檔，不 commit。每輪整合：核對全部批次 checkResult、統計、跑 `python3 程式/merge.py`、commit（作者 HaveLightII <test0001.wum@gmail.com>，主機 git email 不同，須用 `-c user.name=HaveLightII -c user.email=test0001.wum@gmail.com`）並 push main。
