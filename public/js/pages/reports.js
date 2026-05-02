/**
 * 報表分析頁面模組
 * 顯示月度趨勢折線圖、類別圓餅圖與統計數據
 */

const ReportsPage = (() => {
  let currentYear;
  let currentMonthIndex; // 0-11

  /**
   * 渲染報表頁面
   * @param {HTMLElement} container 頁面容器
   */
  async function render(container) {
    const now = new Date();
    currentYear = now.getFullYear();
    currentMonthIndex = now.getMonth();

    container.innerHTML = `
      <!-- 月份選擇器 -->
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:var(--space-md);flex-wrap:wrap;gap:12px;">
        <div class="month-picker">
          <button class="month-picker__btn" id="report-prev-month">‹</button>
          <span class="month-picker__label" id="report-month-label"></span>
          <button class="month-picker__btn" id="report-next-month">›</button>
        </div>
      </div>

      <!-- 統計卡片 -->
      <div class="stats-grid" id="report-stats"></div>

      <!-- 圖表區域 -->
      <div class="report-grid">
        <!-- 每日支出趨勢 -->
        <div class="card">
          <div class="section-header">
            <h2 class="section-title">每日支出趨勢</h2>
          </div>
          <div class="chart-container">
            <canvas id="report-line-chart"></canvas>
          </div>
        </div>

        <!-- 類別分佈 -->
        <div class="card">
          <div class="section-header">
            <h2 class="section-title">類別分佈</h2>
          </div>
          <div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap;justify-content:center;">
            <div class="chart-container">
              <canvas id="report-pie-chart"></canvas>
            </div>
            <div id="report-pie-legend" style="min-width:140px;"></div>
          </div>
        </div>
      </div>
    `;

    // 月份切換事件
    document.getElementById('report-prev-month').addEventListener('click', () => {
      currentMonthIndex--;
      if (currentMonthIndex < 0) { currentMonthIndex = 11; currentYear--; }
      updateReport();
    });

    document.getElementById('report-next-month').addEventListener('click', () => {
      currentMonthIndex++;
      if (currentMonthIndex > 11) { currentMonthIndex = 0; currentYear++; }
      updateReport();
    });

    await updateReport();
  }

  /**
   * 更新報表資料與圖表
   */
  async function updateReport() {
    // 更新月份標籤
    const months = ['一月', '二月', '三月', '四月', '五月', '六月', '七月', '八月', '九月', '十月', '十一月', '十二月'];
    const labelEl = document.getElementById('report-month-label');
    if (labelEl) labelEl.textContent = `${currentYear} 年 ${months[currentMonthIndex]}`;

    // 取得紀錄
    let records = [];
    try {
      records = await API.getRecords();
    } catch (e) {
      return;
    }

    // 篩選當月紀錄
    const monthStr = `${currentYear}-${String(currentMonthIndex + 1).padStart(2, '0')}`;
    const monthRecords = records.filter(r => r.date.startsWith(monthStr));

    // 計算統計
    const total = monthRecords.reduce((s, r) => s + r.amount, 0);
    const daysInMonth = new Date(currentYear, currentMonthIndex + 1, 0).getDate();
    const dailyAvg = monthRecords.length > 0 ? Math.round(total / daysInMonth) : 0;

    // 最高單筆
    const maxRecord = monthRecords.reduce((max, r) => r.amount > (max?.amount || 0) ? r : max, null);
    // 最常類別
    const catCounts = {};
    monthRecords.forEach(r => { catCounts[r.category] = (catCounts[r.category] || 0) + 1; });
    const topCat = Object.entries(catCounts).sort((a, b) => b[1] - a[1])[0];
    const topCatInfo = topCat ? getCategoryInfo(topCat[0]) : null;

    // 統計卡片
    const statsEl = document.getElementById('report-stats');
    if (statsEl) {
      statsEl.innerHTML = `
        <div class="stat-card stat-card--primary">
          <div class="stat-card__label">當月總支出</div>
          <div class="stat-card__value">${formatCurrency(total)}</div>
          <div class="stat-card__sub">${monthRecords.length} 筆紀錄</div>
        </div>
        <div class="stat-card stat-card--secondary">
          <div class="stat-card__label">日均支出</div>
          <div class="stat-card__value">${formatCurrency(dailyAvg)}</div>
          <div class="stat-card__sub">以 ${daysInMonth} 天計算</div>
        </div>
        <div class="stat-card stat-card--tertiary">
          <div class="stat-card__label">最高單筆</div>
          <div class="stat-card__value">${maxRecord ? formatCurrency(maxRecord.amount) : '—'}</div>
          <div class="stat-card__sub">${maxRecord ? getCategoryInfo(maxRecord.category).name : '無資料'}</div>
        </div>
        <div class="stat-card stat-card--success">
          <div class="stat-card__label">最常類別</div>
          <div class="stat-card__value">${topCatInfo ? topCatInfo.emoji : '—'}</div>
          <div class="stat-card__sub">${topCatInfo ? topCatInfo.name + ' (' + topCat[1] + '筆)' : '無資料'}</div>
        </div>
      `;
    }

    // 每日支出折線圖資料
    const dailyData = {};
    for (let d = 1; d <= daysInMonth; d++) {
      dailyData[d] = 0;
    }
    monthRecords.forEach(r => {
      const day = parseInt(r.date.split('-')[2], 10);
      dailyData[day] += r.amount;
    });

    const lineLabels = Object.keys(dailyData).map(d => d + '日');
    const lineValues = Object.values(dailyData);

    // 繪製折線圖
    const lineCanvas = document.getElementById('report-line-chart');
    if (lineCanvas) {
      ChartUtil.drawLine(lineCanvas, lineLabels, lineValues, { height: 260 });
    }

    // 類別圓餅圖
    const categorySums = sumByCategory(monthRecords);
    const pieData = Object.entries(categorySums).map(([key, value]) => {
      const cat = getCategoryInfo(key);
      return { label: cat.name, value, color: cat.color };
    }).sort((a, b) => b.value - a.value);

    const pieCanvas = document.getElementById('report-pie-chart');
    if (pieCanvas) {
      ChartUtil.drawPie(pieCanvas, pieData, { size: 200 });
    }

    const legendEl = document.getElementById('report-pie-legend');
    if (legendEl) {
      legendEl.innerHTML = ChartUtil.createLegend(pieData);
    }
  }

  return { render };
})();
