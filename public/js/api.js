/**
 * API 請求封裝模組
 * 統一管理前後端通訊
 */

const API = (() => {
  const BASE = '/api/records';

  /**
   * 取得所有支出紀錄
   * @returns {Promise<Array>} 支出紀錄陣列
   */
  async function getRecords() {
    const res = await fetch(BASE);
    if (!res.ok) throw new Error('取得紀錄失敗');
    return res.json();
  }

  /**
   * 新增一筆支出紀錄
   * @param {Object} data {date, category, amount, note}
   * @returns {Promise<Object>} 新建立的紀錄
   */
  async function addRecord(data) {
    const res = await fetch(BASE, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('新增紀錄失敗');
    return res.json();
  }

  /**
   * 刪除一筆支出紀錄
   * @param {string} id 紀錄 ID
   * @returns {Promise<Object>} 刪除結果
   */
  async function deleteRecord(id) {
    const res = await fetch(`${BASE}/${id}`, { method: 'DELETE' });
    if (!res.ok) throw new Error('刪除紀錄失敗');
    return res.json();
  }

  return { getRecords, addRecord, deleteRecord };
})();
