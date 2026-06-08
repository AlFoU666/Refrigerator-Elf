/**
 * 冰箱精灵 - 前端交互逻辑
 */

// 全局变量
let currentUser = null;
let currentPage = 'index';

// ==================== 页面初始化 ====================

document.addEventListener('DOMContentLoaded', function() {
    // 初始化粒子效果
    initParticles();
    
    // 检查登录状态
    checkLoginStatus();
    
    // 绑定导航事件
    bindNavigationEvents();
    
    // 绑定表单事件
    bindFormEvents();
});

// ==================== 粒子效果 ====================

function initParticles() {
    if (typeof particlesJS === 'function') {
        particlesJS('particles-js', {
            particles: {
                number: { value: 80, density: { enable: true, value_area: 800 } },
                color: { value: '#00d2ff' },
                shape: { type: 'circle' },
                opacity: { value: 0.5, random: true, anim: { enable: true, speed: 1, opacity_min: 0.1 } },
                size: { value: 3, random: true, anim: { enable: true, speed: 3, size_min: 0.1 } },
                line_linked: { enable: true, distance: 150, color: '#00d2ff', opacity: 0.4, width: 1 }
            },
            interactivity: {
                detect_on: 'canvas',
                events: {
                    onhover: { enable: true, mode: 'grab' },
                    onclick: { enable: true, mode: 'push' },
                    resize: true
                },
                modes: {
                    grab: { distance: 100, line_linked: { opacity: 0.5 } },
                    push: { particles_nb: 4 }
                }
            },
            retina_detect: true
        });
    }
}

// ==================== 登录相关 ====================

function checkLoginStatus() {
    fetch('/api/user')
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                currentUser = data.data;
                updateUserInfo(data.data);
            }
        })
        .catch(err => console.log('未登录'));
}

function doLogin(userId) {
    fetch(`/login/${userId}`, { method: 'POST' })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                window.location.href = data.redirect;
            } else {
                showToast(data.message || '登录失败', 'error');
            }
        })
        .catch(err => showToast('登录失败', 'error'));
}

function doLogout() {
    fetch('/logout')
        .then(() => {
            currentUser = null;
            window.location.href = '/login';
        });
}

function updateUserInfo(user) {
    const userNameEl = document.getElementById('user-name');
    if (userNameEl) {
        userNameEl.textContent = user.name;
    }
}

// ==================== 导航相关 ====================

function bindNavigationEvents() {
    // 导航链接
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const page = this.getAttribute('data-page');
            navigateTo(page);
        });
    });
}

function navigateTo(page) {
    switch(page) {
        case 'index':
            window.location.href = '/';
            break;
        case 'fridge':
            window.location.href = '/fridge';
            break;
        case 'recommend':
            window.location.href = '/recommend';
            break;
        case 'history':
            window.location.href = '/history';
            break;
        case 'logout':
            doLogout();
            break;
    }
}

// ==================== 冰箱管理 ====================

function addToFridge(ingredient) {
    fetch('/api/fridge/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ingredient: ingredient })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showToast(data.message, 'success');
            // 刷新页面或更新UI
            setTimeout(() => location.reload(), 500);
        } else {
            showToast(data.message || '添加失败', 'error');
        }
    })
    .catch(err => showToast('添加失败', 'error'));
}

function removeFromFridge(ingredient) {
    fetch('/api/fridge/remove', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ingredient: ingredient })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showToast(data.message, 'success');
            setTimeout(() => location.reload(), 500);
        } else {
            showToast(data.message || '移除失败', 'error');
        }
    })
    .catch(err => showToast('移除失败', 'error'));
}

// ==================== 菜谱评分 ====================

function rateRecipe(recipeId, rating) {
    fetch(`/api/recipe/${recipeId}/rate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ rating: rating })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showToast(data.message, 'success');
            // 更新星级显示
            updateStarDisplay(recipeId, rating);
        } else {
            showToast(data.message || '评分失败', 'error');
        }
    })
    .catch(err => showToast('评分失败', 'error'));
}

function updateStarDisplay(recipeId, rating) {
    const stars = document.querySelectorAll(`[data-recipe="${recipeId}"] .star`);
    stars.forEach((star, index) => {
        if (index < rating) {
            star.classList.add('active');
        } else {
            star.classList.remove('active');
        }
    });
}

// ==================== 推荐刷新 ====================

function refreshRecommendations() {
    const container = document.getElementById('recommendations-container');
    if (!container) return;
    
    container.innerHTML = '<div class="loading"><div class="spinner"></div><p>正在生成推荐...</p></div>';
    
    fetch('/api/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ n: 12 })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success && data.data.length > 0) {
            renderRecommendations(data.data);
        } else {
            container.innerHTML = '<div class="empty-state"><p>暂无推荐，请先添加冰箱食材</p></div>';
        }
    })
    .catch(err => {
        container.innerHTML = '<div class="error-state"><p>加载失败，请重试</p></div>';
    });
}

function renderRecommendations(recommendations) {
    const container = document.getElementById('recommendations-container');
    if (!container) return;
    
    let html = '<div class="recommendations-grid">';
    
    recommendations.forEach(rec => {
        const recipe = rec.recipe;
        html += `
            <div class="recipe-card" onclick="goToRecipe(${recipe.id})">
                <div class="recipe-header">
                    <h3>${recipe.name}</h3>
                    <span class="recipe-cuisine">${recipe.cuisine}</span>
                </div>
                <div class="recipe-info">
                    <span class="difficulty ${recipe.difficulty}">${recipe.difficulty}</span>
                    <span class="cooking-time">⏱️ ${recipe.cooking_time}分钟</span>
                </div>
                <div class="recipe-tags">
                    ${(recipe.tags || []).slice(0, 3).map(tag => `<span class="tag">${tag}</span>`).join('')}
                </div>
                <div class="recipe-score">
                    <div class="score-bar">
                        <div class="score-fill" style="width: ${rec.score / 5 * 100}%"></div>
                    </div>
                    <span class="score-text">匹配度 ${Math.round(rec.score / 5 * 100)}%</span>
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

// ==================== 页面跳转 ====================

function goToRecipe(recipeId) {
    window.location.href = `/recipe/${recipeId}`;
}

// ==================== 表单处理 ====================

function bindFormEvents() {
    // 搜索框
    const searchInput = document.getElementById('search-input');
    if (searchInput) {
        searchInput.addEventListener('input', debounce(handleSearch, 300));
    }
}

function handleSearch(keyword) {
    if (!keyword || keyword.length < 2) return;
    
    // 搜索菜谱
    fetch('/api/recipes/search?q=' + encodeURIComponent(keyword))
        .then(res => res.json())
        .then(data => {
            // 显示搜索结果
            console.log(data);
        });
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// ==================== UI提示 ====================

function showToast(message, type = 'info') {
    // 创建toast元素
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <span class="toast-icon">${type === 'success' ? '✓' : type === 'error' ? '✗' : 'ℹ'}</span>
        <span class="toast-message">${message}</span>
    `;
    
    // 添加样式
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 12px 20px;
        background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#3b82f6'};
        color: white;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 10000;
        display: flex;
        align-items: center;
        gap: 8px;
        animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(toast);
    
    // 自动移除
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// 添加动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

// ==================== 导出函数供模板使用 ====================

window.doLogin = doLogin;
window.doLogout = doLogout;
window.addToFridge = addToFridge;
window.removeFromFridge = removeFromFridge;
window.rateRecipe = rateRecipe;
window.refreshRecommendations = refreshRecommendations;
window.goToRecipe = goToRecipe;
window.showToast = showToast;
