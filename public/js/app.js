/**
 * 應用程式進入點
 * 初始化路由系統與全域事件監聽
 */

(function () {
  'use strict';

  // 等待 DOM 載入完成後初始化
  document.addEventListener('DOMContentLoaded', () => {
    // 初始化 SPA 路由
    Router.init();

    // 行動版漢堡選單事件
    const hamburgerBtn = document.getElementById('hamburger-btn');
    const sidebar = document.getElementById('sidebar');

    if (hamburgerBtn && sidebar) {
      hamburgerBtn.addEventListener('click', () => {
        sidebar.classList.toggle('open');
      });

      // 點擊外部關閉側邊欄
      document.addEventListener('click', (e) => {
        if (sidebar.classList.contains('open') &&
            !sidebar.contains(e.target) &&
            !hamburgerBtn.contains(e.target)) {
          sidebar.classList.remove('open');
        }
      });
    }

    // 更新頁面標頭日期
    updateHeaderDate();

    console.log('✨ 極簡記帳系統已初始化');
  });
})();
