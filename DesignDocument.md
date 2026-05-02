極簡網頁記帳系統 (Minimalist Web Expense Tracker)
1. 專案目標開發一個輕量級、無外部框架依賴的網頁應用，讓使用者能快速記錄每日支出。系統強調高效、低相依性，並使用本地文件系統進行資料儲存。
2. 系統架構系統採用傳統的 Client-Server 架構，完全不使用第三方套件（如 Express 或 Lodash）。前端 (Frontend): 單頁面應用 (SPA) 概念，使用原生 HTML5, CSS3, 與 Vanilla JavaScript。後端 (Backend): 原生 Node.js 執行環境，利用核心模組處理請求。儲存層 (Storage): 本地 JSON 文件檔案 (data.json)。

3. 模組說明

3.1 伺服器模組 (Server Module)使用 Node.js http 模組建立。靜態資源處理 (Static File Server): 負責路由分配，讀取並回傳 index.html, style.css 等檔案。API 路由控制 (API Routing): 區分 GET (取得歷史紀錄) 與 POST (新增紀錄) 請求。

3.2 資料持久化模組 (Persistence Module)使用 Node.js fs (File System) 模組與檔案系統互動。讀取 (Read): 使用 fs.readFile 讀取 JSON 字串並解析為物件。寫入 (Write): 接收前端物件，與現有資料合併後，使用 fs.writeFile 覆蓋更新 data.json。

3.3 前端互動模組 (Client-Side Logic)資料獲取 (Data Fetching): 頁面載入時透過 fetch() 向伺服器請求歷史資料。事件處理 (Event Handling): 監聽表單提交，將資料封裝為 JSON 格式傳送。動態渲染 (DOM Manipulation): 成功儲存後，無需重整頁面，直接在 UI 列表新增一列。

4. 資料模型 (Data Schema)資料將以陣列結構存儲於單一 JSON 文件中：欄位名稱型別描述idTimestamp / String唯一識別碼（通常使用 Date.now()）dateString (YYYY-MM-DD)消費日期categoryString預設類別（餐飲、交通、購物、雜費）amountNumber消費金額noteString簡短說明（選填）
5. 關鍵 API 設計方法路徑描述請求內容回傳內容GET/載入主介面無HTML 檔案內容GET/api/records獲取所有支出紀錄無JSON 陣列POST/api/records新增一筆紀錄支出物件 (JSON)成功狀態碼 (201)
6. 使用者流程 (User Workflow)開啟網頁： 伺服器讀取 index.html 送至瀏覽器。自動載入： 前端 JavaScript 自動發送 GET /api/records 並將紀錄顯示在清單中。記錄支出： 使用者在介面輸入金額與選擇類別，點擊「儲存」。同步資料： 前端透過 POST 將資料傳給伺服器，伺服器解析後寫入 data.json。即時更新： 前端收到成功回應後，將該筆資料動態更新至頁面清單。
7. 開發約束與限制無依賴性： 禁止使用 npm install。安全考慮： 由於是本地開發，暫不實作複雜的身分驗證，但需確保 POST 請求的 JSON 格式正確。持久化方案： 雖然曾考慮 Cookies，但考量到資料擴充性與結構化，最終決定以伺服器端 JSON 文件作為唯一真實來源 (Single Source of Truth)。