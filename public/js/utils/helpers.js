/**
 * 通用工具函式模組
 * 提供日期、金額格式化與類別映射
 */

// === 類別定義（含 emoji 圖示與顏色） ===
const CATEGORIES = {
  food:          { name: '餐飲', emoji: '🍜', color: '#f59e0b', badge: 'badge--food' },
  transport:     { name: '交通', emoji: '🚗', color: '#3b82f6', badge: 'badge--transport' },
  shopping:      { name: '購物', emoji: '🛍️', color: '#ec4899', badge: 'badge--shopping' },
  entertainment: { name: '娛樂', emoji: '🎮', color: '#8b5cf6', badge: 'badge--entertainment' },
  medical:       { name: '醫療', emoji: '🏥', color: '#10b981', badge: 'badge--medical' },
  education:     { name: '教育', emoji: '📚', color: '#6366f1', badge: 'badge--education' },
  other:         { name: '雜費', emoji: '📎', color: '#6b7280', badge: 'badge--other' },
};

/**
 * 格式化金額為新台幣格式
 * @param {number} amount 金額
 * @returns {string} 格式化後的金額字串（例如 NT$ 1,234）
 */
function formatCurrency(amount) {
  return 'NT$ ' + Number(amount).toLocaleString('zh-TW');
}

/**
 * 格式化日期為繁體中文格式
 * @param {string} dateStr YYYY-MM-DD 格式的日期字串
 * @returns {string} 例如 "2026/05/02 (六)"
 */
function formatDate(dateStr) {
  const date = new Date(dateStr + 'T00:00:00');
  const days = ['日', '一', '二', '三', '四', '五', '六'];
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, '0');
  const d = String(date.getDate()).padStart(2, '0');
  const day = days[date.getDay()];
  return `${y}/${m}/${d} (${day})`;
}

/**
 * 取得今天的日期字串
 * @returns {string} YYYY-MM-DD 格式
 */
function getTodayStr() {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, '0');
  const d = String(now.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

/**
 * 取得當前年月字串
 * @returns {string} YYYY-MM 格式
 */
function getCurrentMonthStr() {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
}

/**
 * 取得類別資訊
 * @param {string} key 類別鍵值
 * @returns {Object} 類別物件
 */
function getCategoryInfo(key) {
  return CATEGORIES[key] || CATEGORIES.other;
}

/**
 * 取得所有類別清單
 * @returns {Array} 類別陣列 [{key, name, emoji, color, badge}]
 */
function getAllCategories() {
  return Object.entries(CATEGORIES).map(([key, val]) => ({ key, ...val }));
}

/**
 * 將紀錄依日期分組
 * @param {Array} records 支出紀錄陣列
 * @returns {Object} 以日期為鍵的分組物件
 */
function groupByDate(records) {
  const groups = {};
  records.forEach((r) => {
    if (!groups[r.date]) groups[r.date] = [];
    groups[r.date].push(r);
  });
  return groups;
}

/**
 * 依類別加總金額
 * @param {Array} records 支出紀錄陣列
 * @returns {Object} 以類別為鍵的加總物件
 */
function sumByCategory(records) {
  const sums = {};
  records.forEach((r) => {
    sums[r.category] = (sums[r.category] || 0) + r.amount;
  });
  return sums;
}

/**
 * 顯示 Toast 通知
 * @param {string} message 訊息內容
 * @param {string} type 類型 ('success' | 'error' | 'info')
 */
function showToast(message, type = 'success') {
  const container = document.getElementById('toast-container');
  const toast = document.createElement('div');
  toast.className = `toast toast--${type}`;
  const icons = { success: '✓', error: '✕', info: 'ℹ' };
  toast.innerHTML = `<span>${icons[type] || ''}</span><span>${message}</span>`;
  container.appendChild(toast);
  // 3 秒後自動移除
  setTimeout(() => {
    if (toast.parentNode) toast.parentNode.removeChild(toast);
  }, 3000);
}

/**
 * 更新頁面標題區域的日期顯示
 */
function updateHeaderDate() {
  const el = document.getElementById('page-date');
  if (el) {
    const now = new Date();
    const opts = { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' };
    el.textContent = now.toLocaleDateString('zh-TW', opts);
  }
}
