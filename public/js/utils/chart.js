/**
 * Canvas 圖表繪製工具模組
 * 使用原生 Canvas API 繪製環形圖、折線圖與圓餅圖
 */

const ChartUtil = (() => {
  // 圖表配色方案
  const CHART_COLORS = [
    '#2d5bff', '#cd4800', '#873cf9', '#10b981',
    '#f59e0b', '#ec4899', '#6366f1', '#6b7280',
  ];

  /**
   * 繪製環形圖 (Doughnut Chart)
   * @param {HTMLCanvasElement} canvas 畫布元素
   * @param {Array} data 資料陣列 [{label, value, color?}]
   * @param {Object} opts 選項 {size, lineWidth, showLegend}
   */
  function drawDoughnut(canvas, data, opts = {}) {
    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    const size = opts.size || 220;

    // 設定高解析度畫布
    canvas.width = size * dpr;
    canvas.height = size * dpr;
    canvas.style.width = size + 'px';
    canvas.style.height = size + 'px';
    ctx.scale(dpr, dpr);

    const cx = size / 2;
    const cy = size / 2;
    const radius = size / 2 - 10;
    const lineWidth = opts.lineWidth || 28;
    const total = data.reduce((sum, d) => sum + d.value, 0);

    if (total === 0) {
      // 無資料時繪製灰色空圓
      ctx.beginPath();
      ctx.arc(cx, cy, radius, 0, Math.PI * 2);
      ctx.strokeStyle = '#e2e1ef';
      ctx.lineWidth = lineWidth;
      ctx.stroke();
      ctx.fillStyle = '#747688';
      ctx.font = '500 14px "Plus Jakarta Sans"';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('尚無資料', cx, cy);
      return;
    }

    let startAngle = -Math.PI / 2; // 從頂部開始

    // 繪製每個區段
    data.forEach((d, i) => {
      const sliceAngle = (d.value / total) * Math.PI * 2;
      const color = d.color || CHART_COLORS[i % CHART_COLORS.length];

      ctx.beginPath();
      ctx.arc(cx, cy, radius, startAngle, startAngle + sliceAngle);
      ctx.strokeStyle = color;
      ctx.lineWidth = lineWidth;
      ctx.lineCap = 'round';
      ctx.stroke();

      startAngle += sliceAngle;
    });

    // 中央總金額文字
    ctx.fillStyle = '#191b24';
    ctx.font = '800 22px "Plus Jakarta Sans"';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(formatCurrency(total), cx, cy - 8);

    ctx.fillStyle = '#747688';
    ctx.font = '500 12px "Plus Jakarta Sans"';
    ctx.fillText('本月支出', cx, cy + 14);
  }

  /**
   * 繪製折線圖 (Line Chart)
   * @param {HTMLCanvasElement} canvas 畫布元素
   * @param {Array} labels X 軸標籤
   * @param {Array} values Y 軸數值
   * @param {Object} opts 選項
   */
  function drawLine(canvas, labels, values, opts = {}) {
    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    const w = opts.width || canvas.parentElement.clientWidth || 600;
    const h = opts.height || 280;

    canvas.width = w * dpr;
    canvas.height = h * dpr;
    canvas.style.width = w + 'px';
    canvas.style.height = h + 'px';
    ctx.scale(dpr, dpr);

    if (!values.length || values.every(v => v === 0)) {
      ctx.fillStyle = '#747688';
      ctx.font = '500 14px "Plus Jakarta Sans"';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('尚無資料', w / 2, h / 2);
      return;
    }

    const padding = { top: 20, right: 20, bottom: 40, left: 70 };
    const chartW = w - padding.left - padding.right;
    const chartH = h - padding.top - padding.bottom;
    const maxVal = Math.max(...values) * 1.15 || 100;

    // 繪製 Y 軸網格線
    const gridLines = 5;
    ctx.strokeStyle = '#e2e1ef';
    ctx.lineWidth = 1;
    ctx.fillStyle = '#747688';
    ctx.font = '500 11px "Plus Jakarta Sans"';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';

    for (let i = 0; i <= gridLines; i++) {
      const y = padding.top + (chartH / gridLines) * i;
      const val = Math.round(maxVal - (maxVal / gridLines) * i);

      ctx.beginPath();
      ctx.setLineDash([4, 4]);
      ctx.moveTo(padding.left, y);
      ctx.lineTo(w - padding.right, y);
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.fillText(val.toLocaleString(), padding.left - 10, y);
    }

    // 繪製折線
    const stepX = chartW / (labels.length - 1 || 1);
    const points = values.map((v, i) => ({
      x: padding.left + stepX * i,
      y: padding.top + chartH - (v / maxVal) * chartH,
    }));

    // 漸層填充
    const gradient = ctx.createLinearGradient(0, padding.top, 0, h - padding.bottom);
    gradient.addColorStop(0, 'rgba(45, 91, 255, 0.15)');
    gradient.addColorStop(1, 'rgba(45, 91, 255, 0)');

    ctx.beginPath();
    ctx.moveTo(points[0].x, h - padding.bottom);
    points.forEach(p => ctx.lineTo(p.x, p.y));
    ctx.lineTo(points[points.length - 1].x, h - padding.bottom);
    ctx.closePath();
    ctx.fillStyle = gradient;
    ctx.fill();

    // 折線本身
    ctx.beginPath();
    points.forEach((p, i) => {
      if (i === 0) ctx.moveTo(p.x, p.y);
      else ctx.lineTo(p.x, p.y);
    });
    ctx.strokeStyle = '#2d5bff';
    ctx.lineWidth = 2.5;
    ctx.lineJoin = 'round';
    ctx.stroke();

    // 數據點圓點
    points.forEach(p => {
      ctx.beginPath();
      ctx.arc(p.x, p.y, 4, 0, Math.PI * 2);
      ctx.fillStyle = '#2d5bff';
      ctx.fill();
      ctx.beginPath();
      ctx.arc(p.x, p.y, 2, 0, Math.PI * 2);
      ctx.fillStyle = '#fff';
      ctx.fill();
    });

    // X 軸標籤
    ctx.fillStyle = '#747688';
    ctx.font = '500 11px "Plus Jakarta Sans"';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    labels.forEach((label, i) => {
      ctx.fillText(label, padding.left + stepX * i, h - padding.bottom + 10);
    });
  }

  /**
   * 繪製圓餅圖 (Pie Chart)
   * @param {HTMLCanvasElement} canvas 畫布元素
   * @param {Array} data 資料 [{label, value, color?}]
   * @param {Object} opts 選項
   */
  function drawPie(canvas, data, opts = {}) {
    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    const size = opts.size || 220;

    canvas.width = size * dpr;
    canvas.height = size * dpr;
    canvas.style.width = size + 'px';
    canvas.style.height = size + 'px';
    ctx.scale(dpr, dpr);

    const cx = size / 2;
    const cy = size / 2;
    const radius = size / 2 - 10;
    const total = data.reduce((s, d) => s + d.value, 0);

    if (total === 0) {
      ctx.beginPath();
      ctx.arc(cx, cy, radius, 0, Math.PI * 2);
      ctx.fillStyle = '#e2e1ef';
      ctx.fill();
      ctx.fillStyle = '#747688';
      ctx.font = '500 14px "Plus Jakarta Sans"';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('尚無資料', cx, cy);
      return;
    }

    let startAngle = -Math.PI / 2;

    data.forEach((d, i) => {
      const sliceAngle = (d.value / total) * Math.PI * 2;
      const color = d.color || CHART_COLORS[i % CHART_COLORS.length];

      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.arc(cx, cy, radius, startAngle, startAngle + sliceAngle);
      ctx.closePath();
      ctx.fillStyle = color;
      ctx.fill();

      // 白色分隔線
      ctx.strokeStyle = '#fff';
      ctx.lineWidth = 2;
      ctx.stroke();

      startAngle += sliceAngle;
    });
  }

  /**
   * 建立圖例元素
   * @param {Array} data 資料 [{label, value, color?}]
   * @returns {string} HTML 字串
   */
  function createLegend(data) {
    const total = data.reduce((s, d) => s + d.value, 0);
    return data.map((d, i) => {
      const color = d.color || CHART_COLORS[i % CHART_COLORS.length];
      const pct = total > 0 ? ((d.value / total) * 100).toFixed(1) : 0;
      return `<div style="display:flex;align-items:center;gap:8px;margin-bottom:6px;">
        <span style="width:12px;height:12px;border-radius:3px;background:${color};flex-shrink:0;"></span>
        <span style="font-size:13px;font-weight:500;color:#434656;flex:1;">${d.label}</span>
        <span style="font-size:13px;font-weight:700;color:#191b24;">${pct}%</span>
      </div>`;
    }).join('');
  }

  return { drawDoughnut, drawLine, drawPie, createLegend, CHART_COLORS };
})();
