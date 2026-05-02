/**
 * SPA 路由管理模組
 * 使用 hash-based 路由（#/、#/add、#/list、#/reports）
 */

const Router = (() => {
  // 路由定義：path → { title, page render function }
  const routes = {
    '/':        { title: '儀表板',   render: DashboardPage.render },
    '/add':     { title: '支出輸入', render: AddPage.render },
    '/list':    { title: '支出明細', render: ListPage.render },
    '/reports': { title: '報表分析', render: ReportsPage.render },
  };

  /**
   * 初始化路由系統
   * 監聽 hashchange 事件並處理首次載入
   */
  function init() {
    window.addEventListener('hashchange', handleRoute);
    // 首次載入
    handleRoute();
  }

  /**
   * 處理路由變化
   * 解析 hash 值，渲染對應頁面，更新導覽狀態
   */
  function handleRoute() {
    // 解析目前的 hash 路徑
    let hash = window.location.hash.replace('#', '') || '/';
    if (!routes[hash]) hash = '/';

    const route = routes[hash];
    const container = document.getElementById('app');
    const titleEl = document.getElementById('page-title');

    // 更新頁面標題
    if (titleEl) titleEl.textContent = route.title;
    document.title = `${route.title} | 極簡記帳`;

    // 頁面切換動畫：先移除再重新觸發
    container.style.animation = 'none';
    container.offsetHeight; // 強制重排
    container.style.animation = 'fadeIn 0.35s ease';

    // 渲染目標頁面
    route.render(container);

    // 更新側邊欄 active 狀態
    updateNavActive(hash);

    // 更新標頭日期
    updateHeaderDate();

    // 關閉行動版側邊欄
    const sidebar = document.getElementById('sidebar');
    if (sidebar) sidebar.classList.remove('open');
  }

  /**
   * 更新導覽列的 active 狀態
   * @param {string} hash 當前路由 hash
   */
  function updateNavActive(hash) {
    // 側邊欄連結
    document.querySelectorAll('.sidebar__link').forEach(link => {
      const page = link.dataset.page;
      const isActive =
        (hash === '/' && page === 'dashboard') ||
        (hash === '/add' && page === 'add') ||
        (hash === '/list' && page === 'list') ||
        (hash === '/reports' && page === 'reports');
      link.classList.toggle('active', isActive);
    });

    // 底部導覽連結
    document.querySelectorAll('.bottom-nav__link').forEach(link => {
      const page = link.dataset.page;
      const isActive =
        (hash === '/' && page === 'dashboard') ||
        (hash === '/add' && page === 'add') ||
        (hash === '/list' && page === 'list') ||
        (hash === '/reports' && page === 'reports');
      link.classList.toggle('active', isActive);
    });
  }

  return { init };
})();
