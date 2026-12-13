# 27 POKER V0.9.1 — latest development snapshot / deployment candidate

免費、不可兌現、不可轉換為真實貨幣的虛擬點數遊戲。這是可提交 GitHub 的完整原始碼候選版，不是 N8/WPT 同等的已驗收 V1.0。

## 現有 Render 服務部署

不要重新建立已設定好的 PostgreSQL、Key Value 或 Web Service。解壓縮 ZIP，將內容直接放入 GitHub repository 根目錄（package.json 在根目錄）。

- Runtime: Node / Node 24
- Branch: main
- Build: `npm install --no-audit --no-fund && npm run build`
- Pre-deploy: 免費方案留空；若支援可用 `npm run db:migrate`。啟動時會執行 schema 建立。
- Start: `npm start`
- Health Check: `/healthz`
- Instances: **1**
- Auto Deploy: On Commit
- Environment: `.env.example` 為範例。沿用 Render 已設定的真實 `DATABASE_URL`, `REDIS_URL`, `APP_ORIGIN`, `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `SESSION_SECRET`, `SECURE_COOKIE=1`, `NODE_ENV=production`, `WELCOME_CREDITS=0`。不要把密碼上傳至 GitHub。APP_ORIGIN 須與實際網址相同。
- `render.yaml` 是參考 blueprint；既有服務不要再匯入建立重複資源。免費方案可能休眠，正式營運需另行評估。
- `PORT` 由 Render 提供。資料庫和 Key Value 須同一工作區及區域。

## 執行與驗收

1. `npm install --no-audit --no-fund`
2. `npm run build`
3. `npm test`（使用隔離的本機 JSON 測試資料，與正式資料庫無關）
4. 本機可設定 `ADMIN_PASSWORD` 至少 12 字元、`WELCOME_CREDITS=0`、`NODE_ENV=development`，再 `npm start`。正式環境必須使用 PostgreSQL、Redis、強密碼與安全 Cookie，缺一即拒絕啟動。
5. 線上先確認 `/healthz` HTTP 200。管理後台 `/admin`；玩家端 `/`。註冊兩個獨立帳號，由管理員派發免費測試額度，電腦與手機加入同一桌；再檢查自動下一手、錢包、斷線、重啟。
6. 若部署失敗，查看 Render Logs，勿把金鑰貼到公開對話。

## 本版核心

- 2/6/9 人桌；單一會員最多四張標準桌，分頁及多桌縮圖總覽；同桌下注、倒數與狀態由伺服器控制。
- 基礎 MTT 2–60 人，6/9 人桌，固定倍增盲注，結算同步屏障，自動平衡與併桌，冠軍取得不可兌現的虛擬獎勵。並非完整 TDA 賽制（所有手牌同步等候，不只泡沫期）。
- PostgreSQL 交易式快照與帳本，並寫入會員、錢包、牌桌、座位、賽事、手牌與稽核資料表。仍以快照為恢復來源，未達大型分散式帳務架構。
- WebSocket 狀態推送（操作經 HTTP），Redis 心跳及健康檢查；Redis 並不負責跨實例複製。PostgreSQL advisory lock 保護單一寫入者。滾動部署可能因舊實例尚持鎖而失敗，必要時安排維護時段。不要水平擴展。
- 5 套 52 張原創向量牌面、8 牌背、8 籌碼、24 向量頭像、6 牌桌主題資產、7 短音效；品牌圖延用先前專案。素材是程式化向量初版，不是 AAA 寫實美術。主題部分由 CSS 渲染。
- 管理員帳密、額度派發/扣除、操作去重、停權、建立桌/賽事、稽核。玩家好友清單（非雙向好友審核）、外觀同步、牌局回顧、籌碼/BB 切換。
- 既有資料庫 schema 可自動建立新資料表；正式變更前必須備份。沒有自動匯入舊 JSON 資料；不可直接刪除舊資料。

## 實際驗證狀態

見 `docs/test-results.txt`、`docs/feature-status.md`。Node 語法與 10,900 場隨機規則測試、兩帳號 HTTP 牌局及 7 帳號 MTT 入場分桌已通過；此環境無 npm 套件快取，不能安裝 pg/redis/ws、不能產生可信的 package-lock.json，不能測試真實 PostgreSQL、Redis、WSS。Chromium 政策阻止本機頁面載入 (ERR_BLOCKED_BY_ADMINISTRATOR)，所以沒有真實瀏覽器畫面，也不能宣稱電腦/手機 UI 已驗收。提供可自行執行的 `tests/browser_smoke.py`；需要 Python Playwright 與 Chromium。

**不要將此版宣稱為最終正式營運版。** 未完成項目列於 feature-status。正式上線前需要真實服務驗收、安全審查、負載測試、資料備份/復原測試及素材美術驗收。

## 最新交付快照新增驗收流程

`npm test` 包含社交、俱樂部、公告、客服、檢舉及批次額度的三帳號測試。
`npm run test:integration` 只可在全新隔離測試用 PostgreSQL / Redis 執行，並要求 `POKER_DISPOSABLE_INTEGRATION_DB=1`，**不可對既有 Render 正式資料庫執行**。
GitHub Actions 已設定臨時 PostgreSQL、Redis 及 Chromium 瀏覽器驗收流程；目前只驗證程式語法及本機測試，尚未執行該 CI。CI 通過也不代表全部產品規格、美術、安全審查、真實跨裝置及負載驗收通過。

## V0.9.1 交付說明

此 ZIP 包含 V0.9 後全部現存修改，包括 PLO、Short Deck、賽事盲注/前注/獎勵/休息、雙向好友、私訊、俱樂部、客服、檢舉、公告、批次派發與 PWA。交付前重新執行 `npm run build` 與 `npm test` 均通過，詳見 `docs/delivery-test-results.txt`。正式依賴、資料庫、瀏覽器及負載驗收未通過或尚未執行；不是 V1.0。
