# 交接入口：開新對話先讀這一頁

**最後更新：2026-12-29**

這一頁記錄：現在做到哪、決定了什麼、還有什麼沒決定。怎麼跑、檔案在哪看 [`README.md`](README.md)，專案資料夾的規則看 [`projects/README.md`](projects/README.md)。這一頁的路徑都從 `siyu/` 算起；部署、Caddy、Docker Compose 和 GitHub Actions 是兩個人共用的，在 repo 最外層，看 [`../README.md`](../README.md)。

## 現在的狀態

- 網站是一個 FastAPI 服務，加上純 HTML、CSS、JavaScript 的頁面。每個專案一個資料夾 `projects/<id>/`，有自己的頁面、API 和 DuckDB 檔。Taipei 因為要寫入訂單，另外用 SQLite。
- 列出 11 個專案：9 個可以點進去操作，2 個是灰色的 Coming soon（Danish electricity trading、Vocabulary trainer）。
- 首頁可以切換「依主題」「依技術」或「依年份」排列，左側目錄也有同樣的三個按鈕，兩邊會一起換。內容依使用者的履歷（2026-07-02 版）。
- 主題有五類：LLM、Machine learning、Data engineering、Web applications、Statistics。在 `site/projects.js` 的 `topics`。
- 視窗寬 960px 以上，左邊有固定的目錄。手機沒有。每一頁右上角可以切換亮暗，會記住選擇，沒選過就跟系統。兩者都在 `site/shared/shell.js`。
- 全站字型是 Inter 5.3.2（SIL Open Font License），檔案在 `site/shared/fonts/`，由網站自己提供，不連 Google。設定在 `site/shared/fonts.css`。平常只載入一個 73 KB 的檔案，有 ş、ł 這類字母時才載入第二個。Taipei 和 Kolding 的原版頁面也用同一份。
- 首頁依主題排列時，一排一張寬卡片，文字在左、圖在右。
- 首頁第一屏是名字、一份清單和一群點（`site/hero.js`）。滑鼠移到清單裡的詞，點會排成那個專案的真實資料。寬螢幕全部置中，點在中間，清單在下面分三欄（使用者從三種排法選的）；手機點在上、清單在下，手指才不會擋住圖。手機第一次點是切換，再點一次才打開專案。
- 卡片的圖在 `site/covers.js`，由 `scripts/make_covers.py` 用各專案的真實資料畫出來，一張圖只說一件事。
- 每個專案頁的標題右邊有月份和年份（`site/projects.js` 的 `date`，月份用英文縮寫），首頁卡片也用同一個日期。手機上放在標題下面。
- 有 PDF 報告的專案（reports、texttrace、bodyfat、genes、lifeexpectancy），日期右邊有 PDF 按鈕。課程專案在標題下寫明是哪門課（`site/projects.js` 的 `course`）。課名都從使用者的課程講義確認過。
- 三個專案頁有一個截圖區塊，點下去會到完整的原版頁面：Taipei 在 `/tdt/v1/`，Kolding 在 `/projects/kolding/original/`，TextTrace 在 `/projects/texttrace/full.html`。三個原版頁面的最上面都有一條列可以回到專案頁。
  - Taipei：專案頁不再有自己的示範，直接點進原本的介面。伺服器程式只剩 `projects/taipei/original.py`。介面由 `projects/taipei/build_original.py` 從來源 repo 產生。登入、付款都是示範，不收任何個人資料。`/tdt/v1/` 也是舊 README 裡那個失效的網址，上線後會重新可用。
  - Kolding：使用者本機 `refactored_v2` 的靜態版，由 `projects/kolding/build_original.py` 產生。沒有 AI 聊天、Google 表單和市政府標誌。
  - TextTrace：`full.html` 和 `page/full/` 是專為這個網站重做的完整版，用 FastAPI 加 Plotly.js，不再需要第二個 Docker 服務。七個視窗可以拖曳、縮放、開關，在一個視窗選字，其他視窗會一起標示。手機上視窗直排，不能拖曳。視窗的程式在 `page/full/windows.js`，圖表在 `charts.js`，連動在 `links.js`，說明文字在 `views.js`。使用者 GitHub 上的 `TextTrace` 維持 Streamlit，不要改。
    - 和 Streamlit 版比過：248 篇文字（44,505 個字）每個字後的答案最多差 0.00005，672 種篩選組合的準確率表和錯誤數完全相同。
    - 唯一刻意不同的地方：網站在 AI 機率 50% 以上就說是 AI，和測試結果用同一條規則。原版是取五個答案裡機率最高的一個。240 篇 SIG 範例裡有 11 篇結果不同（50% 規則對 228 篇，原版規則對 222 篇）。視窗的說明有寫。
    - 原版的「隨機 SIG 文字」按鈕換成網站自己的三篇範例，因為資料集裡有真實郵件和新聞當事人。
  - Plotly 3.3.0 在 `site/shared/plotly.min.js`（4.8 MB，壓縮後約 1.5 MB），只有 TextTrace 完整版和 Kolding 原版會載入。專案頁不用 Plotly。
- 網址打錯時會看到自己的 404 頁（`app/not_found.html`），列出九個可以打開的專案。`/api/` 和缺少的檔案仍然回傳 JSON。專案網址結尾少了 `/` 會自動轉過去。檔案不能叫 `site/404.html`，否則 StaticFiles 會連 API 和圖片都回傳那一頁。
- 用 Docker 打包，`docker-compose.yml` 有本機和伺服器兩種跑法，伺服器用 Caddy 處理 HTTPS。
- **色調和第一屏（2026-12-25 使用者定案，2026-12-26 和 TextTrace 重做一起合併到 main，merge commit `2db9397`）**：整站是黑白，圖表的第二個顏色是紅色，設定都在 `site/shared/base.css` 最上面。靈感是 A24 片頭：首頁的名字、選到的詞和點，邊緣有紅、黃、青、藍的色散，點移動時會拖出光束（`site/hero.js`）。只借用色散的原理，沒有用 A24 的標誌或字型。名字本身是一層純黑或純白的字，紅藍色邊是放在後面的兩份副本。不要改回用混色模式疊出黑色：瀏覽器用螢幕的色域混色，在 P3 廣色域螢幕（例如 Mac 內建螢幕）會變成紫紅色。說明文字提到顏色時要寫 red，不要再寫 orange 或 blue。
  - 網站圖示是黑底白字。分享預覽圖（`site/share/`）是深色版。
- **已上線：https://siyu.all-at-once.here 。** 2026-12-27 從主網域搬過來，主網域和 `www` 暫時轉到這裡。Caddy 自己申請和更新 HTTPS 憑證，直接打伺服器 IP（`http://193.182.132.162`）的人也轉到網域，規則在 `Caddyfile` 最下面，已生效。`https://` 加 IP 打不開是正常的，因為憑證只給網域。網站本身沒有用到任何 AWS 服務。這個 repo 是 private。
- **網域是 `all-at-once.here`**（使用者 2026-12-26 買的，DNS 在 Cloudflare，免費方案）。`@`、`www`、`siyu` 和 `wu` 都指到伺服器，設成 DNS only（灰色雲），HTTPS 由 Caddy 負責。`.here` 整個網域尾碼在瀏覽器的 HSTS 預載名單裡，所以瀏覽器只會用 HTTPS 開，憑證失效時網站就打不開。舊網域 `raphaelfang.com`（GoDaddy 註冊，到 2027-06-22，nameserver 在 AWS Route 53）網站不再使用。
- **這個 repo 由兩個人共用**（2026-12-27）：作品集全部在 `siyu/`，yy（Lexi Wu）的網站在 `wu/`，2026-12-27 上線，有自己的容器。`wu/app/shared/` 是這個網站外觀檔的副本，改了 `site/shared/` 或 `site/hero.js`，yy 要跑 `wu/scripts/copy_look.sh` 才會跟著變。最外層只有共用的 `docker-compose.yml`、`Caddyfile`、`.github/`、`scripts/deploy.sh`、`README.md` 和 `CLAUDE.md`。`scripts/deploy.sh` 不能搬，伺服器的部署鑰匙寫死了這個位置。
- **網域由兩個人共用**：`siyu.` 是這個作品集，`wu.` 是 yy 的網站。主網域本身要做成兩人的入口頁還是別的，還沒決定。compose 的服務名稱就是名字（`siyu`，以前叫 `app`），`Caddyfile` 一個網站一段。怎麼加第二個網站寫在 `../README.md`。
- 伺服器是 Webdock，Ubuntu 24.04、x86、1.6 GB 記憶體、14 GB 硬碟、2 GB swap（`/swapfile`，swappiness 10）。2026-12-29 使用者移除了預裝的 Nginx、MariaDB、MongoDB、PHP、phpMyAdmin、Node.js、Redis、Memcached、certbot 和 snap，並 mask 了 `fwupd`、`multipathd`、`udisks2`、`ModemManager`。要留著的是 `lxd-agent`（Webdock 管理用）、`fail2ban`、`unattended-upgrades`。清完重開機，兩個網站和 swap 都自己恢復，用了 637 MB 記憶體；跑幾天後容器會多用一些。硬碟用了 5.7 GB。SSH 只接受鑰匙，外面只開 22、80、443。Webdock 圖上的 CPU 約 17%，但伺服器上量到 95% 以上是閒置的，原因不明，不是網站造成的。部署方式：伺服器用唯讀的 deploy key 從 GitHub 抓 `main`，在伺服器上建 image，放在 `~/project/portfolio`。步驟在 `../README.md`。
- **自動部署**：`.github/workflows/deploy.yml` 在每個 PR 跑測試，合併到 `main` 後測試通過就登入伺服器跑 `scripts/deploy.sh`。只改 `.md` 不會觸發。登入用專用的鑰匙，伺服器限制它只能做部署。私鑰放在 GitHub 的 secret `DEPLOY_KEY`，由使用者設定。2026-12-26 第一次自動部署成功（PR #7），從合併到上線約兩分鐘。

## 規矩（使用者定的）

1. **不要改動任何來源 repo。** 一律另外下載一份，只讀，在這個 repo 裡工作。
2. 風格要樸素、專業，像真正的工程師網站，按鈕和版面用蘋果風格。不要行銷口號、卡通插圖、大色塊。
3. 網站上的數字都要能在來源找到，不能編造。示範是簡化版或模擬資料時，頁面上要寫明。
4. 完全不能互動的專案，把 PDF 的重點做成頁面。
5. 不設 Other work，每個專案都要能單獨展示。
6. 手機版的底部導覽列，位置照 iPhone 的 App Store：離螢幕底部和左右各 21px，高 62px。不要再另外加上安全區的高度。設定在 `site/shared/base.css` 的 `.dock`。

## 等使用者決定

| # | 問題 | 目前的做法 |
| --- | --- | --- |
| 1 | 雲端是哪一家、什麼規格？ | 使用者選了 Webdock 最小的方案，已開好。2026-12-26 起只剩一個容器。在本機的 Docker（arm64）裡，剛啟動並讀過 20 篇長文後約 210 MB 記憶體，跑久了量過 260 到 370 MB，映像檔 438 MB。拿掉的 TextTrace Streamlit 容器原本約 215 MB 記憶體、573 MB 映像檔。2026-12-26 從外面測伺服器：頁面約 0.07 秒，TextTrace 讀 1,500 字約 0.35 秒 |
| 2 | 要不要放 email？ | 網站只放 LinkedIn 和 GitHub。首頁的 CV（`site/cv.pdf`）有 email，使用者 2026-12-26 決定保留，方便雇主聯絡。電話已真正刪除，不是蓋住 |
| 3 | 報告裡隊友的名字能不能公開？ | 使用者決定用「Anonymous teammate 1」這類佔位。Genes、Life expectancy、TextTrace 的 PDF 都已改好，email 和學號都刪掉。TextTrace 報告裡的 repo 網址改成使用者的 fork。原檔沒動 |
| 4 | Bitcoin 接下來的方向 | 已做好「離均線異常遠時提醒」。提醒只在網站上，`Crypto-Insights` 沒有改 |
| 5 | 來源 repo 的 README | 使用者 2026-12-25 已把 `short-readme`（`sdu-25-final-team-project`）和 `finished-dashboard`（`hackathon_2026`）合併到 main，之後又自己調整了 `hackathon_2026` 的 README。其他四份（annual-reports、diabetes、body-fat、genes）使用者同一天自己貼上去，已逐份比對，內容和 `readmes/` 的草稿相同。這一項完成 |
| 6 | TextTrace 自己的 repo | 已推到 `si-yu-fang/TextTrace` 的 main（commit `c554a8b`）。使用者同意改載入模型的方式，所以 `models/classifier.py` 改用 numpy，另外加了 `models/detector.npz` 和 `scripts/pack_detector.py`。隊友其他的程式和 README 都沒動，README 裡列的模型檔名還是舊的。網站的 Code 連結用這個 fork。使用者 2026-12-26 決定：GitHub 上的維持 Streamlit，不再改動；FastAPI 加 Plotly 的版本只放在這個 repo |
| 7 | 論文要不要也放一張 Coming soon 卡片 | 目前只寫在 About 和 Education |
| 8 | CV 要更新 | 網站上用的是 2026-07-02 版，和網站有三處不同：論文寫電力市場的多代理系統（網站是 AI control）、Crypto-Insights 寫到 01/2026（網站是 2025 年 8 月到 10 月）、Kolding 寫 05/2026（網站是 May 2025）。也沒有 TextTrace 和 Kaggle 第一名。使用者更新後，執行 `python scripts/make_cv.py 新的CV.pdf` |

## 和報告不一致的地方

使用者面試前要知道。Genes 的兩點網頁上只簡單帶過，其他都寫在網頁上。

- **Genes，PI3K 的 p 值**：報告表 2 寫 0.0380（顯著），但一萬次排列的存檔是 0.0586（不顯著）。存檔在 `sdu-ds-2026-spring` 的 commit `485c440`，`all_pathways_results_10000.csv`。0.038 和 `main.R` 註解裡的舊結果相同。
- **Genes，T² 為什麼顯著**：報告說是基因太多造成的假象。但 p 值已經把基因數算進去了；打亂分組後只有 4% 的隨機基因組顯著。這個檢查是為網頁另外做的，不在報告裡。使用者決定網頁上只寫一個列點：報告的原因，加上「兩群病人很多基因都不同」是另一個可能原因。
- **年報，時間**：報告的 2.1 小時沒有算進搜尋段落的 43 分鐘（notebook 05）。
- **年報，引文**：94 到 97% 只適用一般報告，長報告是 62 到 75%（notebook 12）。
- **Kolding，停車佔用率是模擬的**：每天從 15% 開始，加上估計車輛的 40%，停 2 到 6 小時。這些是假設，沒有用真實停車資料校正。那次停車場讀數只用了車位數，沒有用當時停了幾台；人流和尖峰時間也沒有進到停車模型，尖峰是感測器資料算出來的。使用者記得有用到，但 notebook 裡沒有，所以網頁沒有寫。算法在使用者本機的 `Kolding Hackathon 2026/all_ipy/packup.ipynb` 和 `street.ipynb`，現在也在公開的 repo 裡（2026-12-25 已合併到 `hackathon_2026` 的 main，在 `parking_model/`）。
- **TextTrace，資料量**：報告第 3 節寫整份資料有 59,039 篇，那其實是測試集。全部是 293,316 篇（同一節前面的數字，也和 repo 相同）。
- **Life expectancy**：分數是和同一年的其他國家比，不是和自己的歷史比。

- **Kaggle**：使用者 2026-12-24 給的排行榜截圖：DSK807-AML-2026 Assignment 1，Private leaderboard 第一名，0.76304，第二名 0.76281。排行榜上是三人隊，使用者說全部自己做，所以網頁寫「Team of three. I did the modelling.」。交出去的 `submission_v18_GB.csv` 用同樣的參數和全部 53,019 筆重新訓練，17,673 個答案完全相同。網頁上的模型只用 90% 訓練，留 5,302 筆測試。截圖有隊友名字，沒有放上網站。

## 內容與數字的來源

來源 repo 都在 `github.com/si-yu-fang/`。每個專案的 `build_data.py` 寫明怎麼從來源重建資料。

| 專案 | 來源 repo | 出處 |
| --- | --- | --- |
| 首頁、Experience、Education | 無 | 使用者的履歷 PDF 與 `certification` 資料夾 |
| `reports` | `News-and-Market-Sentiment-Analytics` | 報告表 2 到 5；notebook 05、07、09 到 12 |
| `diabetes` | `sdu-ds-2026-fall`，`AML/kaggle/` | `nb3_final_gb.ipynb` 的參數重新訓練；`nb2_complete_process.ipynb`（模型比較）；`test_inspect.ipynb`（792／2,221 組） |
| `texttrace` | `si-yu-fang/TextTrace`（fork 自隊友的公開 repo `AjayKumar-DS/TextTrace-AI-or-Human`，MIT，commit `c102499`） | 直接用 repo 裡訓練好的模型，只換存檔格式，62 篇文字的答案和原本一致。準確率由 `corpus_predictions.parquet` 重算，和報告一致。範例文字是公版書和 Claude 寫的，沒有放資料集裡的文字，因為裡面有真實郵件和新聞當事人 |
| `bodyfat` | `sdu-ds-2026-spring`，`817_statistic_modeling/project` | 用原始資料重算公式，和報告表 12 的測試案例一致 |
| `genes` | `sdu-ds-2026-spring`，`805_multivariate_statistical_analysis/team_project` | 報告表 2；重算的排序與分數；commit `485c440` |
| `kolding` | `hackathon_2026` | `koldi_Hack/`。使用者 2026-12-23 確認資料可以公開。使用者的部分是停車 |
| `lifeexpectancy` | `sdu-25-final-team-project` | 算法來自 `modules/siyu_analysis/core_func.py`。資料是 Gapminder 2024 年 3 月 5 日的版本（commit `11068e35`），CC BY 4.0。它有 196 國，原檔 194 國少了香港和台灣：notebook 存下的 160 個數字和 184 國名單全部相符，原始程式也能用它跑完 |
| `bitcoin` | `Crypto-Insights` | 視窗計算規則來自 Flink 的 Java 程式。價格即時來自 Binance |
| `taipei` | `Taipei-Day-Trip--DONE` | `raw_data/taipei-attractions.json` 翻成英文。照片連到 Wikimedia Commons，不存在這裡 |

## Bitcoin 警示的設定

規則在 `projects/bitcoin/alerts.py`。頁面上的測試數字由 `python -m projects.bitcoin.study` 算出，存在 `projects/bitcoin/page/study.json`。

- 每分鐘一個價格（由 10 秒的平均合成），一小時的移動平均，「平常的距離」看過去七天，超過 3 倍就提醒。
- 用 233 天的資料比過 15 分鐘、1 小時、4 小時：每天各約 2.5、1.6、0.8 次。提醒後一小時的波動中位數是 0.35%、0.38%、0.44%，平常是 0.19%。
- 「平常」看七天比看一天好：在前後兩半資料裡，警示後的波動都更明顯。
- 警示後繼續往同方向走的只有 48%，和丟硬幣一樣。所以頁面只說「市場很忙」，不說會漲或會跌。

## 移動平均的測試

2026-12-24，Binance BTCUSDT 的每分鐘資料，120 天（價格跌 36%）。這是決定方向之前的探索，沒有放上網站。

| 玩法 | 結果 |
| --- | --- |
| 短均線高於長均線就持有，每次交易 0.1% 手續費 | 六種長度組合扣掉手續費後全部虧損，19% 到幾乎歸零。同期一直持有約虧 36% 到 38% |
| 離均線越遠，之後越會拉回 | 相關係數都在正負 0.06 以內，幾乎沒有訊號 |
| 價格離 60 分鐘均線超過平常距離的 3 倍時提醒 | 每天約 2.3 次。提醒後一小時的波動中位數 0.42%，平常是 0.21%。但往哪個方向走看不出來（57% 往回） |
| 一次買完和分批買，跟那一小時的均價比 | 平均差距 0.22%，分四次買降到 0.08% |

## 已知的問題

- Taipei 有 8 個景點的照片只是附近、部分或替代的地方，頁面上都有註明。只有 Tittot Glass Art Museum 用了完全不同的地方（新竹的玻璃博物館）。
- Taipei 的首頁圖片直接連到 Wikimedia Commons，作者和授權寫在圖下方。
- Bitcoin 的首頁圖是 2026-12-24 的 15 分鐘價格，不是即時的。圖下方有寫日期。
- 電腦上只在 Chrome 測過。使用者 2026-12-24 用自己的手機看過，回報都正常。電腦版 Safari、Firefox 和螢幕閱讀器還沒測。
- 換頁很快、電腦又很忙時，Chrome 的 console 偶爾有一則「ViewTransition opt-in disabled」。瀏覽器只是略過那次換頁動畫，不影響使用。
- 分享用的預覽圖（`site/share/`）網址換成 `siyu.all-at-once.here` 後，還沒實際貼到 LinkedIn 確認。
- 九個專案的來源 repo 都有 README 了（2026-12-25）。Kolding 的 README 寫 May 2026，網站寫 May 2025。`bodyfat` 的資料檔（`examdata.csv`、`examdata2.csv`）在使用者本機的 `SDU-2026-spring/817_statistic_modeling`，是課程提供的資料，不公開。README 草稿和網頁都寫明由課程提供。
- `hackathon_2026` 的 Getty 圖庫照片（`koldi_Hack/frontend/assets/forecast_banner.jpg`）已從 main 刪掉，原本的位置改成純色。舊 commit 裡仍然有，使用者說沒關係。同一個資料夾還有幾張來源不明的照片沒處理。
- GitHub 上的 TextTrace（Streamlit）從 `c554a8b` 起也用 Inter，字型檔在 fork 的 `static/`，不連 Google。Inter 比原本的 Source Sans 寬，所以在 `visuals/shared/css.py` 縮成 92%。
- Taipei 原版的來源 repo 仍有密碼存明文、價格由瀏覽器送出的問題。使用者決定先不處理。網站上的版本沒有這兩個問題。
- 伺服器（丹麥）連得到 Binance，2026-12-26 確認過，價格是即時的。連不到時頁面會說明，圖停在最後的價格。
- 只能跑一個 uvicorn worker，因為 DuckDB 檔一次只能有一個程式寫入。
- 玻璃邊緣的折射效果只有 Chromium 瀏覽器有，其他瀏覽器只有模糊和亮邊。
- 2026-12-26 掃描過所有分支的每個檔案版本（503 個）、PDF、DuckDB 和圖片資訊：沒有密碼、金鑰、電話或身分證號。個人資料只有 email：在 git commit 的作者欄位，和 `site/cv.pdf`。
- 這個 repo 公開之前，先決定 `HANDOVER.md`、`CLAUDE.md` 要不要一起公開。舊的 `drafts/` 已刪除，但 git 歷史裡還在，裡面的人名和數字都是範例。

## 做過的決定

| 日期 | 決定 | 原因 |
| --- | --- | --- |
| 2026-12-29 | 兩個網站維持各自一個容器，不合併 | 實測合併只省約 30 MB 記憶體，卻會讓一邊出錯時兩個網站一起停 |
| 2026-12-29 | 伺服器不重裝成更小的 Ubuntu，只移除用不到的套件，加 2 GB swap | 重裝會清空整台。MariaDB 停用後又自己跑起來，用了 260 MB，所以直接移除 |
| 2026-12-27 | 作品集的所有檔案搬進 `siyu/`，最外層只留共用的 | 使用者要求，這樣 yy 的東西不會混進來。`app/` 也搬進去，因為它是作品集自己的主程式 |
| 2026-12-27 | 每個網站用自己的子網域，不用 `/siyu` 這種路徑 | 使用者同意。網站的連結都從 `/` 開始，用路徑要改很多地方，兩個網站也會互相影響 |
| 2026-12-27 | 主網域和 IP 的轉址都用暫時的（302） | 瀏覽器會記住永久的轉址，以後主網域放入口頁時，來過的人會看不到 |
| 2026-12-27 | 分支名稱用人名開頭：使用者是 `siyu/`，yy 是 `yyw/`。短分支，做完開 PR 合併到 `main` | 使用者決定。不用長期的個人分支，也不用中間的 `root` 分支 |
| 2026-12-27 | GitHub 連結改成新帳號 `si-yu-fang` | 使用者把帳號從 `RaphaFang` 改名。舊的 repo 網址還會轉址，但個人頁 `github.com/RaphaFang` 變成 404。`site/cv.pdf` 只換了連結，看得到的文字還是舊名字，要等使用者更新履歷再重做。四份報告 PDF 維持原樣，因為裡面的 repo 網址還會轉址。伺服器上的 git remote 也要換 |
| 2026-12-27 | 手機版導覽列降低到和 App Store 一樣的位置，以後的手機版面也照這個 | 使用者給了 App Store 截圖當範本。原本多加了 34px 的安全區，浮得太高。只在 Chrome 裡模擬 iPhone 安全區測過，還沒在真的 Safari 上看 |
| 2026-12-26 | 合併到 `main` 就自動部署，用 GitHub Actions | 使用者要求，不想每次登入伺服器 pull 再重建 |
| 2026-12-26 | HTTPS 由 Caddy 負責，Cloudflare 只管 DNS。打 IP 的人轉到網域 | 從訪客到伺服器全程加密，也不用綁在 Cloudflare。沒有這條規則時，Caddy 會把 IP 轉到 `https://` 加 IP，那裡沒有憑證，會出錯 |
| 2026-12-26 | 改用新網域 `all-at-once.here`，DNS 在 Cloudflare | 使用者新買的，取代把 `raphaelfang.com` 的 DNS 搬回 GoDaddy 的計畫 |
| 2026-12-26 | 先用 IP 上線，網域之後再接。不再依賴 AWS | 使用者決定 |
| 2026-12-26 | 伺服器從 GitHub 抓 `main`，自己建 image | 使用者決定。也試過從 Mac 用 SSH 直接傳 image 的腳本（`scripts/deploy.sh`，在 commit `d48456c`），沒有採用 |
| 2026-12-26 | 首頁第一屏加 CV 按鈕，放在名字和說明下面 | 使用者要求。放進 repo 前先拿掉電話，因為 git 會留住每個舊版本。email 保留 |
| 2026-12-26 | 所有專案放在同一個 FastAPI 容器，符合五個條件之一才拆出去。條件寫在 `projects/README.md` | 使用者問以後專案變多時這樣好不好，看過實測後同意。小專案載入時各多 0 到 10 MB 記憶體，TextTrace 約 100 MB，整個網站約 295 MB |
| 2026-12-26 | TextTrace 完整版在這個 repo 用 FastAPI 加 Plotly.js 重做，拿掉 Streamlit 容器 | 使用者決定，取代 2026-12-24「維持 Streamlit」的決定。整個網站只剩一個容器。GitHub 上的 TextTrace 不動 |
| 2026-12-25 | 刪掉 `drafts/`、最外層的 `media/`、`scripts/make_charts.py`、`scripts/stock-diagram.html`，和四條已合併的分支（`interactive-site`、`finished-dashboard`、`short-readme`、`main-0svo46`） | 使用者同意。網站沒有用到。要找舊檔案，看 commit `8102956` |
| 2026-12-25 | 加上自己的 404 頁 | 使用者同意。原本只顯示一行程式碼，`/projects/diabetes` 這種少了結尾 `/` 的網址也會打不開 |
| 2026-12-25 | 全站改用 Inter，字型檔放在 repo 裡 | 使用者要好閱讀、能打包上雲端的字型。原本用系統字型，每台電腦看起來不一樣。實際頁面比過 Atkinson Hyperlegible Next（數字 0 有斜線，數字多的頁面看起來亂）、Source Sans 3（同樣字級看起來偏小）和 Inter |
| 2026-12-25 | 第一屏的句子改成直列的清單，放在點的左邊，名字放大 | 使用者喜歡動畫，但覺得文字排列太簡單。比過三種：清單在左、清單在圖下面分三欄、名字佔滿整個寬度。清單在左時，滑鼠往下移就能連續看完每個圖 |
| 2026-12-25 | Kolding Pulse 列在 2025（May 2025） | 使用者看過不一致的地方後決定。commit 是 2026-05-22 到 27，履歷寫 05/2026，頁面上的資料日期是 2026 年 2 月到 5 月，這些都沒改。原版頁面最上面的列拿掉了年份 |
| 2026-12-25 | Bitcoin 頁刪掉 Live price，警示放最上面，算法放在它下面 | 使用者決定。10 秒平均仍在伺服器上計算，再合成每分鐘的價格。瀏覽器現在每分鐘更新一次 |
| 2026-12-25 | Diabetes 的結果先顯示 Yes 或 No，分數放在下面 | 使用者原本的輸出就是 Yes／No。50% 的界線在 `nb2_complete_process.ipynb` 測過（0.30 到 0.70，0.50 的正確率最高，0.7576） |
| 2026-12-25 | Kolding 頁先說明專案，再說明使用者的部分，然後才是模擬 | 使用者要求。原本頁尾的「Who did what」併到這裡 |
| 2026-12-25 | Life expectancy 改列在 2025（Dec 2025） | 使用者要求。主要的 commit 在 2025 年 12 月，最後的修改到 2026-01-08 |
| 2026-12-25 | 兩個 Coming soon 的專案改列在 2027 | 使用者要求 |
| 2026-12-25 | 日期移到標題右邊，月份用縮寫 | 使用者要求 |
| 2026-12-25 | 第一屏改成全部置中，整站改成黑白加色散邊緣 | 使用者覺得原本的第一屏不和諧，喜歡 A24 片頭的色調。從三種排法選了第三種 |
| 2026-12-25 | 首頁的名字改成純色字加兩份色邊，不再用三色混色 | 使用者發現名字在 Mac 內建螢幕是洋紅色，在外接螢幕是黑色。用 P3 色域重現：原本是 (88, 50, 68)，改完在兩種色域都是 (0, 0, 0) |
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
| 2026-12-24 | Bitcoin 刪掉「猜下一個價格」，改成異常波動提醒 | 使用者決定。提醒用一小時均線，理由見「Bitcoin 警示的設定」 |
| 2026-12-24 | Diabetes 和 body fat 在 Try it 之前放上完整的計算 | 使用者要求。糖尿病模型是 200 棵樹相加，不是一條公式，所以顯示加總的過程，也能看每一棵樹問了什麼 |
| 2026-12-24 | Life expectancy 預設丹麥，兩種分數改名為「Change in one year」和「10-year average」 | 使用者要求預設丹麥，也看不出原本兩個名稱的差別。兩種都在使用者原本的 `core_func.py` 裡 |
| 2026-12-24 | TextTrace 和 Kolding 的標題改成「A glimpse」和「The real project」 | 使用者要求。拼字和標點依其他標題的寫法調整 |
| 2026-12-24 | 首頁和左側目錄加上依年份排列 | 使用者要求，取代「不做時間軸」的決定 |
| 2026-12-24 | TextTrace 不再安裝 scikit-learn、scipy、joblib、matplotlib，模型改用 numpy 計算 | 使用者同意改載入方式。240 篇文字、70,998 個答案沒有一個改變，最大差距 0.000003，來自 float32 的精度 |
| 2026-12-24 | TextTrace 維持 Streamlit，只縮小映像檔：拿掉 app 沒用到的 pyarrow、altair、pydeck，資料檔改用 fastparquet 讀 | 使用者要更小更輕。40 篇文字的答案和準確率表都和原本完全相同。也試過 Alpine，再小 130 MB，但要從原始碼編譯 scikit-learn，不值得 |
| 2026-12-24 | Taipei 頁拿掉自己做的示範，只留原版介面的入口 | 使用者覺得不用呈現兩次 |
| 2026-12-24 | Kolding 的第一段改名為「The part I worked on: parking simulation」，加上「How I simulated a parking day」，停車場只先顯示五個，「What counts as normal」移到「What was really counted」下面 | 使用者要求。使用者原本提議叫 detector，但它是估算，沒有偵測車位 |
| 2026-12-24 | 標題旁加 PDF 按鈕，標題下加課程名稱 | 使用者要讓人看到報告是真的 |
| 2026-12-24 | 專案頁加上完整原版的截圖入口，放在原本的區塊裡 | 使用者要求 |
| 2026-12-24 | 論文改成 AI control。electricity trading 是個人專案，不再寫成論文 | 使用者要我查記憶，2026-12-08 的紀錄是這個題目 |
| 2026-12-24 | Bitcoin 的時間改成 2025 年 8 月到 10 月 | 使用者說之後幾乎沒做，commit 也停在 2025-10-03。履歷還寫到 2026 年 1 月，要一起改 |
| 2026-12-24 | Genes 寫成幾乎全部是使用者做的，並說明教授給了很多現成的程式 | 使用者說的 |
| 2026-12-24 | 年報的 csv 和 parquet 混用、寫死的路徑都不改 | 使用者決定 |
| 2026-12-24 | 網站執行時不用 scikit-learn，糖尿病和 TextTrace 改用 numpy 算 | 映像檔從 760 MB 降到 427 MB。和原本的程式比過，2 萬組問卷答案相同，42 段文字最多只差小數第四位。scikit-learn 只留在 `requirements-dev.txt`，給 `build_data.py` 用 |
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
2. 回答上面的問題，特別是第 1 題。
3. 把網址貼到 LinkedIn，確認預覽圖和文字都正確。
