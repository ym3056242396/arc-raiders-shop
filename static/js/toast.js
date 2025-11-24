// 美观的提示组件系统

// Toast 提示
function showToast(message, type = 'info', duration = 3000) {
    // 移除已存在的 toast
    const existingToast = document.querySelector('.toast-container');
    if (existingToast) {
        existingToast.remove();
    }
    
    // 创建 toast 容器
    const toastContainer = document.createElement('div');
    toastContainer.className = 'toast-container';
    
    // 创建 toast
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    // 图标
    const icons = {
        success: '✓',
        error: '✕',
        warning: '⚠',
        info: 'ℹ'
    };
    
    // 内容
    toast.innerHTML = `
        <div class="toast-icon">${icons[type] || icons.info}</div>
        <div class="toast-message">${message}</div>
        <button class="toast-close" onclick="this.closest('.toast-container').remove()">×</button>
    `;
    
    toastContainer.appendChild(toast);
    document.body.appendChild(toastContainer);
    
    // 显示动画
    setTimeout(() => {
        toastContainer.classList.add('show');
    }, 10);
    
    // 自动关闭
    if (duration > 0) {
        setTimeout(() => {
            hideToast(toastContainer);
        }, duration);
    }
    
    return toastContainer;
}

function hideToast(toastContainer) {
    if (toastContainer) {
        toastContainer.classList.remove('show');
        setTimeout(() => {
            if (toastContainer.parentNode) {
                toastContainer.parentNode.removeChild(toastContainer);
            }
        }, 300);
    }
}

// 确认对话框
function showConfirm(message, title = '确认', confirmText = '确定', cancelText = '取消') {
    return new Promise((resolve) => {
        // 创建遮罩层
        const overlay = document.createElement('div');
        overlay.className = 'confirm-overlay';
        
        // 创建对话框
        const dialog = document.createElement('div');
        dialog.className = 'confirm-dialog';
        
        dialog.innerHTML = `
            <div class="confirm-header">
                <h3 class="confirm-title">${title}</h3>
            </div>
            <div class="confirm-body">
                <p class="confirm-message">${message}</p>
            </div>
            <div class="confirm-footer">
                <button class="confirm-btn confirm-btn-cancel">${cancelText}</button>
                <button class="confirm-btn confirm-btn-ok">${confirmText}</button>
            </div>
        `;
        
        overlay.appendChild(dialog);
        document.body.appendChild(overlay);
        
        // 显示动画
        setTimeout(() => {
            overlay.classList.add('show');
        }, 10);
        
        // 确定按钮
        const okBtn = dialog.querySelector('.confirm-btn-ok');
        okBtn.addEventListener('click', () => {
            hideConfirm(overlay);
            resolve(true);
        });
        
        // 取消按钮
        const cancelBtn = dialog.querySelector('.confirm-btn-cancel');
        cancelBtn.addEventListener('click', () => {
            hideConfirm(overlay);
            resolve(false);
        });
        
        // 点击遮罩层关闭
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                hideConfirm(overlay);
                resolve(false);
            }
        });
        
        // ESC 键关闭
        const handleEsc = (e) => {
            if (e.key === 'Escape') {
                hideConfirm(overlay);
                resolve(false);
                document.removeEventListener('keydown', handleEsc);
            }
        };
        document.addEventListener('keydown', handleEsc);
    });
}

function hideConfirm(overlay) {
    if (overlay) {
        overlay.classList.remove('show');
        setTimeout(() => {
            if (overlay.parentNode) {
                overlay.parentNode.removeChild(overlay);
            }
        }, 300);
    }
}

// 导出到全局
window.showToast = showToast;
window.showConfirm = showConfirm;

