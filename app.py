"""
冰箱精灵 - Flask主程序
基于冰箱内容分析的智能饮食推荐系统
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
import json
from datetime import datetime

from models.recommender import Recommender

app = Flask(__name__)
app.secret_key = 'fridge精灵-secret-key-2024'

# 获取数据文件路径
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
RECIPES_PATH = os.path.join(DATA_DIR, 'recipes.json')
USERS_PATH = os.path.join(DATA_DIR, 'users.json')

# 初始化推荐引擎
recommender = Recommender(RECIPES_PATH, USERS_PATH)


def load_ingredients():
    """加载食材数据"""
    with open(os.path.join(DATA_DIR, 'ingredients.json'), 'r', encoding='utf-8') as f:
        return json.load(f)


def load_users():
    """加载用户数据"""
    with open(USERS_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_users(users):
    """保存用户数据"""
    with open(USERS_PATH, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


# ==================== 页面路由 ====================

@app.route('/')
def index():
    """首页"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user = recommender.users.get(user_id)
    
    if not user:
        return redirect(url_for('login'))
    
    # 获取推荐
    recommendations = recommender.recommend(user_id, k=10, n=6)
    
    # 获取热门菜谱
    popular = recommender.get_popular_recipes(6)
    
    return render_template('index.html', 
                           user=user,
                           recommendations=recommendations,
                           popular=popular)


@app.route('/login')
def login():
    """登录页"""
    users = list(recommender.users.values())
    return render_template('login.html', users=users)


@app.route('/login/<int:user_id>', methods=['POST'])
def do_login(user_id):
    """执行登录"""
    if user_id in recommender.users:
        session['user_id'] = user_id
        return jsonify({'success': True, 'redirect': url_for('index')})
    return jsonify({'success': False, 'message': '用户不存在'})


@app.route('/logout')
def logout():
    """退出登录"""
    session.pop('user_id', None)
    return redirect(url_for('login'))


@app.route('/fridge')
def fridge():
    """冰箱管理页"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user = recommender.users.get(user_id)
    
    if not user:
        return redirect(url_for('login'))
    
    # 获取食材分类
    ingredients = load_ingredients()
    categories = {}
    for ing in ingredients:
        cat = ing['category']
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(ing)
    
    return render_template('fridge.html', 
                           user=user,
                           ingredients=ingredients,
                           categories=categories)


@app.route('/recommend')
def recommend():
    """推荐页"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user = recommender.users.get(user_id)
    
    if not user:
        return redirect(url_for('login'))
    
    # 获取推荐
    recommendations = recommender.recommend(user_id, k=10, n=12)
    
    return render_template('recommend.html', 
                           user=user,
                           recommendations=recommendations)


@app.route('/recipe/<int:recipe_id>')
def recipe_detail(recipe_id):
    """菜谱详情页"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user = recommender.users.get(user_id)
    
    if not user:
        return redirect(url_for('login'))
    
    recipe = recommender.get_recipe_by_id(recipe_id)
    
    if not recipe:
        return "菜谱不存在", 404
    
    # 检查用户是否已评分
    user_rating = 0
    history = user.get('history', [])
    for h in history:
        if h['recipe_id'] == recipe_id:
            user_rating = h['rating']
            break
    
    # 获取冰箱食材
    fridge = set(user.get('fridge', []))
    recipe_ingredients = set(recipe.get('ingredients', []))
    
    # 检查食材匹配情况
    ingredient_status = []
    for ing in recipe.get('ingredients', []):
        is_available = any(ing in f or f in ing for f in fridge)
        ingredient_status.append({
            'name': ing,
            'available': is_available
        })
    
    return render_template('recipe.html', 
                           user=user,
                           recipe=recipe,
                           user_rating=user_rating,
                           ingredient_status=ingredient_status)


@app.route('/history')
def history():
    """历史记录页"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    user = recommender.users.get(user_id)
    
    if not user:
        return redirect(url_for('login'))
    
    # 获取历史记录
    history_records = recommender.get_user_history(user_id)
    
    return render_template('history.html', 
                           user=user,
                           history=history_records)


# ==================== API接口 ====================

@app.route('/api/ingredients')
def api_ingredients():
    """获取食材列表"""
    ingredients = load_ingredients()
    return jsonify({'success': True, 'data': ingredients})


@app.route('/api/fridge')
def api_fridge():
    """获取当前用户冰箱内容"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'})
    
    user_id = session['user_id']
    user = recommender.users.get(user_id)
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'})
    
    return jsonify({
        'success': True, 
        'data': user.get('fridge', [])
    })


@app.route('/api/fridge/add', methods=['POST'])
def api_fridge_add():
    """添加食材到冰箱"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'})
    
    data = request.get_json()
    ingredient = data.get('ingredient')
    
    if not ingredient:
        return jsonify({'success': False, 'message': '食材名称不能为空'})
    
    user_id = session['user_id']
    recommender.add_to_fridge(user_id, ingredient)
    
    # 保存到文件
    users_list = load_users()
    for u in users_list:
        if u['id'] == user_id:
            if ingredient not in u.get('fridge', []):
                u.setdefault('fridge', []).append(ingredient)
            break
    save_users(users_list)
    
    return jsonify({
        'success': True,
        'message': f'已添加 {ingredient} 到冰箱'
    })


@app.route('/api/fridge/remove', methods=['POST'])
def api_fridge_remove():
    """从冰箱移除食材"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'})
    
    data = request.get_json()
    ingredient = data.get('ingredient')
    
    if not ingredient:
        return jsonify({'success': False, 'message': '食材名称不能为空'})
    
    user_id = session['user_id']
    recommender.remove_from_fridge(user_id, ingredient)
    
    # 保存到文件
    users_list = load_users()
    for u in users_list:
        if u['id'] == user_id:
            if ingredient in u.get('fridge', []):
                u['fridge'].remove(ingredient)
            break
    save_users(users_list)
    
    return jsonify({
        'success': True,
        'message': f'已从冰箱移除 {ingredient}'
    })


@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    """获取推荐菜谱"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'})
    
    data = request.get_json() or {}
    n = data.get('n', 10)
    
    user_id = session['user_id']
    user = recommender.users.get(user_id)
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'})
    
    # 检查冰箱是否有食材
    fridge = user.get('fridge', [])
    
    if fridge:
        # 有冰箱数据，使用协同过滤推荐
        recommendations = recommender.recommend(user_id, k=10, n=n)
    else:
        # 无冰箱数据，返回热门菜谱
        popular = recommender.get_popular_recipes(n)
        recommendations = [{'recipe': p['recipe'], 'score': p['avg_rating'], 
                          'similarity_score': 0, 'ingredient_match': 0} 
                         for p in popular]
    
    return jsonify({
        'success': True,
        'data': recommendations
    })


@app.route('/api/recipe/<int:recipe_id>')
def api_recipe(recipe_id):
    """获取菜谱详情"""
    recipe = recommender.get_recipe_by_id(recipe_id)
    
    if not recipe:
        return jsonify({'success': False, 'message': '菜谱不存在'})
    
    return jsonify({'success': True, 'data': recipe})


@app.route('/api/recipe/<int:recipe_id>/rate', methods=['POST'])
def api_rate_recipe(recipe_id):
    """为菜谱评分"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'})
    
    data = request.get_json()
    rating = data.get('rating')
    
    if not rating or rating < 1 or rating > 5:
        return jsonify({'success': False, 'message': '评分必须在1-5之间'})
    
    user_id = session['user_id']
    recommender.add_rating(user_id, recipe_id, rating)
    
    # 保存到文件
    users_list = load_users()
    for u in users_list:
        if u['id'] == user_id:
            # 查找是否已有该菜谱的评分
            found = False
            for h in u.get('history', []):
                if h['recipe_id'] == recipe_id:
                    h['rating'] = rating
                    h['date'] = datetime.now().strftime('%Y-%m-%d')
                    found = True
                    break
            if not found:
                u.setdefault('history', []).append({
                    'recipe_id': recipe_id,
                    'rating': rating,
                    'date': datetime.now().strftime('%Y-%m-%d')
                })
            break
    save_users(users_list)
    
    return jsonify({
        'success': True,
        'message': f'已为菜谱评分 {rating} 星'
    })


@app.route('/api/history')
def api_history():
    """获取历史记录"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'})
    
    user_id = session['user_id']
    history = recommender.get_user_history(user_id)
    
    return jsonify({
        'success': True,
        'data': history
    })


@app.route('/api/users')
def api_users():
    """获取用户列表"""
    users = [{'id': u['id'], 'name': u['name']} for u in recommender.users.values()]
    return jsonify({'success': True, 'data': users})


@app.route('/api/user')
def api_user():
    """获取当前用户信息"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'})
    
    user_id = session['user_id']
    user = recommender.users.get(user_id)
    
    if not user:
        return jsonify({'success': False, 'message': '用户不存在'})
    
    return jsonify({
        'success': True,
        'data': {
            'id': user['id'],
            'name': user['name'],
            'fridge': user.get('fridge', []),
            'history_count': len(user.get('history', []))
        }
    })


# ==================== 启动应用 ====================

if __name__ == '__main__':
    print("""
╔═══════════════════════════════════════════════════════════╗
║                    冰箱精灵 - 启动中...                      ║
║                                                           ║
║   🌐 访问地址: http://127.0.0.1:5000                       ║
║   📦 智能饮食推荐系统 - 基于协同过滤算法                     ║
║   👨‍🍳 让你的冰箱食材变成美味佳肴！                          ║
╚═══════════════════════════════════════════════════════════╝
    """)
    app.run(debug=False, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
