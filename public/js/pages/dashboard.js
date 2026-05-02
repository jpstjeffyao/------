/**
 * 儀表板頁面模組
 * 顯示本月總支出、今日支出、最近交易、類別分佈圖
 */

const DashboardPage = (() => {
  /**
   * 渲染儀表板頁面
   * @param {HTMLElement} container 頁面容器
   */
  async function render(container) {
    // 取得所有紀錄
    let records = [];
    try {
      records = await API.getRecords();
    } catch (e) {
      container.innerHTML = '<div class="empty-state"><div class="empty-state__icon">⚠️</div><div class="empty-state__title">載入失敗</div><div class="empty-state__desc">無法連接伺服器</div></div>';
      return;
    }

    const today = getTodayStr();
    const currentMonth = getCurrentMonthStr();

    // 計算統計數據
    const monthRecords = records.filter(r => r.date.startsWith(currentMonth));
    const todayRecords = records.filter(r => r.date === today);
    const monthTotal = monthRecords.reduce((s, r) => s + r.amount, 0);
    const todayTotal = todayRecords.reduce((s, r) => s + r.amount, 0);
    const monthCount = monthRecords.length;

    // 計算日均（已過天數）
    const now = new Date();
    const dayOfMonth = now.getDate();
    const dailyAvg = dayOfMonth > 0 ? Math.round(monthTotal / dayOfMonth) : 0;

    // 最近 5 筆交易（依日期排序）
    const recentRecords = [...records]
      .sort((a, b) => b.date.localeCompare(a.date) || Number(b.id) - Number(a.id))
      .slice(0, 5);

    // 類別加總（本月）
    const categorySums = sumByCategory(monthRecords);
    const chartData = Object.entries(categorySums).map(([key, value]) => {
      const cat = getCategoryInfo(key);
      return { label: cat.name, value, color: cat.color };
    }).sort((a, b) => b.value - a.value);

    // 建構 HTML
    container.innerHTML = `
      <!-- 統計卡片 -->
      <div class="stats-grid">
        <div class="stat-card stat-card--primary">
          <div class="stat-card__label">本月支出</div>
          <div class="stat-card__value">${formatCurrency(monthTotal)}</div>
          <div class="stat-card__sub">共 ${monthCount} 筆紀錄</div>
        </div>
        <div class="stat-card stat-card--secondary">
          <div class="stat-card__label">今日支出</div>
          <div class="stat-card__value">${formatCurrency(todayTotal)}</div>
          <div class="stat-card__sub">${todayRecords.length} 筆</div>
        </div>
        <div class="stat-card stat-card--tertiary">
          <div class="stat-card__label">日均支出</div>
          <div class="stat-card__value">${formatCurrency(dailyAvg)}</div>
          <div class="stat-card__sub">本月至今</div>
        </div>
        <div class="stat-card stat-card--success">
          <div class="stat-card__label">總紀錄數</div>
          <div class="stat-card__value">${records.length}</div>
          <div class="stat-card__sub">全部紀錄</div>
        </div>
      </div>

      <!-- 圖表與最近交易 -->
      <div class="report-grid">
        <!-- 類別分佈環形圖 -->
        <div class="card">
          <div class="section-header">
            <h2 class="section-title">類別分佈</h2>
          </div>
          <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap;justify-content:center;">
            <div class="chart-container">
              <canvas id="dashboard-doughnut"></canvas>
            </div>
            <div id="dashboard-legend" style="min-width:140px;"></div>
          </div>
        </div>

        <!-- 最近交易 -->
        <div class="card">
          <div class="section-header">
            <h2 class="section-title">最近交易</h2>
            <a href="#/list" class="btn btn--ghost" style="font-size:14px;">查看全部 →</a>
          </div>
          <div class="transaction-list" id="dashboard-recent">
            ${recentRecords.length === 0
              ? '<div class="empty-state"><div class="empty-state__icon">📝</div><div class="empty-state__title">尚無紀錄</div><div class="empty-state__desc">點擊「支出輸入」開始記帳</div><a href="#/add" class="btn btn--primary" style="margin-top:16px;">開始記帳</a></div>'
              : recentRecords.map(r => renderTransactionItem(r)).join('')
            }
          </div>
        </div>
      </div>
    `;

    // 繪製環形圖
    const doughnutCanvas = document.getElementById('dashboard-doughnut');
    if (doughnutCanvas) {
      ChartUtil.drawDoughnut(doughnutCanvas, chartData, { size: 200, lineWidth: 26 });
    }

    // 繪製圖例
    const legendEl = document.getElementById('dashboard-legend');
    if (legendEl) {
      legendEl.innerHTML = ChartUtil.createLegend(chartData);
    }
  }

  /**
   * 渲染單筆交易項目
   * @param {Object} record 紀錄物件
   * @returns {string} HTML 字串
   */
  function renderTransactionItem(record) {
    const cat = getCategoryInfo(record.category);
    return `
      <div class="transaction-item">
        <div class="transaction-item__icon" style="background:${cat.color}15;">${cat.emoji}</div>
        <div class="transaction-item__info">
          <div class="transaction-item__category">${cat.name}</div>
          <div class="transaction-item__note">${record.note || '—'}</div>
        </div>
        <div style="text-align:right;">
          <div class="transaction-item__amount">-${formatCurrency(record.amount)}</div>
          <div class="transaction-item__date">${formatDate(record.date)}</div>
        </div>
      </div>`;
  }

  return { render };
})();
