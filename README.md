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

## V0.9.4 — 規則及營運補強（非 V1.0）
- 新玩法：PLO5、PLO6、Pot-Limit Omaha Hi-Lo 8-or-better；牌組容量檢查、高低分池及個別邊池，奇數籌碼高牌半池優先。高低牌均需恰用兩張底牌及三張公共牌。新增 3/7/8 人座位（實際可用桌型受牌組容量限制）。
- 牌桌管理：空桌改名、帶入上下限、操作秒數、維護；安全關桌在當手完成後返還剩餘虛擬點數。管理員單筆派額度強制 requestId，重複識別碼異動內容不一致時拒絕。
- 錦標賽：一般未觸發淘汰、盲注升級、泡沫、重入或管理操作的牌桌可以獨立續局；上述同步情境仍使用手牌結算屏障。進行中的賽事可在安全手牌邊界取消並依各人實際付費入場次數退還虛擬報名額度；取消不發放名次獎勵。
- 延遲觀戰：僅公開牌桌已完成且結算滿 60 秒的歷史牌局，未公開底牌不回傳，非即時直播。
- 最高管理員及帳務角色可透過 `/api/admin/ledger.csv` 匯出虛擬帳務。玩家可選擇自動使用時間池。相同伺服器快照不重建整個 DOM。
- Render 建置、啟動指令與既有環境變數不變。新增 PostgreSQL 啟動錯誤提示；ENOTFOUND 仍須修正資料庫實際區域／內部網址，程式不會自行改用暫存檔或不安全外部連線。
- 仍然未完成：Fast Fold、Spin 型、Flip 型、Ranked、PKO、Mystery Bounty、Satellite、多日賽、完整門票與 Rebuy/Add-on、專業 HUD/GTO、即時延遲直播、多桌獨立視窗、原畫與 3D 動畫、完整音效圖庫、完整營運/安全系統、正規化帳務主要復原來源及跨伺服器同步。正式 PG/Redis/WSS、瀏覽器、負載與安全驗收均未完成。不可兌現虛擬額度限定。
- `npm install --package-lock-only --offline` 因 pg 套件未快取（ENOTCACHED）未能建立鎖檔，不能改用 npm ci；可在有套件庫連線的環境執行 npm install 並提交生成的 lockfile。

## V0.9.5 Render TLS 啟動修正

- PostgreSQL Render 公開主機名自動使用 `sslmode=verify-full`，保留私網與本機 URL 行為；不關閉憑證驗證。Redis Render 公開主機名自動使用 `rediss://`；私網保持 `redis://`。正式外部存取仍需適當 IP 白名單，優先使用同工作區同區域內部連線。
- PostgreSQL 初始化與 Redis 啟動錯誤分別顯示，連線 URL 不應出現在診斷訊息。Redis 重試設上限。
- 本機 build、連線設定單元測試通過。全套 npm test 執行至最後一個 HTTP 測試時逾時；該 HTTP 測試獨立重跑通過。Redis 重試微調後重新執行 build 與連線設定單元測試通過。詳見 docs/v095-test-results.txt、docs/v095-ops-retry.txt。
- 未安裝正式外部依賴、未驗證 Render 真實 TLS 握手、PostgreSQL／Redis/WSS 及瀏覽器實機。此版為部署修正候選版，不是 V1.0，也沒有完成其餘尚缺的產品功能。

## V0.9.6 PostgreSQL 初次啟動修復

- 修復 `poker_tables.id` NOT NULL 錯誤：預設牌桌的 key (`public-1` 到 `public-4`) 及 kind 現在於首次 SQL 儲存前初始化；舊快照也先檢查並補齊缺少的預設牌桌欄位，已有 key 保留。
- SQL 交易提交成功後才更新記憶體寫入快取，避免回滾時誤判資料已寫入。
- 保留 0.9.5 的 TLS 修正、資料表及原有資料；不需刪除資料庫，不需執行破壞性 SQL。
- `npm run build`、`node tests/storage-bootstrap.test.js` 與主要牌局/賽事回歸已通過。新增測試為嚴格模擬 SQL Client，不等同真實 PostgreSQL；正式 PostgreSQL、Redis、WebSocket 及瀏覽器仍待驗證。
- 此為部署修正版，並非原始 30 項規格全部完成的 V1.0。

### V0.9.8 — Live arena responsiveness
- Larger unified arena, expandable view, on-demand chat, visible own street wager and cumulative hand contribution.
- Settlement offers 8 seconds for a player to reveal individual/all own cards; server validates hand, ownership and phase. No forced folded-hand disclosure.
- When all remaining contenders are all-in (no further betting possible), public hole cards precede the flop/turn/river runout. Ordinary hands retain private cards.
- Incremental DOM patch preserves cards, seats, slider and chat input rather than replacing the whole application on each live snapshot. Server epoch/revision protects against stale snapshots within a server run. Assets bypass the game queue; static immutable art is cache-first. Batched SQL seat mirror writes remain inside the existing transaction. Ordinary deal/action/street pauses are shortened; intentional all-in reveal and settlement windows are retained.
- Tests: `npm run build`, `node tests/reveal-http.test.js`, `node tests/allin-http.test.js`, `node tests/ops-http.test.js`, fixed rules, 12,400 randomized hands across tested variants, storage SQL contract and TLS URL tests passed. `python tests/arena-dom.py` passed actual Chromium DOM checks at 1440×900 and 390×844 using synthetic snapshots (isolated frontend, not network/device validation). Full browser HTTP navigation is blocked by the environment (`ERR_BLOCKED_BY_ADMINISTRATOR`); production PostgreSQL, Redis, WebSocket and Render performance are not verified in this environment. No measured FPS or production latency claim. No deployment performed.
- Existing Render environment variables and startup/build commands remain unchanged. All credits are nonredeemable virtual game points.

### V0.9.9 — Hand details and advance actions

- Server-calculated specific high-card ranks, pocket pairs, best five cards, kickers, and public hand labels only after a permitted reveal. Omaha preflop labels refer to hole cards, not a formed five-card hand.
- Private, per-table, per-hand/per-street pre-actions: Fold, Check/Fold, Check, exact-price Call. AoF permits advance Fold only. Selection toggles on/off; changed-price exact calls and checks are cleared, and all pre-actions are cleared on street/hand changes. Check/Fold checks when free, otherwise folds. No auto-raise or call-any-price.
- Local syntax, targeted rules, 10,000 random multi-player hands, 1,200 variant hands, two-account preaction and reveal APIs, plus Chromium desktop/mobile DOM tests passed. Chromium used synthetic snapshots; Render network and production PostgreSQL/Redis not tested for this release.
- Existing virtual-credit-only settings and deployment environment unchanged. Not a full V1.0.

### V0.9.12 — Full-screen arena and player HUD

- Desktop arena uses a larger stage, compact integrated action rail and collapsible chat. Mobile table mode fills the browser's available visual viewport (100dvh); lobby navigation, wallet and tabs move out of the play view, with table switching, chip units and exit in a collapsible menu. This is browser viewport fullscreen, not forced OS/browser chrome fullscreen. Landscape uses a separate action column.
- Avatar buttons open a responsive player profile with VPIP badge, table stack, completed-hand sample count, VPIP, PFR, 3BET, 4BET, fold to 3BET, flop C-BET, fold to flop C-BET, WTSD and W$SD; AF is shown when its denominator is nonzero. The endpoint checks authenticated same-table membership and current seat identity. Notes are private, stored using existing social-note API. No balance, unrevealed hole cards or other players' notes are returned.
- Stats are calculated from the most recent 50 completed hands on the current table (including earlier hands there if available in the retained history); denominators and sample counts shown. Newly recorded actions capture legal raising eligibility and call amount before action. Legacy actions without the required fields are omitted from opportunity-based metrics; missing denominators show a dash. No synthetic statistics are generated by production code. The panel is a snapshot when opened; reopen to refresh. Current scope is retained table history, not lifetime or exact N8/WPT parity.
- Local build, HUD unit and real HTTP test, fixed rules, 10,000 randomized hands, two-account API/persistence and tournament-credit tests passed. Chromium layout/interaction tests passed at 1440x900, 1280x720, 390x844, 375x667, 844x390 with synthetic snapshots. A repeated visual test timed out after the HUD tests, so full repeated suite was not claimed. Screenshots are actual frontend rendering with explicitly synthetic test data, not production players. No Render deployment or live PostgreSQL/Redis, WebSocket or real-device performance verification performed in this release. Original art/feature backlog remains.
- References for interaction patterns: https://www.natural8.com/zh-TW/features/smart-hud and https://wpt-go.com/en/docs/table/layout/ (public third-party WPT guide). Original brand and assets preserved. All credits are nonredeemable virtual game points.

## V0.9.15 — Signature visual refresh

Original 27 POKER red/silver brand artwork is reused with a transparent wordmark for seamless header/login treatment and a low-contrast felt imprint. The lobby, tournament, settings, history and social layouts and immersive arena have been visually refreshed. The browser screenshots are rendered with synthetic test fixtures, not live player data. Existing backend behavior is retained. Not a complete V1.0 or a claim of production validation.

### V0.9.15 — Integrated original brand and polished arena
- Original full brand artwork is now a transparent WebP, used by lobby, login and admin rather than a rectangular black JPEG. Unframed emblem in table header; monochrome soft-light table wordmark follows the felt texture. No redesign of the original brand silhouette.
- Includes the preceding polished arena changes: textured tables, revised card/chip/portrait art, desktop immersive viewport, lobby/login/series/settings visual redesign, and state-driven wager motion.
- Build and five-size arena visual tests passed after this logo change. Three-size lobby/login/series tests passed. Earlier same-code backend regression and HUD tests passed before this branding-only change. Synthetic snapshots in visual tests; no claim of production performance or real-device certification. No new real-money capability. Existing virtual credit rules unchanged. Full original feature/art backlog is not complete.

## V0.9.16 — Compact INSIGHT and arena controls
- Four metrics on the table profile: VPIP, PFR, 3BET, ATS; AoF uses all-in/call rate, fold rate, ATS, fold-to-steal. Advanced personal statistics remain in INSIGHT history. ATS is calculated only when dealer/seat data exists. Current-table sample is the last 50 completed hands on that table; total is retained completed history, not lifetime.
- Private colour tags, notes, chat mute/unmute, friend requests and reports. Three social gestures appear in table chat and a temporary table banner; no balance movement. API enforces table membership, target identity and cooldown.
- Compact floating desktop controls, mobile bottom controls, player hand label near hero, four-stat circular profile display. Existing rules, brand assets, deployment settings and DB schema retained.
- Verification: build syntax, HUD unit tests, real three-account HTTP authorization/privacy/social actions, social regression, preaction unit tests, 10,000 random hands and two-account/restart/tournament separation tests, five Chromium viewport fixture tests. Screenshots use synthetic layout fixtures, not live customer data. Render production DB/Redis/WS, physical phones and load tests not run in this release. Full V3 feature parity is not claimed.

## V0.9.18 — Action dock & chip stacks
- Preserves V0.9.17 enhancements: table preferences, Rabbit Hunt after settlement, auto top-up between hands, wait for big blind, tournament info, public all-in equity.
- Rebuilt action dock: no enclosing panel; desktop lower right; mobile bottom; independent shortcuts, +/- and slider, amount field, action buttons. ALL-IN sizing shortcut selects amount only. No raise UI when raising is illegal.
- One time-bank UI next to the hero seat, avatar timer ring. Existing server time-pool and extension quotas remain intact; this is a presentation consolidation, not a time-economy migration.
- Chip stacks generated from actual server wager integers, with denomination and count. Pot stacks represent collected contributions only; total pot label still includes current bets. A count label compresses stacks above six chips. No change to accounting or rules.
- Original 27 POKER artwork; visual references from Natural8 table features and publicly documented WPT layout. Video frame-by-frame playback unavailable; no claim of exact UI parity. 
- Verified local Chromium fixtures (1440x900, 1280x720, 390x844, 375x667, 844x390), chip value conservation in UI, no overlay of timer button on hero hole cards, ALL-IN sizing and preset sizing, no illegal raise controls, HUD interactions; backend tests: enhancements, fixed rules, 10,000 random hands, two-account local restart/persistence, preaction, HUD. Live Render, physical devices, full load tests not performed.

## V0.9.19 — Reference-aligned table and live POT
- Reworked table proportions, felt information, lower-right actions and percentage presets (33/50/75/100/150 by default). Own current street wagers sit directly above the hole cards. All current wagers have independent denomination stacks and amount labels, without a boxed badge. Original brand assets retained.
- POT is the authoritative server total, including all current wagers. Collected chip stacks represent total less current wagers until settlement. At street transitions current wager stacks disappear and become collected chips; the POT does not change merely because the street changes. Removed the duplicate own cumulative contribution label. The existing server accounting is unchanged.
- Verified a three-player engine sequence 30→130→220→300 and street transition; fixed rules and enhancement tests; syntax checks and five Chromium fixture viewports with pot, chip stack, wager clearing, control and HUD assertions. Screenshots are test fixture renderings. No production Render or physical-device tests in this release; no claim of exact competitor UI or complete platform feature parity.

## V0.9.20 — Larger chip stacks
- Physical wager chip width: up to 49px desktop, 34px portrait, 31px landscape; collected pot up to 54px desktop. Tight per-stack SVG viewBox removes unused vertical space and preserves visible denomination stacks. Larger amount labels and thicker edges. No changes to game or accounting rules.
- `npm run build` and `python tests/action-dock-dom.py` passed five Chromium viewport fixtures (synthetic game state); live Render not tested.

## V0.9.21 — 同步下注控制與座位位置
- 快捷比例、滑軌、直接輸入、加減鍵與加注顯示共用籌碼金額，調整不送出下注。
- 空白／不合法的輸入暫停加注確認；在合法範圍內的數字即時更新滑軌；離開輸入框完成校正。
- 滑軌填色、快捷比例選取狀態及 ALL-IN 標示即時同步，同回合的伺服器更新保留已調整金額。
- 自己座位與手牌下移，橫式手機使用全幅桌面與右下角操作區，保留底池及桌上籌碼。
- Chromium 五種視窗尺寸使用測試狀態與模擬請求驗證；正式環境與實機未驗證。本版不修改遊戲引擎或帳務。

## V0.9.22 — PostgreSQL 單一寫入者部署診斷

- 保留 `pg_try_advisory_lock(270027)`；只有持鎖連線可載入及寫入牌局快照。
- 啟動時每 2 秒安全重試，預設上限 90 秒；可選 `DB_LOCK_WAIT_MS=90000`（0–300000）。
- 在首次衝突與逾時時列出同一資料庫的持鎖 PID、application_name、backend_start、state，未取得權限時僅記錄診斷不可用。
- SIGTERM/SIGINT 停止接收新 API/WS、等待已排入的寫入完成，再關閉 PostgreSQL 連線；初始化失敗亦關閉連線。
- `npm run db:lock-status` 只查詢鎖，不修改資料，不強制終止連線。請在已安全設定 `DATABASE_URL` 的環境執行，勿公開連線字串。

### Render 更新注意
本程式仍是單一寫入者架構。Render 零停機部署會先等新版健康才停止舊版，等待鎖不能解決持續運作的舊版造成的交接死鎖。先取消進行中的部署，確認所有共用同一資料庫的舊 Poker Web Service 已停止，再啟動新版。不要停止或刪除 PostgreSQL/Redis，不要手動強制解除鎖。若持鎖仍未釋放，執行診斷或請 Render 支援確認連線所有者。Render 付費 persistent disk 可改用先停後啟部署，但本版不要求購買磁碟；真正零停機需要額外的協調交接架構。

本次本機驗證：build、鎖取得/等待/逾時/診斷模擬、資料庫 SQL 合約/回滾模擬、連線設定及 10,000 隨機牌局、雙帳號與重啟持久化測試通過。未連到使用者正式 Render/PostgreSQL，未驗證真實持鎖連線。
