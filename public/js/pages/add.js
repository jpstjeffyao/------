/**
 * 支出輸入頁面模組
 * 提供表單讓使用者輸入日期、金額、類別與備註
 */

const AddPage = (() => {
  /**
   * 渲染支出輸入頁面
   * @param {HTMLElement} container 頁面容器
   */
  function render(container) {
    const categories = getAllCategories();
    const today = getTodayStr();

    container.innerHTML = `
      <div style="max-width:560px;margin:0 auto;">
        <div class="card">
          <h2 class="section-title" style="margin-bottom:var(--space-md);text-align:center;">新增支出</h2>

          <!-- 金額輸入 -->
          <div class="form-group" style="text-align:center;">
            <label class="form-label" style="text-align:center;">金額 (NT$)</label>
            <input type="number" id="add-amount" class="form-input form-input--lg"
                   placeholder="0" min="1" step="1" inputmode="numeric" autofocus>
          </div>

          <!-- 日期選擇 -->
          <div class="form-group">
            <label class="form-label">日期</label>
            <input type="date" id="add-date" class="form-input" value="${today}" max="${today}">
          </div>

          <!-- 類別選擇 (Chip 式) -->
          <div class="form-group">
            <label class="form-label">類別</label>
            <div class="chip-group" id="add-category-group">
              ${categories.map(c => `
                <button type="button" class="chip" data-category="${c.key}">
                  <span class="chip__emoji">${c.emoji}</span>
                  <span>${c.name}</span>
                </button>
              `).join('')}
            </div>
          </div>

          <!-- 備註 -->
          <div class="form-group">
            <label class="form-label">備註 <span style="font-weight:400;color:var(--outline);">(選填)</span></label>
            <input type="text" id="add-note" class="form-input" placeholder="例如：午餐、加油...">
          </div>

          <!-- 儲存按鈕 -->
          <button type="button" id="add-submit" class="btn btn--primary btn--lg" style="width:100%;margin-top:8px;">
            💾 儲存紀錄
          </button>
        </div>
      </div>
    `;

    // 綁定事件
    initEvents();
  }

  /**
   * 初始化事件監聽器
   */
  function initEvents() {
    let selectedCategory = null;

    // 類別 Chip 點擊切換
    const chipGroup = document.getElementById('add-category-group');
    if (chipGroup) {
      chipGroup.addEventListener('click', (e) => {
        const chip = e.target.closest('.chip');
        if (!chip) return;

        // 移除其他 chip 的 active 狀態
        chipGroup.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        selectedCategory = chip.dataset.category;
      });
    }

    // 儲存按鈕點擊
    const submitBtn = document.getElementById('add-submit');
    if (submitBtn) {
      submitBtn.addEventListener('click', async () => {
        const amount = document.getElementById('add-amount').value;
        const date = document.getElementById('add-date').value;
        const note = document.getElementById('add-note').value.trim();

        // 驗證
        if (!amount || Number(amount) <= 0) {
          showToast('請輸入有效金額', 'error');
          document.getElementById('add-amount').focus();
          return;
        }
        if (!date) {
          showToast('請選擇日期', 'error');
          return;
        }
        if (!selectedCategory) {
          showToast('請選擇類別', 'error');
          return;
        }

        // 停用按鈕防止重複提交
        submitBtn.disabled = true;
        submitBtn.textContent = '儲存中...';

        try {
          await API.addRecord({
            date,
            category: selectedCategory,
            amount: Number(amount),
            note,
          });

          // 顯示成功動畫
          showSuccessAnimation();

          // 1.5 秒後重設表單
          setTimeout(() => {
            removeSuccessAnimation();
            // 重設表單
            document.getElementById('add-amount').value = '';
            document.getElementById('add-note').value = '';
            chipGroup.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
            selectedCategory = null;
            submitBtn.disabled = false;
            submitBtn.textContent = '💾 儲存紀錄';
            document.getElementById('add-amount').focus();
          }, 1500);

        } catch (err) {
          showToast('儲存失敗，請重試', 'error');
          submitBtn.disabled = false;
          submitBtn.textContent = '💾 儲存紀錄';
        }
      });
    }

    // Enter 鍵快速提交
    const amountInput = document.getElementById('add-amount');
    const noteInput = document.getElementById('add-note');
    [amountInput, noteInput].forEach(input => {
      if (input) {
        input.addEventListener('keydown', (e) => {
          if (e.key === 'Enter') submitBtn.click();
        });
      }
    });
  }

  /**
   * 顯示儲存成功動畫
   */
  function showSuccessAnimation() {
    const overlay = document.createElement('div');
    overlay.className = 'success-overlay';
    overlay.id = 'success-overlay';
    overlay.innerHTML = `
      <div class="success-card">
        <div class="success-card__icon">✅</div>
        <div class="success-card__text">紀錄已儲存！</div>
      </div>
    `;
    document.body.appendChild(overlay);
  }

  /**
   * 移除成功動畫
   */
  function removeSuccessAnimation() {
    const overlay = document.getElementById('success-overlay');
    if (overlay) overlay.remove();
  }

  return { render };
})();
