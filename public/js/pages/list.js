/**
 * 支出明細頁面模組
 * 按日期分組顯示交易列表，支援搜尋、篩選與刪除
 */

const ListPage = (() => {
  const PAGE_SIZE = 15; // 每頁筆數
  let currentPage = 1;
  let allRecords = [];
  let filteredRecords = [];

  /**
   * 渲染支出明細頁面
   * @param {HTMLElement} container 頁面容器
   */
  async function render(container) {
    try {
      allRecords = await API.getRecords();
    } catch (e) {
      container.innerHTML = '<div class="empty-state"><div class="empty-state__icon">⚠️</div><div class="empty-state__title">載入失敗</div></div>';
      return;
    }

    // 依日期降序排列
    allRecords.sort((a, b) => b.date.localeCompare(a.date) || Number(b.id) - Number(a.id));
    filteredRecords = [...allRecords];
    currentPage = 1;

    const categories = getAllCategories();

    container.innerHTML = `
      <!-- 篩選工具列 -->
      <div class="filter-bar">
        <input type="text" id="list-search" class="form-input" placeholder="🔍 搜尋備註..." style="flex:1;min-width:180px;">
        <select id="list-category-filter" class="form-select">
          <option value="">全部類別</option>
          ${categories.map(c => `<option value="${c.key}">${c.emoji} ${c.name}</option>`).join('')}
        </select>
        <input type="date" id="list-date-from" class="form-input" placeholder="起始日期">
        <input type="date" id="list-date-to" class="form-input" placeholder="結束日期">
      </div>

      <!-- 結果統計 -->
      <div style="margin-bottom:var(--space-sm);display:flex;justify-content:space-between;align-items:center;">
        <span id="list-count" style="font-size:14px;font-weight:600;color:var(--outline);">共 ${filteredRecords.length} 筆</span>
        <span id="list-total" style="font-size:14px;font-weight:700;color:var(--error);">合計: ${formatCurrency(filteredRecords.reduce((s, r) => s + r.amount, 0))}</span>
      </div>

      <!-- 交易列表 -->
      <div id="list-content"></div>

      <!-- 分頁 -->
      <div class="pagination" id="list-pagination"></div>
    `;

    renderList();
    initFilterEvents(container);
  }

  /**
   * 渲染交易列表內容
   */
  function renderList() {
    const contentEl = document.getElementById('list-content');
    const paginationEl = document.getElementById('list-pagination');
    if (!contentEl) return;

    if (filteredRecords.length === 0) {
      contentEl.innerHTML = '<div class="empty-state"><div class="empty-state__icon">🔍</div><div class="empty-state__title">找不到紀錄</div><div class="empty-state__desc">嘗試調整篩選條件</div></div>';
      paginationEl.innerHTML = '';
      return;
    }

    // 分頁計算
    const totalPages = Math.ceil(filteredRecords.length / PAGE_SIZE);
    if (currentPage > totalPages) currentPage = totalPages;
    const start = (currentPage - 1) * PAGE_SIZE;
    const pageRecords = filteredRecords.slice(start, start + PAGE_SIZE);

    // 依日期分組
    const groups = groupByDate(pageRecords);
    const sortedDates = Object.keys(groups).sort((a, b) => b.localeCompare(a));

    let html = '';
    sortedDates.forEach(date => {
      const dayTotal = groups[date].reduce((s, r) => s + r.amount, 0);
      html += `<div class="date-group">
        <div class="date-group__header" style="display:flex;justify-content:space-between;">
          <span>${formatDate(date)}</span>
          <span style="color:var(--error);">${formatCurrency(dayTotal)}</span>
        </div>
        <div class="transaction-list">
          ${groups[date].map(r => renderItem(r)).join('')}
        </div>
      </div>`;
    });

    contentEl.innerHTML = html;

    // 分頁按鈕
    if (totalPages > 1) {
      let pagHtml = `<button class="pagination__btn" ${currentPage <= 1 ? 'disabled' : ''} data-page="${currentPage - 1}">← 上一頁</button>`;
      for (let i = 1; i <= totalPages; i++) {
        pagHtml += `<button class="pagination__btn ${i === currentPage ? 'active' : ''}" data-page="${i}">${i}</button>`;
      }
      pagHtml += `<button class="pagination__btn" ${currentPage >= totalPages ? 'disabled' : ''} data-page="${currentPage + 1}">下一頁 →</button>`;
      paginationEl.innerHTML = pagHtml;

      paginationEl.addEventListener('click', (e) => {
        const btn = e.target.closest('.pagination__btn');
        if (!btn || btn.disabled) return;
        currentPage = Number(btn.dataset.page);
        renderList();
        document.getElementById('list-content').scrollIntoView({ behavior: 'smooth' });
      });
    } else {
      paginationEl.innerHTML = '';
    }

    // 刪除按鈕事件
    contentEl.querySelectorAll('.transaction-item__delete').forEach(btn => {
      btn.addEventListener('click', async (e) => {
        const id = e.currentTarget.dataset.id;
        if (!confirm('確定要刪除這筆紀錄嗎？')) return;
        try {
          await API.deleteRecord(id);
          allRecords = allRecords.filter(r => r.id !== id);
          applyFilters();
          showToast('紀錄已刪除', 'success');
        } catch (err) {
          showToast('刪除失敗', 'error');
        }
      });
    });
  }

  /**
   * 渲染單筆交易項目（含刪除按鈕）
   * @param {Object} r 紀錄物件
   * @returns {string} HTML 字串
   */
  function renderItem(r) {
    const cat = getCategoryInfo(r.category);
    return `
      <div class="transaction-item">
        <div class="transaction-item__icon" style="background:${cat.color}15;">${cat.emoji}</div>
        <div class="transaction-item__info">
          <div class="transaction-item__category">${cat.name}</div>
          <div class="transaction-item__note">${r.note || '—'}</div>
        </div>
        <div style="text-align:right;">
          <div class="transaction-item__amount">-${formatCurrency(r.amount)}</div>
        </div>
        <div class="transaction-item__actions">
          <button class="transaction-item__delete" data-id="${r.id}" title="刪除">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>
            </svg>
          </button>
        </div>
      </div>`;
  }

  /**
   * 套用篩選條件
   */
  function applyFilters() {
    const search = (document.getElementById('list-search')?.value || '').toLowerCase();
    const catFilter = document.getElementById('list-category-filter')?.value || '';
    const dateFrom = document.getElementById('list-date-from')?.value || '';
    const dateTo = document.getElementById('list-date-to')?.value || '';

    filteredRecords = allRecords.filter(r => {
      if (search && !(r.note || '').toLowerCase().includes(search)) return false;
      if (catFilter && r.category !== catFilter) return false;
      if (dateFrom && r.date < dateFrom) return false;
      if (dateTo && r.date > dateTo) return false;
      return true;
    });

    currentPage = 1;

    // 更新統計
    const countEl = document.getElementById('list-count');
    const totalEl = document.getElementById('list-total');
    if (countEl) countEl.textContent = `共 ${filteredRecords.length} 筆`;
    if (totalEl) totalEl.textContent = `合計: ${formatCurrency(filteredRecords.reduce((s, r) => s + r.amount, 0))}`;

    renderList();
  }

  /**
   * 初始化篩選事件
   */
  function initFilterEvents() {
    ['list-search', 'list-category-filter', 'list-date-from', 'list-date-to'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.addEventListener('input', applyFilters);
    });
  }

  return { render };
})();
