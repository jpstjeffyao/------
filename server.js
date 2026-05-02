/**
 * 極簡記帳系統 — Node.js 原生 HTTP 伺服器
 * 不使用任何第三方套件，僅依賴 Node.js 核心模組
 */

const http = require('http');   // HTTP 伺服器模組
const fs = require('fs');       // 檔案系統模組
const path = require('path');   // 路徑處理模組

// === 伺服器設定 ===
const PORT = 3000;
const DATA_FILE = path.join(__dirname, 'data.json');
const PUBLIC_DIR = path.join(__dirname, 'public');

// === MIME 類型對照表 ===
const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
};

/**
 * 讀取資料檔案
 * @returns {Promise<Array>} 支出紀錄陣列
 */
function readData() {
  return new Promise((resolve, reject) => {
    fs.readFile(DATA_FILE, 'utf-8', (err, content) => {
      if (err) {
        // 如果檔案不存在，回傳空陣列
        if (err.code === 'ENOENT') {
          resolve([]);
          return;
        }
        reject(err);
        return;
      }
      try {
        resolve(JSON.parse(content));
      } catch (parseErr) {
        resolve([]);
      }
    });
  });
}

/**
 * 寫入資料到檔案
 * @param {Array} data 要儲存的資料陣列
 * @returns {Promise<void>}
 */
function writeData(data) {
  return new Promise((resolve, reject) => {
    const jsonStr = JSON.stringify(data, null, 2);
    fs.writeFile(DATA_FILE, jsonStr, 'utf-8', (err) => {
      if (err) reject(err);
      else resolve();
    });
  });
}

/**
 * 解析 POST 請求的 body 資料
 * @param {http.IncomingMessage} req 請求物件
 * @returns {Promise<Object>} 解析後的 JSON 物件
 */
function parseBody(req) {
  return new Promise((resolve, reject) => {
    let body = '';
    req.on('data', (chunk) => { body += chunk; });
    req.on('end', () => {
      try {
        resolve(JSON.parse(body));
      } catch (err) {
        reject(new Error('無效的 JSON 格式'));
      }
    });
    req.on('error', reject);
  });
}

/**
 * 提供靜態檔案服務
 * @param {string} filePath 檔案路徑
 * @param {http.ServerResponse} res 回應物件
 */
function serveStaticFile(filePath, res) {
  const ext = path.extname(filePath).toLowerCase();
  const mimeType = MIME_TYPES[ext] || 'application/octet-stream';

  fs.readFile(filePath, (err, content) => {
    if (err) {
      // 找不到檔案時，回傳 index.html（SPA fallback）
      if (err.code === 'ENOENT') {
        fs.readFile(path.join(PUBLIC_DIR, 'index.html'), (fallbackErr, htmlContent) => {
          if (fallbackErr) {
            res.writeHead(500);
            res.end('伺服器內部錯誤');
            return;
          }
          res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
          res.end(htmlContent);
        });
        return;
      }
      res.writeHead(500);
      res.end('伺服器內部錯誤');
      return;
    }
    res.writeHead(200, { 'Content-Type': mimeType });
    res.end(content);
  });
}

// === 建立 HTTP 伺服器 ===
const server = http.createServer(async (req, res) => {
  const { method, url } = req;

  // 設定 CORS 標頭（開發用途）
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, DELETE, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');

  // 處理 OPTIONS 預檢請求
  if (method === 'OPTIONS') {
    res.writeHead(204);
    res.end();
    return;
  }

  try {
    // === API 路由處理 ===

    // GET /api/records — 取得所有支出紀錄
    if (method === 'GET' && url === '/api/records') {
      const records = await readData();
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify(records));
      return;
    }

    // POST /api/records — 新增一筆支出紀錄
    if (method === 'POST' && url === '/api/records') {
      const newRecord = await parseBody(req);

      // 驗證必填欄位
      if (!newRecord.date || !newRecord.category || !newRecord.amount) {
        res.writeHead(400, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ error: '缺少必填欄位：date, category, amount' }));
        return;
      }

      // 建立完整紀錄物件
      const record = {
        id: Date.now().toString(),
        date: newRecord.date,
        category: newRecord.category,
        amount: Number(newRecord.amount),
        note: newRecord.note || '',
      };

      // 讀取現有資料，加入新紀錄，寫回檔案
      const records = await readData();
      records.push(record);
      await writeData(records);

      res.writeHead(201, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify(record));
      return;
    }

    // DELETE /api/records/:id — 刪除指定紀錄
    if (method === 'DELETE' && url.startsWith('/api/records/')) {
      const id = url.split('/api/records/')[1];
      let records = await readData();
      const originalLength = records.length;

      // 過濾掉指定 ID 的紀錄
      records = records.filter((r) => r.id !== id);

      if (records.length === originalLength) {
        res.writeHead(404, { 'Content-Type': 'application/json; charset=utf-8' });
        res.end(JSON.stringify({ error: '找不到該筆紀錄' }));
        return;
      }

      await writeData(records);
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ message: '紀錄已刪除' }));
      return;
    }

    // === 靜態檔案服務 ===
    let filePath = url === '/' ? '/index.html' : url;

    // 移除 query string 和 hash
    filePath = filePath.split('?')[0].split('#')[0];

    const fullPath = path.join(PUBLIC_DIR, filePath);

    // 安全檢查：防止路徑穿越攻擊
    if (!fullPath.startsWith(PUBLIC_DIR)) {
      res.writeHead(403);
      res.end('禁止存取');
      return;
    }

    serveStaticFile(fullPath, res);

  } catch (error) {
    console.error('伺服器錯誤：', error);
    res.writeHead(500, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify({ error: '伺服器內部錯誤' }));
  }
});

// === 啟動伺服器 ===
server.listen(PORT, () => {
  console.log(`✨ 極簡記帳系統已啟動`);
  console.log(`📍 http://localhost:${PORT}`);
  console.log(`📁 資料檔案: ${DATA_FILE}`);
  console.log(`🗂️  靜態目錄: ${PUBLIC_DIR}`);
  console.log(`按 Ctrl+C 停止伺服器`);
});
