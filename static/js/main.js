// 全局变量
let currentPage = 'home';
let currentTradingPage = 1;
let currentFavoritesPage = 1;
let itemChart = null;
let socket = null;

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    initSidebar();
    initNavigation();
    initProfile();
    initSettings();
    initLogout();
    initTrading();
    initFavorites();
    initCart();
    initChat();
    loadTheme();
    // 页面加载时自动加载用户头像
    loadUserProfile();
});

// 侧边栏
function initSidebar() {
    const toggleBtn = document.getElementById('toggleSidebar');
    const sidebar = document.getElementById('sidebar');
    const toggleIcon = document.getElementById('toggleIcon');
    const toggleText = document.getElementById('toggleText');
    
    toggleBtn.addEventListener('click', function() {
        sidebar.classList.toggle('collapsed');
        if (sidebar.classList.contains('collapsed')) {
            toggleIcon.textContent = '☰';
            toggleText.textContent = '展开';
        } else {
            toggleIcon.textContent = '☰';
            toggleText.textContent = '收起';
        }
    });
}

// 导航
function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item[data-page]');
    const homeBtns = document.querySelectorAll('.home-btn[data-page]');
    
    navItems.forEach(item => {
        item.addEventListener('click', function(e) {
            e.preventDefault();
            const page = this.getAttribute('data-page');
            switchPage(page);
        });
    });
    
    homeBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const page = this.getAttribute('data-page');
            switchPage(page);
        });
    });
}

function switchPage(page) {
    // 隐藏所有页面
    document.querySelectorAll('.page').forEach(p => {
        p.style.display = 'none';
    });
    
    // 显示目标页面
    const targetPage = document.getElementById(page + 'Page');
    if (targetPage) {
        targetPage.style.display = 'block';
        currentPage = page;
        
        // 更新导航状态
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
        });
        const activeNav = document.querySelector(`.nav-item[data-page="${page}"]`);
        if (activeNav) {
            activeNav.classList.add('active');
        }
        
        // 加载页面数据
        if (page === 'trading') {
            loadTradingItems();
        } else if (page === 'favorites') {
            loadFavorites();
        } else if (page === 'cart') {
            loadCart();
        } else if (page === 'chat') {
            initChatSocket();
        }
    }
}

// 个人详情
function initProfile() {
    const avatarBtn = document.getElementById('avatarBtn');
    const profileModal = document.getElementById('profileModal');
    const closeModal = document.getElementById('closeProfileModal');
    const profileForm = document.getElementById('profileForm');
    const avatarFile = document.getElementById('avatarFile');
    
    avatarBtn.addEventListener('click', async function() {
        await loadUserProfile();
        profileModal.style.display = 'block';
    });
    
    closeModal.addEventListener('click', function() {
        profileModal.style.display = 'none';
    });
    
    window.addEventListener('click', function(e) {
        if (e.target === profileModal) {
            profileModal.style.display = 'none';
        }
    });
    
    avatarFile.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function(e) {
                document.getElementById('profileAvatarImg').src = e.target.result;
            };
            reader.readAsDataURL(file);
        }
    });
    
    profileForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const formData = {
            username: document.getElementById('profileUsername').value,
            account: document.getElementById('profileAccount').value,
            email: document.getElementById('profileEmail').value
        };
        
        const password = document.getElementById('profilePassword').value;
        if (password) {
            formData.password = password;
        }
        
        const avatarFile = document.getElementById('avatarFile').files[0];
        if (avatarFile) {
            // 这里应该上传到服务器，暂时使用base64
            const reader = new FileReader();
            reader.onload = function(e) {
                formData.avatar = e.target.result;
                updateProfile(formData);
            };
            reader.readAsDataURL(avatarFile);
        } else {
            await updateProfile(formData);
        }
    });
}

async function loadUserProfile() {
    try {
        const response = await fetch('/api/user/profile');
        const data = await response.json();
        
        if (data.success) {
            const user = data.data;
            // 更新左侧菜单栏头像
            const avatarImg = document.getElementById('avatarImg');
            if (avatarImg) {
                avatarImg.src = user.avatar || '/static/images/default-avatar.png';
            }
            
            // 如果个人详情弹框已打开，更新表单中的信息
            const profileUsername = document.getElementById('profileUsername');
            if (profileUsername) {
                profileUsername.value = user.username;
            }
            const profileAccount = document.getElementById('profileAccount');
            if (profileAccount) {
                profileAccount.value = user.account;
            }
            const profileEmail = document.getElementById('profileEmail');
            if (profileEmail) {
                profileEmail.value = user.email;
            }
            const profileAvatarImg = document.getElementById('profileAvatarImg');
            if (profileAvatarImg) {
                profileAvatarImg.src = user.avatar || '/static/images/default-avatar.png';
            }
        }
    } catch (error) {
        console.error('加载用户信息失败:', error);
    }
}

async function updateProfile(formData) {
    try {
        const response = await fetch('/api/user/profile', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('更新成功', 'success');
            document.getElementById('profileModal').style.display = 'none';
            await loadUserProfile();
        } else {
            showToast('更新失败: ' + data.message, 'error');
        }
    } catch (error) {
        console.error('更新失败:', error);
        showToast('更新失败，请稍后重试', 'error');
    }
}

// 设置
function initSettings() {
    const settingsBtn = document.getElementById('settingsBtn');
    const settingsModal = document.getElementById('settingsModal');
    const closeModal = document.getElementById('closeSettingsModal');
    const themeBtns = document.querySelectorAll('.theme-btn');
    
    settingsBtn.addEventListener('click', function() {
        settingsModal.style.display = 'block';
        const currentTheme = localStorage.getItem('theme') || 'light';
        themeBtns.forEach(btn => {
            if (btn.getAttribute('data-theme') === currentTheme) {
                btn.classList.add('active');
            } else {
                btn.classList.remove('active');
            }
        });
    });
    
    closeModal.addEventListener('click', function() {
        settingsModal.style.display = 'none';
    });
    
    window.addEventListener('click', function(e) {
        if (e.target === settingsModal) {
            settingsModal.style.display = 'none';
        }
    });
    
    themeBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const theme = this.getAttribute('data-theme');
            setTheme(theme);
            themeBtns.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
        });
    });
}

function loadTheme() {
    const theme = localStorage.getItem('theme') || 'light';
    setTheme(theme);
}

function setTheme(theme) {
    localStorage.setItem('theme', theme);
    document.documentElement.setAttribute('data-theme', theme);
}

// 退出登录
function initLogout() {
    const logoutBtn = document.getElementById('logoutBtn');
    
    logoutBtn.addEventListener('click', async function() {
        const confirmed = await showConfirm('确定要退出登录吗？', '退出登录', '确定', '取消');
        if (confirmed) {
            // 调用后端退出接口
            fetch('/logout', {
                method: 'GET',
                credentials: 'include'
            }).then(() => {
                showToast('已退出登录', 'success');
                setTimeout(() => {
                    window.location.href = '/login';
                }, 500);
            }).catch(error => {
                console.error('退出失败:', error);
                // 即使请求失败也跳转到登录页
                window.location.href = '/login';
            });
        }
    });
}

// 交易板
function initTrading() {
    const categoryFilters = document.querySelectorAll('.category-filter');
    categoryFilters.forEach(filter => {
        filter.addEventListener('change', function() {
            currentTradingPage = 1;
            loadTradingItems();
        });
    });
    
    // 搜索功能
    const searchInput = document.getElementById('tradingSearch');
    let searchTimeout;
    searchInput.addEventListener('input', function() {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => {
            currentTradingPage = 1;
            loadTradingItems();
        }, 500); // 防抖，500ms 后执行
    });
}

async function loadTradingItems(page = currentTradingPage) {
    // 显示加载状态
    const loadingEl = document.getElementById('tradingLoading');
    const errorEl = document.getElementById('tradingError');
    const tableEl = document.getElementById('tradingTable');
    
    loadingEl.style.display = 'block';
    errorEl.style.display = 'none';
    tableEl.style.display = 'none';
    
    // 获取筛选条件
    const selectedCategories = Array.from(document.querySelectorAll('.category-filter:checked'))
        .map(cb => cb.value);
    const searchKeyword = document.getElementById('tradingSearch').value.trim();
    
    // 构建请求 URL
    const params = new URLSearchParams({
        page: page,
        per_page: 10
    });
    
    // 添加分类筛选（支持多个分类）
    if (selectedCategories.length > 0) {
        selectedCategories.forEach(category => {
            params.append('category', category);
        });
    }
    
    // 添加搜索关键词
    if (searchKeyword) {
        params.append('search', searchKeyword);
    }
    
    try {
        const response = await fetch(`/api/items?${params.toString()}`);
        const data = await response.json();
        
        loadingEl.style.display = 'none';
        
        if (data.success) {
            tableEl.style.display = 'table';
            renderTradingTable(data.data);
            renderPagination('tradingPagination', data.page, Math.ceil(data.total / data.per_page), loadTradingItems);
            
            // 如果没有数据，显示提示
            if (data.data.length === 0) {
                const tbody = document.getElementById('tradingTableBody');
                tbody.innerHTML = '<tr><td colspan="5" style="text-align: center; padding: 40px; color: var(--text-color);">暂无商品数据</td></tr>';
            }
        } else {
            errorEl.textContent = data.message || '加载失败，请稍后重试';
            errorEl.style.display = 'block';
            showToast(data.message || '加载商品列表失败', 'error');
        }
    } catch (error) {
        console.error('加载交易板失败:', error);
        loadingEl.style.display = 'none';
        errorEl.textContent = '网络错误，请检查网络连接后重试';
        errorEl.style.display = 'block';
        showToast('加载商品列表失败，请稍后重试', 'error');
    }
}

function renderTradingTable(items) {
    const tbody = document.getElementById('tradingTableBody');
    tbody.innerHTML = '';
    
    items.forEach(item => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><img src="${item.icon || '/static/images/default-item.png'}" alt="${item.name}" class="item-icon"></td>
            <td>${item.name}</td>
            <td>¥${item.price.toFixed(2)}</td>
            <td>${getCategoryName(item.category)}</td>
            <td>
                <button class="btn btn-primary btn-small" onclick="showItemDetail(${item.id})">查看详情</button>
                <button class="btn btn-success btn-small" onclick="addToFavorites(${item.id})">收藏</button>
                <button class="btn btn-primary btn-small" onclick="addToCart(${item.id})">加入购物车</button>
                <button class="btn btn-success btn-small" onclick="buyItem(${item.id})">购买</button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function getCategoryName(category) {
    const names = {
        'weapon': '武器',
        'armor': '护甲',
        'accessory': '饰品'
    };
    return names[category] || category;
}

async function showItemDetail(itemId) {
    try {
        const response = await fetch(`/api/items/${itemId}`);
        const data = await response.json();
        
        if (data.success) {
            const item = data.data;
            const modal = document.getElementById('itemDetailModal');
            const content = document.getElementById('itemDetailContent');
            
            content.innerHTML = `
                <div style="display: flex; gap: 20px; margin-bottom: 20px;">
                    <img src="${item.icon || '/static/images/default-item.png'}" alt="${item.name}" style="width: 150px; height: 150px; object-fit: cover; border-radius: 10px;">
                    <div>
                        <h3>${item.name}</h3>
                        <p><strong>价格:</strong> ¥${item.price.toFixed(2)}</p>
                        <p><strong>分类:</strong> ${getCategoryName(item.category)}</p>
                        <p><strong>描述:</strong> ${item.description || '无'}</p>
                    </div>
                </div>
            `;
            
            modal.style.display = 'block';
            
            // 渲染图表
            renderItemChart(item.sales || []);
        }
    } catch (error) {
        console.error('加载详情失败:', error);
    }
}

function renderItemChart(sales) {
    const ctx = document.getElementById('itemChart');
    if (itemChart) {
        itemChart.destroy();
    }
    
    const dates = sales.map(s => s.date);
    const prices = sales.map(s => s.price);
    const volumes = sales.map(s => s.volume);
    
    itemChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: '价格',
                data: prices,
                borderColor: 'rgb(75, 192, 192)',
                backgroundColor: 'rgba(75, 192, 192, 0.2)',
                yAxisID: 'y'
            }, {
                label: '成交量',
                data: volumes,
                borderColor: 'rgb(255, 99, 132)',
                backgroundColor: 'rgba(255, 99, 132, 0.2)',
                yAxisID: 'y1'
            }]
        },
        options: {
            responsive: true,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    grid: {
                        drawOnChartArea: false,
                    },
                },
            }
        }
    });
}

document.getElementById('closeItemModal').addEventListener('click', function() {
    document.getElementById('itemDetailModal').style.display = 'none';
});

async function addToFavorites(itemId) {
    try {
        const response = await fetch('/api/favorites', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ item_id: itemId })
        });
        
        const data = await response.json();
        showToast(data.message, data.success ? 'success' : 'error');
    } catch (error) {
        console.error('收藏失败:', error);
        showToast('收藏失败，请稍后重试', 'error');
    }
}

async function addToCart(itemId) {
    try {
        const response = await fetch('/api/cart', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ item_id: itemId, quantity: 1 })
        });
        
        const data = await response.json();
        showToast(data.message, data.success ? 'success' : 'error');
    } catch (error) {
        console.error('加入购物车失败:', error);
        showToast('加入购物车失败，请稍后重试', 'error');
    }
}

async function buyItem(itemId) {
    showPaymentModal(0); // 简化处理，实际应该计算总价
}

// 收藏栏
function initFavorites() {
    const searchInput = document.getElementById('favoritesSearch');
    let searchTimeout;
    
    searchInput.addEventListener('input', function() {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => {
            currentFavoritesPage = 1;
            loadFavorites();
        }, 500);
    });
}

async function loadFavorites(page = currentFavoritesPage) {
    const search = document.getElementById('favoritesSearch').value;
    let url = `/api/favorites?page=${page}&per_page=10`;
    if (search) {
        url += '&search=' + encodeURIComponent(search);
    }
    
    try {
        const response = await fetch(url);
        const data = await response.json();
        
        if (data.success) {
            renderFavoritesTable(data.data);
            renderPagination('favoritesPagination', data.page, Math.ceil(data.total / data.per_page), loadFavorites);
        }
    } catch (error) {
        console.error('加载收藏栏失败:', error);
    }
}

function renderFavoritesTable(items) {
    const tbody = document.getElementById('favoritesTableBody');
    tbody.innerHTML = '';
    
    if (items.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align: center;">暂无收藏</td></tr>';
        return;
    }
    
    items.forEach(item => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><img src="${item.icon || '/static/images/default-item.png'}" alt="${item.name}" class="item-icon"></td>
            <td>${item.name}</td>
            <td>¥${item.price.toFixed(2)}</td>
            <td>${getCategoryName(item.category)}</td>
            <td>
                <button class="btn btn-primary btn-small" onclick="showItemDetail(${item.id})">查看详情</button>
                <button class="btn btn-danger btn-small" onclick="removeFromFavorites(${item.id})">取消收藏</button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

async function removeFromFavorites(itemId) {
    try {
        const response = await fetch('/api/favorites', {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ item_id: itemId })
        });
        
        const data = await response.json();
        showToast(data.message, data.success ? 'success' : 'error');
        loadFavorites();
    } catch (error) {
        console.error('取消收藏失败:', error);
        showToast('取消收藏失败，请稍后重试', 'error');
    }
}

// 购物车
function initCart() {
    document.getElementById('selectAllCheckbox').addEventListener('change', function() {
        const checkboxes = document.querySelectorAll('#cartTableBody input[type="checkbox"]');
        checkboxes.forEach(cb => {
            cb.checked = this.checked;
            updateCartItemSelection(cb.closest('tr').dataset.cartId, this.checked);
        });
    });
    
    document.getElementById('selectAllBtn').addEventListener('click', function() {
        document.getElementById('selectAllCheckbox').checked = true;
        document.getElementById('selectAllCheckbox').dispatchEvent(new Event('change'));
    });
    
    document.getElementById('clearCartBtn').addEventListener('click', async function() {
        const confirmed = await showConfirm('确定要清空购物车吗？', '清空购物车', '确定', '取消');
        if (confirmed) {
            clearCart();
        }
    });
    
    document.getElementById('buyAllBtn').addEventListener('click', function() {
        const selected = document.querySelectorAll('#cartTableBody input[type="checkbox"]:checked');
        if (selected.length === 0) {
            showToast('请选择要购买的商品', 'warning');
            return;
        }
        calculateTotal();
        showPaymentModal(calculateTotal());
    });
    
    document.getElementById('checkoutBtn').addEventListener('click', function() {
        const total = calculateTotal();
        if (total === 0) {
            showToast('请选择要购买的商品', 'warning');
            return;
        }
        showPaymentModal(total);
    });
}

async function loadCart() {
    try {
        const response = await fetch('/api/cart');
        const data = await response.json();
        
        if (data.success) {
            renderCartTable(data.data);
            calculateTotal();
        }
    } catch (error) {
        console.error('加载购物车失败:', error);
    }
}

function renderCartTable(items) {
    const tbody = document.getElementById('cartTableBody');
    tbody.innerHTML = '';
    
    if (items.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" style="text-align: center;">购物车为空</td></tr>';
        return;
    }
    
    items.forEach(item => {
        const tr = document.createElement('tr');
        tr.dataset.cartId = item.cart_id;
        tr.innerHTML = `
            <td><input type="checkbox" ${item.selected ? 'checked' : ''} onchange="updateCartItemSelection(${item.cart_id}, this.checked)"></td>
            <td><img src="${item.icon || '/static/images/default-item.png'}" alt="${item.name}" class="item-icon"></td>
            <td>${item.name}</td>
            <td>¥${item.price.toFixed(2)}</td>
            <td>
                <div class="quantity-control">
                    <button onclick="updateQuantity(${item.cart_id}, ${item.quantity - 1})">-</button>
                    <input type="number" value="${item.quantity}" min="1" onchange="updateQuantity(${item.cart_id}, parseInt(this.value))">
                    <button onclick="updateQuantity(${item.cart_id}, ${item.quantity + 1})">+</button>
                </div>
            </td>
            <td>¥${(item.price * item.quantity).toFixed(2)}</td>
            <td>
                <button class="btn btn-danger btn-small" onclick="removeFromCart(${item.cart_id})">删除</button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

async function updateCartItemSelection(cartId, selected) {
    try {
        await fetch('/api/cart', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ cart_id: cartId, selected: selected })
        });
        calculateTotal();
    } catch (error) {
        console.error('更新失败:', error);
    }
}

async function updateQuantity(cartId, quantity) {
    if (quantity < 1) quantity = 1;
    try {
        await fetch('/api/cart', {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ cart_id: cartId, quantity: quantity })
        });
        loadCart();
    } catch (error) {
        console.error('更新数量失败:', error);
    }
}

async function removeFromCart(cartId) {
    try {
        await fetch('/api/cart', {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ cart_id: cartId })
        });
        loadCart();
    } catch (error) {
        console.error('删除失败:', error);
    }
}

async function clearCart() {
    try {
        await fetch('/api/cart', {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ clear_all: true })
        });
        loadCart();
    } catch (error) {
        console.error('清空失败:', error);
    }
}

function calculateTotal() {
    const checkboxes = document.querySelectorAll('#cartTableBody input[type="checkbox"]:checked');
    let total = 0;
    
    checkboxes.forEach(cb => {
        const tr = cb.closest('tr');
        const price = parseFloat(tr.querySelector('td:nth-child(4)').textContent.replace('¥', ''));
        const quantity = parseInt(tr.querySelector('input[type="number"]').value);
        total += price * quantity;
    });
    
    document.getElementById('cartTotal').textContent = '¥' + total.toFixed(2);
    return total;
}

// 支付
function showPaymentModal(amount) {
    const modal = document.getElementById('paymentModal');
    modal.style.display = 'block';
    
    const paymentBtns = document.querySelectorAll('.payment-btn');
    paymentBtns.forEach(btn => {
        btn.onclick = function() {
            const type = this.getAttribute('data-type');
            processPayment(type, amount);
        };
    });
}

document.getElementById('closePaymentModal').addEventListener('click', function() {
    document.getElementById('paymentModal').style.display = 'none';
});

async function processPayment(type, amount) {
    try {
        const response = await fetch('/api/payment', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ type: type, amount: amount })
        });
        
        const data = await response.json();
        showToast(data.message, data.success ? 'success' : 'error');
        document.getElementById('paymentModal').style.display = 'none';
        // 这里应该清除已购买的商品
        loadCart();
    } catch (error) {
        console.error('支付失败:', error);
    }
}

// 聊天室
function initChat() {
    // Socket连接在switchPage时初始化
}

function initChatSocket() {
    if (socket) {
        return;
    }
    
    socket = io();
    
    socket.on('message', function(data) {
        addChatMessage(data);
    });
    
    const sendBtn = document.getElementById('sendBtn');
    const chatInput = document.getElementById('chatInput');
    
    sendBtn.addEventListener('click', sendMessage);
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
}

function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (message && socket) {
        socket.emit('chat_message', { message: message });
        input.value = '';
    }
}

function addChatMessage(data) {
    const messagesDiv = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'chat-message ' + data.type;
    
    if (data.type === 'system') {
        messageDiv.textContent = data.content;
    } else {
        messageDiv.innerHTML = `
            <strong>${data.username}:</strong> ${data.content}
            <small style="display: block; margin-top: 5px; opacity: 0.7;">${new Date(data.timestamp).toLocaleString()}</small>
        `;
    }
    
    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

// 分页
function renderPagination(containerId, currentPage, totalPages, callback) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';
    
    if (totalPages <= 1) return;
    
    // 上一页
    const prevBtn = document.createElement('button');
    prevBtn.textContent = '上一页';
    prevBtn.disabled = currentPage === 1;
    prevBtn.onclick = () => callback(currentPage - 1);
    container.appendChild(prevBtn);
    
    // 页码
    for (let i = 1; i <= totalPages; i++) {
        if (i === 1 || i === totalPages || (i >= currentPage - 2 && i <= currentPage + 2)) {
            const pageBtn = document.createElement('button');
            pageBtn.textContent = i;
            pageBtn.className = i === currentPage ? 'active' : '';
            pageBtn.onclick = () => callback(i);
            container.appendChild(pageBtn);
        } else if (i === currentPage - 3 || i === currentPage + 3) {
            const ellipsis = document.createElement('span');
            ellipsis.textContent = '...';
            ellipsis.style.padding = '8px';
            container.appendChild(ellipsis);
        }
    }
    
    // 下一页
    const nextBtn = document.createElement('button');
    nextBtn.textContent = '下一页';
    nextBtn.disabled = currentPage === totalPages;
    nextBtn.onclick = () => callback(currentPage + 1);
    container.appendChild(nextBtn);
}

// 将函数暴露到全局作用域，以便在HTML中调用
window.showItemDetail = showItemDetail;
window.addToFavorites = addToFavorites;
window.addToCart = addToCart;
window.buyItem = buyItem;
window.removeFromFavorites = removeFromFavorites;
window.updateCartItemSelection = updateCartItemSelection;
window.updateQuantity = updateQuantity;
window.removeFromCart = removeFromCart;

