# 交接入口：開新對話先讀這一頁

**最後更新：2026-12-24**

這一頁記錄：現在做到哪、決定了什麼、還有什麼沒決定。怎麼跑、檔案在哪看 [`README.md`](README.md)，專案資料夾的規則看 [`projects/README.md`](projects/README.md)。

## 現在的狀態

- 網站是一個 FastAPI 服務，加上純 HTML、CSS、JavaScript 的頁面。每個專案一個資料夾 `projects/<id>/`，有自己的頁面、API 和 DuckDB 檔。Taipei 因為要寫入訂單，另外用 SQLite。
- 列出 11 個專案：9 個可以點進去操作，2 個是灰色的 Coming soon（Danish electricity trading、Vocabulary trainer）。
- 首頁可以切換「依主題」或「依技術」排列。內容依使用者的履歷（2026-07-02 版）。
- 主題有五類：LLM、Machine learning、Data engineering、Web applications、Statistics。在 `site/projects.js` 的 `topics`。
- 視窗寬 960px 以上，左邊有固定的目錄。手機沒有。每一頁右上角可以切換亮暗，會記住選擇，沒選過就跟系統。兩者都在 `site/shared/shell.js`。
- 首頁依主題排列時，一排一張寬卡片，文字在左、圖在右。
- 首頁第一屏是名字、一句話和一群點（`site/hero.js`）。滑鼠移到句子裡的詞，點會排成那個專案的真實資料。手機第一次點是切換，再點一次才打開專案。
- 卡片的圖在 `site/covers.js`，由 `scripts/make_covers.py` 用各專案的真實資料畫出來，一張圖只說一件事。
- 用 Docker 打包，`docker-compose.yml` 有本機和伺服器兩種跑法，伺服器用 Caddy 處理 HTTPS。
- 還沒有部署。目標網域是 `raphaelfang.com`（使用者已買）。這個 repo 是 private。

## 規矩（使用者定的）

1. **不要改動任何來源 repo。** 一律另外下載一份，只讀，在這個 repo 裡工作。
2. 風格要樸素、專業，像真正的工程師網站，按鈕和版面用蘋果風格。不要行銷口號、卡通插圖、大色塊。
3. 網站上的數字都要能在來源找到，不能編造。示範是簡化版或模擬資料時，頁面上要寫明。
4. 完全不能互動的專案，把 PDF 的重點做成頁面。
5. 不設 Other work，每個專案都要能單獨展示。

## 等使用者決定

| # | 問題 | 目前的做法 |
| --- | --- | --- |
| 1 | 德國雲端是哪一家、什麼規格？ | 沒有寫死任何一家。2026-12-24 加上 TextTrace 後重建，在本機的 Docker 裡剛啟動時用約 280 MB 記憶體（先前跑久一點時是 370 MB），映像檔 760 MB，九個專案頁都打得開。還沒在伺服器上試過 |
| 2 | 要不要放 email？ | 網站只放 LinkedIn 和 GitHub。履歷上的 email 和電話都沒有放 |
| 3 | 報告裡隊友的名字能不能公開？ | 網頁版 PDF 已移除隊友姓名與所有 email，原檔沒動 |
| 4 | Kaggle 第一名的證明 | 依使用者口述。來源資料夾沒有排行榜或比賽連結 |
| 5 | Genes 專案裡使用者做了哪一部分？ | 只寫 Team of three |

## 和報告不一致的地方

使用者面試前要知道。Genes 的兩點網頁上只簡單帶過，其他都寫在網頁上。

- **Genes，PI3K 的 p 值**：報告表 2 寫 0.0380（顯著），但一萬次排列的存檔是 0.0586（不顯著）。存檔在 `sdu-ds-2026-spring` 的 commit `485c440`，`all_pathways_results_10000.csv`。0.038 和 `main.R` 註解裡的舊結果相同。
- **Genes，T² 為什麼顯著**：報告說是基因太多造成的假象。但 p 值已經把基因數算進去了；打亂分組後只有 4% 的隨機基因組顯著。這個檢查是為網頁另外做的，不在報告裡。使用者決定網頁上只寫一個列點：報告的原因，加上「兩群病人很多基因都不同」是另一個可能原因。
- **年報，時間**：報告的 2.1 小時沒有算進搜尋段落的 43 分鐘（notebook 05）。
- **年報，引文**：94 到 97% 只適用一般報告，長報告是 62 到 75%（notebook 12）。
- **Kolding，停車佔用率是模擬的**：每天從 15% 開始，加上估計車輛的 40%，停 2 到 6 小時。這些是假設，沒有用真實停車資料校正。算法在使用者本機的 `Kolding Hackathon 2026/all_ipy/packup.ipynb` 和 `street.ipynb`，不在 repo 裡。
- **TextTrace，資料量**：報告第 3 節寫整份資料有 59,039 篇，那其實是測試集。全部是 293,316 篇（同一節前面的數字，也和 repo 相同）。
- **Life expectancy**：分數是和同一年的其他國家比，不是和自己的歷史比。

## 內容與數字的來源

除了 TextTrace，來源 repo 都在 `github.com/RaphaFang/`。每個專案的 `build_data.py` 寫明怎麼從來源重建資料。

| 專案 | 來源 repo | 出處 |
| --- | --- | --- |
| 首頁、Experience、Education | 無 | 使用者的履歷 PDF 與 `certification` 資料夾 |
| `reports` | `News-and-Market-Sentiment-Analytics` | 報告表 2 到 5；notebook 05、07、09 到 12 |
| `diabetes` | `sdu-ds-2026-fall`，`AML/kaggle/` | `nb3_final_gb.ipynb` 的參數重新訓練；`nb2_complete_process.ipynb`（模型比較）；`test_inspect.ipynb`（792／2,221 組） |
| `texttrace` | `AjayKumar-DS/TextTrace-AI-or-Human`（隊友的公開 repo，MIT，commit `c102499`） | 直接用 repo 裡訓練好的模型，只換存檔格式，62 篇文字的答案和原本一致。準確率由 `corpus_predictions.parquet` 重算，和報告一致。範例文字是公版書和 Claude 寫的，沒有放資料集裡的文字，因為裡面有真實郵件和新聞當事人 |
| `bodyfat` | `sdu-ds-2026-spring`，`817_statistic_modeling/project` | 用原始資料重算公式，和報告表 12 的測試案例一致 |
| `genes` | `sdu-ds-2026-spring`，`805_multivariate_statistical_analysis/team_project` | 報告表 2；重算的排序與分數；commit `485c440` |
| `kolding` | `hackathon_2026` | `koldi_Hack/`。使用者 2026-12-23 確認資料可以公開。使用者的部分是停車 |
| `lifeexpectancy` | `sdu-25-final-team-project` | 算法來自 `modules/siyu_analysis/core_func.py`。資料是 Gapminder v14，CC BY 4.0 |
| `bitcoin` | `Crypto-Insights` | 視窗計算規則來自 Flink 的 Java 程式。價格即時來自 Binance |
| `taipei` | `Taipei-Day-Trip--DONE` | `raw_data/taipei-attractions.json` 翻成英文。照片連到 Wikimedia Commons，不存在這裡 |

## 已知的問題

- Taipei 有 8 個景點的照片只是附近、部分或替代的地方，頁面上都有註明。只有 Tittot Glass Art Museum 用了完全不同的地方（新竹的玻璃博物館）。
- Taipei 的首頁圖片直接連到 Wikimedia Commons，作者和授權寫在圖下方。
- Bitcoin 的首頁圖是 2026-12-24 的 15 分鐘價格，不是即時的。圖下方有寫日期。
- 電腦上只在 Chrome 測過。使用者 2026-12-24 用自己的手機看過，回報都正常。電腦版 Safari、Firefox 和螢幕閱讀器還沒測。
- 換頁很快、電腦又很忙時，Chrome 的 console 偶爾有一則「ViewTransition opt-in disabled」。瀏覽器只是略過那次換頁動畫，不影響使用。
- 不存在的網址只顯示 `{"detail":"Not Found"}`，沒有自己的 404 頁。
- 分享用的預覽圖（`site/share/`）要等 `raphaelfang.com` 上線後，LinkedIn 才抓得到。上線後要實際貼一次網址確認。
- 來源 repo 的 README：`hackathon_2026`、`sdu-ds-2026-fall`、`sdu-ds-2026-spring` 沒有；`sdu-25-final-team-project` 是 GitHub 操作說明；`News-and-Market-Sentiment-Analytics` 只有標題和一張圖。雇主按 Code 會看到這些。 草稿在 `readmes/`，等使用者自己貼過去。其中 `sdu-25-final-team-project` 的程式缺資料檔，現在的 pandas 也跑不動，草稿裡已寫明。
- 還沒確認德國的伺服器連得到 Binance。連不到時頁面會說明，圖停在最後的價格。
- 只能跑一個 uvicorn worker，因為 DuckDB 檔一次只能有一個程式寫入。
- 玻璃邊緣的折射效果只有 Chromium 瀏覽器有，其他瀏覽器只有模糊和亮邊。
- `drafts/`、`media/`、`scripts/make_charts.py` 是舊版留下的，網站沒有用到。`drafts/` 裡的人名、專案和數字都是範例，不是真的。
- 這個 repo 公開之前，先決定 `drafts/`、`HANDOVER.md`、`CLAUDE.md` 要不要一起公開。

## 做過的決定

| 日期 | 決定 | 原因 |
| --- | --- | --- |
| 2026-12-23 | 首頁加上每個專案一頁 | 首頁可以快速看完，有興趣再點進去 |
| 2026-12-23 | 放棄第一版（彩色插圖風格） | 使用者覺得太像 AI 做的，不專業 |
| 2026-12-23 | 參考八個知名開發者與設計師的網站後，改成樸素版面 | 共同點是字少、欄位窄、灰字配深色連結 |
| 2026-12-23 | 另外做一個 iOS glass 版本，放在 `drafts/glass/` | 使用者想看 |
| 2026-12-23 | 首頁改用 glass 版本 | 使用者選的。卡片不用草稿的彩色底，因為規矩第 2 條不要大色塊 |
| 2026-12-23 | 加入 Kaggle 糖尿病預測比賽 | 使用者要求，拿過第一名 |
| 2026-12-23 | 導覽列在所有螢幕尺寸都放最下方 | 使用者要求 |
| 2026-12-23 | 不用框架，也沒有 build step | 直接開檔案就能看，之後容易改 |
| 2026-12-23 | 改用 FastAPI、每個專案一個 DuckDB 檔、Docker | 使用者要專案能實際操作，取代「不用框架」的決定 |
| 2026-12-23 | 依主題和依技術兩種排列，不做時間軸 | 年份已經寫在卡片上 |
| 2026-12-23 | 每個專案一個完整頁面，不再用首頁展開的卡片 | 互動內容需要空間，也有自己的網址 |
| 2026-12-23 | 刪掉 Stock Insights；Vocabulary trainer 和 Danish electricity trading 改成 Coming soon | 使用者決定 |
| 2026-12-23 | Bitcoin 用一個 Python 程式做簡化版，不跑 Kafka、Flink、ClickHouse、Grafana | 原架構太重。頁面上有說明原本的架構 |
| 2026-12-24 | hero 定案 | 使用者在手機上看過後要求 commit |
| 2026-12-24 | 每一頁都有分享用的預覽圖；來源 repo 的 README 草稿放在這個 repo 的 `readmes/` | 使用者要求。來源 repo 不能從這裡改動 |
| 2026-12-24 | TextTrace 的分工寫成：清理並合併資料、訓練偵測器、試 SmolLM2、參與版面 | 依 git 紀錄整理，使用者確認是自己實際做的 |
| 2026-12-24 | 加上 TextTrace，放在 Machine learning | 使用者要求。它偵測 AI 文字，但用的是字詞計數和 logistic regression，不是語言模型 |
| 2026-12-24 | 首頁加上可以互動的第一屏，原本的介紹移到 About | 使用者想要 fancy 一點、有簡單的 hover。用真實資料，不用裝飾性的背景動畫 |
| 2026-12-24 | 卡片不再用網頁截圖，改用一張圖只說一件事的簡圖；專案名稱放到最大，類別標題縮小 | 使用者覺得名稱不突出，截圖資訊太多 |
| 2026-12-24 | 首頁一排一張寬卡片 | 使用者看過一排兩個和一排一個後選的 |
| 2026-12-24 | 亮色改成米白色（底 `#eeebe3`、卡片 `#f6f5ee`） | 使用者給的截圖 |
| 2026-12-24 | 加左側目錄，手機不顯示 | 使用者要求 |
| 2026-12-24 | 首頁卡片不再有框中框，圖片直接接在卡片上 | 使用者覺得框太多 |
| 2026-12-24 | 年報改放 LLM，Bitcoin 改放 Data engineering。Data platforms 拆成 Data engineering 和 Web applications | 前兩個是使用者要求，拆分是跟著調整的 |
| 2026-12-24 | Bitcoin 的主圖不再畫預測，改在下面比較「實際變化」和「猜的變化」 | 兩條價格線疊在一起，看起來準得不合理。六小時的實測：模型平均差 6.56 美元，猜「不變」差 6.70，沿用最後成交價差 4.02，方向猜對約 57%。沒有用到未來資料 |
| 2026-12-24 | Genes 頁不放「更正報告」的段落，只用一個列點說明 | 使用者要簡單。p 值照報告表 2 顯示，並註明出自報告 |
| 2026-12-23 | Taipei 改成示範模式：沒有帳號、不收款、不收個人資料 | 公開網站不該收這些資料 |

設計草稿的預覽頁：
[兩種 plain 版面](https://claude.ai/artifact/3LwUbu5j1VxNdSUMdE1V6Y)、
[glass 版本](https://claude.ai/artifact/NFdMjLwz9PyV5tkMesy2Ag)

## 下一步

1. 使用者看過每一頁，確認文字和角色描述。
2. 回答上面的問題，特別是第 1、4 題。
3. 租好伺服器後，照 `README.md` 的步驟部署到 `raphaelfang.com`。
