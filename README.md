# 27 POKER V0.9.3 — latest source snapshot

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

- 2/6/9 人桌；單一會員最多九張標準桌，分頁及多桌縮圖總覽；同桌下注、倒數與狀態由伺服器控制。
- 基礎 MTT 2–60 人，6/9 人桌，固定倍增盲注，結算同步屏障，自動平衡與併桌，冠軍取得不可兌現的虛擬獎勵。並非完整 TDA 賽制（所有手牌同步等候，不只泡沫期）。
- PostgreSQL 交易式快照與帳本，並寫入會員、錢包、牌桌、座位、賽事、手牌與稽核資料表。仍以快照為恢復來源，未達大型分散式帳務架構。
- WebSocket 狀態推送（操作經 HTTP），Redis 心跳及健康檢查；Redis 並不負責跨實例複製。PostgreSQL advisory lock 保護單一寫入者。滾動部署可能因舊實例尚持鎖而失敗，必要時安排維護時段。不要水平擴展。
- 10 套共 520 張原創向量牌面、50 牌背（圖案及配色系列）、8 籌碼、24 可選向量頭像、20 牌桌主題資產、7 短音效；品牌圖延用先前專案。素材是程式化向量初版，不是 AAA 寫實美術。主題部分由 CSS 渲染。
- 管理員帳密、額度派發/扣除、操作去重、停權、建立桌/賽事、稽核。玩家好友清單（非雙向好友審核）、外觀同步、牌局回顧、籌碼/BB 切換。
- 既有資料庫 schema 可自動建立新資料表；正式變更前必須備份。沒有自動匯入舊 JSON 資料；不可直接刪除舊資料。

## 實際驗證狀態

見 `docs/test-results.txt`、`docs/feature-status.md`。Node 語法與 12,100 場隨機規則測試、兩帳號 HTTP 牌局及 7 帳號 MTT 入場分桌已通過；此環境無 npm 套件快取，不能安裝 pg/redis/ws、不能產生可信的 package-lock.json，不能測試真實 PostgreSQL、Redis、WSS。Chromium 政策阻止本機頁面載入 (ERR_BLOCKED_BY_ADMINISTRATOR)，所以沒有真實瀏覽器畫面，也不能宣稱電腦/手機 UI 已驗收。提供可自行執行的 `tests/browser_smoke.py`；需要 Python Playwright 與 Chromium。

**不要將此版宣稱為最終正式營運版。** 未完成項目列於 feature-status。正式上線前需要真實服務驗收、安全審查、負載測試、資料備份/復原測試及素材美術驗收。

## 最新交付快照新增驗收流程

`npm test` 包含社交、俱樂部、公告、客服、檢舉及批次額度的三帳號測試。
`npm run test:integration` 只可在全新隔離測試用 PostgreSQL / Redis 執行，並要求 `POKER_DISPOSABLE_INTEGRATION_DB=1`，**不可對既有 Render 正式資料庫執行**。
GitHub Actions 已設定臨時 PostgreSQL、Redis 及 Chromium 瀏覽器驗收流程；目前只驗證程式語法及本機測試，尚未執行該 CI。CI 通過也不代表全部產品規格、美術、安全審查、真實跨裝置及負載驗收通過。

## V0.9.1 交付說明

此 ZIP 包含 V0.9 後全部現存修改，包括 PLO、Short Deck、賽事盲注/前注/獎勵/休息、雙向好友、私訊、俱樂部、客服、檢舉、公告、批次派發與 PWA。交付前重新執行 `npm run build` 與 `npm test` 均通過，詳見 `docs/delivery-test-results.txt`。正式依賴、資料庫、瀏覽器及負載驗收未通過或尚未執行；不是 V1.0。

## V0.9.2 最新增補（以本段覆蓋歷史狀態）

- MTT 延遲報名 0–120 分鐘，重入 0–3 次；報名費立即從虛擬錢包扣除，下一次全桌安全結算邊界發放獨立賽事起始籌碼；同一玩家不能重複排隊。最大人數為不同參賽玩家上限，重入不額外增加人數。若已決出冠軍且無等候入座者，賽事立即結束。SNG 不支援延遲報名或重入。最終名次重新計算，早期淘汰名次為暫定。
- 九桌獨立入座，既有分頁與縮圖總覽；不等於九桌全尺寸獨立視窗或多螢幕。
- 新手牌保留公開狀態逐事件回放，舊手牌回退至文字紀錄；私人牌僅提供本人及合法公開底牌。戰績按玩法/桌型分組，歷史 CSV 限本人，試算表公式注入基本防護。VPIP/PFR/WTSD/W$SD/BB/100 使用已保存的結構化行動，舊資料缺少行動時不計算。
- 後台 owner 可建立、重設或停用 finance、support、viewer 角色，停用即撤銷工作人員登入；伺服器阻擋越權請求，稽核不保存新管理員密碼。營運摘要來自資料庫快照。
- `public/assets/manifest.json` 共 631 項素材（含音效及原有資源），其中 520 張牌面、50 牌背、20 桌面，另有 24 頭像可選。此為程式化原創向量與配色系列，不是高階原畫。
- 最新 `npm run build`、`npm test` 及 SVG XML 檢查通過；見 `docs/v092-test-results.txt`。仍未完成 Fast Fold、All-in or Fold、PKO、Mystery Bounty、衛星賽、3D 搓牌、專業人物原畫/完整音效、分散式 Redis 配桌及完整安全/負載/正式環境驗收。未生成 npm lockfile（依賴下載受阻）。

## V0.9.3 最新交付（覆蓋歷史狀態）

- 新增 All-in or Fold（本產品自訂規則：僅翻牌前全下／棄牌，若加注權未開放則只跟注合法金額，並非聲稱完全複製 N8 的 AoF）。包含建桌選項、操作介面及 600 場模組測試，另於雙帳號 HTTP 測試檢查非法跟注／加注拒絕。
- 最新實際測試結果以 `docs/v093-test-results.txt` 為準。原始需求與完整缺口請看 `docs/original-specification.txt` 和 `docs/feature-status.md`。
- 本機測試不等於正式部署或美術驗收；Fast Fold、PKO、Mystery Bounty、衛星賽、多日賽、3D 搓牌、進階 HUD/GTO、完整影音、獨立多桌視窗、安全及負載驗收仍未完成。
- 全部 U 均為免費不可兌現的虛擬點數。
