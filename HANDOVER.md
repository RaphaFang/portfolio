# 交接入口：開新對話先讀這一頁

**最後更新：2026-12-23**

這一頁記錄：現在做到哪、決定了什麼、還有什麼沒決定。檔案說明看 [`README.md`](README.md)。

## 現在的狀態

- 網站第一版完成，用的是真實專案內容，版面是「plain split」（左邊固定名字與選單，右邊捲動）。
- 還沒有部署到公開網址。這個 repo 是 private。
- 私人預覽頁：https://claude.ai/artifact/9zsn2HxNgpamJZxt9ubVN7

## 規矩（使用者定的）

1. **不要改動任何來源 repo。** 一律另外下載一份，只讀，在這個 repo 裡工作。
2. 風格要樸素、專業，像真正的工程師網站。不要行銷口號、卡通插圖、大色塊。
3. 沒有前端的專案，用真實數據畫圖或畫流程圖，不要做假的畫面。
4. 網站上的數字都要能在來源 repo 找到，不能編造。

## 等使用者決定

| # | 問題 | 目前的做法 |
| --- | --- | --- |
| 1 | 使用者選的六個 repo 是哪些？ | 雲端環境裡存了六個，但對話看不到名稱。現在的專案是 Claude 自己挑的 |
| 2 | 顯示名字用 Si-Yu 還是 Raphael？ | 先用 Si-Yu Fang |
| 3 | 學位名稱與開始時間 | 先寫 Data Science, 2025 to now，從 repo 推測的 |
| 4 | 聯絡 email、工作經歷 | 網站上還沒有 |
| 5 | 設計選 plain 還是 glass？ | 先用 plain split。Claude 的建議：資料或後端職缺用 plain，前端或設計職缺用 glass |
| 6 | 網站語言：英文、中文或雙語？ | 先用英文 |

## 內容與數字的來源

來源 repo 都在 `github.com/RaphaFang/`。

| 網站上的專案 | 來源 repo | 數字與圖的出處 |
| --- | --- | --- |
| Danish electricity trading | `energy_trading_environment` | `FINDINGS_2026-08-28.md` §1.7、§2.5、§2.6、§2.9、§2.10；`HANDOVER.md` |
| Reading Danish annual reports | `News-and-Market-Sentiment-Analytics` | `report/tables/` 的準確率與時間表；notebook 01、11 |
| Stock Insights | `Stock-Insights--DONE` | README 與 `stock-spark/spark_file/` |
| Vocabulary trainer | `lang_db` | 圖是直接執行 `widget_srs/fsrs.py` 得到的 |
| Taipei Day Trip | `Taipei-Day-Trip--DONE` | 真實前端的截圖，只截上半部 |
| Other work | `Crypto-Insights`、`sdu-ds-2026-spring`、`sdu-25-final-team-project` | 各 repo 的 README、報告與程式 |

## 需要使用者檢查

- **「為什麼做這個專案」的文字**是 Claude 依照筆記寫的，不一定是使用者的原意。
- **`hackathon_2026` 沒有放進網站**：使用者在裡面只有一次初始設定的 commit。如果有其他貢獻，再補上。

## 已知的問題

- Taipei Day Trip 的景點照片來自 `travel.taipei`，該網站擋自動下載，所以截圖沒有照片。需要使用者自己截一張完整的圖。
- 2026-12-23 從雲端連不到 `raphaelfang.com`，所以網站沒有放 live demo 連結。
- `drafts/` 裡的人名、專案和數字都是範例，不是真的。
- 這個 repo 或網站公開之前，先決定 `drafts/`、`HANDOVER.md`、`CLAUDE.md` 要不要一起公開。

## 做過的決定

| 日期 | 決定 | 原因 |
| --- | --- | --- |
| 2026-12-23 | 首頁加上每個專案一頁 | 首頁可以快速看完，有興趣再點進去 |
| 2026-12-23 | 放棄第一版（彩色插圖風格） | 使用者覺得太像 AI 做的，不專業 |
| 2026-12-23 | 參考八個知名開發者與設計師的網站後，改成樸素版面 | 共同點是字少、欄位窄、灰字配深色連結 |
| 2026-12-23 | 另外做一個 iOS glass 版本，放在 `drafts/glass/` | 使用者想看，尚未決定要不要用 |
| 2026-12-23 | 不用框架，也沒有 build step | 直接開檔案就能看，之後容易改 |

設計草稿的預覽頁：
[兩種 plain 版面](https://claude.ai/artifact/3LwUbu5j1VxNdSUMdE1V6Y)、
[glass 版本](https://claude.ai/artifact/NFdMjLwz9PyV5tkMesy2Ag)

## 下一步

1. 拿到第 1 題的答案，換上正確的專案。
2. 補上名字、學位、email 和工作經歷。
3. 選定設計。
4. 部署到公開網址。
