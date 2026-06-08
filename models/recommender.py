"""
冰箱精灵 - 协同过滤推荐引擎
基于用户的协同过滤 (User-based Collaborative Filtering)
"""

import json
import math
from collections import defaultdict
from datetime import datetime

class Recommender:
    def __init__(self, recipes_path, users_path):
        """初始化推荐引擎，加载数据"""
        with open(recipes_path, 'r', encoding='utf-8') as f:
            self.recipes = {r['id']: r for r in json.load(f)}
        
        with open(users_path, 'r', encoding='utf-8') as f:
            self.users = {u['id']: u for u in json.load(f)}
        
        # 构建用户-菜谱评分矩阵
        self.user_item_matrix = self._build_user_item_matrix()
        
        # 计算用户相似度矩阵
        self.user_similarity = self._calculate_user_similarity()
    
    def _build_user_item_matrix(self):
        """构建用户-菜谱评分矩阵"""
        matrix = {}
        for user_id, user in self.users.items():
            matrix[user_id] = {}
            for rating in user.get('history', []):
                recipe_id = rating['recipe_id']
                matrix[user_id][recipe_id] = rating['rating']
        return matrix
    
    def _calculate_user_similarity(self):
        """使用余弦相似度计算用户相似度"""
        similarity = {}
        user_ids = list(self.user_item_matrix.keys())
        
        for i, u1 in enumerate(user_ids):
            similarity[u1] = {}
            for u2 in user_ids:
                if u1 == u2:
                    similarity[u1][u2] = 0  # 不与自己比较
                else:
                    sim = self._cosine_similarity(
                        self.user_item_matrix.get(u1, {}),
                        self.user_item_matrix.get(u2, {})
                    )
                    similarity[u1][u2] = sim
        
        return similarity
    
    def _cosine_similarity(self, dict1, dict2):
        """计算两个字典（评分向量）的余弦相似度"""
        # 找出共同评分的项目
        common_items = set(dict1.keys()) & set(dict2.keys())
        
        if len(common_items) == 0:
            return 0
        
        # 计算向量点积和模
        dot_product = sum(dict1[item] * dict2[item] for item in common_items)
        norm1 = math.sqrt(sum(v ** 2 for v in dict1.values()))
        norm2 = math.sqrt(sum(v ** 2 for v in dict2.values()))
        
        if norm1 == 0 or norm2 == 0:
            return 0
        
        return dot_product / (norm1 * norm2)
    
    def _get_k_nearest_neighbors(self, user_id, k=10):
        """获取与目标用户最相似的K个用户"""
        if user_id not in self.user_similarity:
            return []
        
        similarities = self.user_similarity[user_id]
        # 按相似度降序排序
        sorted_users = sorted(similarities.items(), key=lambda x: x[1], reverse=True)
        
        # 返回K个最相似的用户（排除自己）
        return sorted_users[:k]
    
    def _get_user_fridge_ingredients(self, user_id):
        """获取用户的冰箱食材列表"""
        if user_id not in self.users:
            return set()
        return set(self.users[user_id].get('fridge', []))
    
    def _can_make_recipe(self, fridge_ingredients, recipe):
        """检查用户是否有足够的食材做这道菜"""
        recipe_ingredients = set(recipe.get('ingredients', []))
        # 调料类食材通常默认有，这里只检查主要食材
        essential_ingredients = [i for i in recipe_ingredients 
                                 if i not in ['盐', '糖', '食用油', '生抽', '老抽', '料酒', 
                                             '姜', '葱', '蒜', '水', '淀粉', '黑胡椒']]
        
        if not essential_ingredients:
            return True
        
        # 至少需要有一半以上的主要食材
        match_count = sum(1 for ing in essential_ingredients 
                         if any(ing in f or f in ing for f in fridge_ingredients))
        return match_count >= len(essential_ingredients) * 0.5
    
    def recommend(self, user_id, k=10, n=10):
        """
        为用户生成推荐
        
        Args:
            user_id: 用户ID
            k: 参考的相似用户数量
            n: 返回的推荐数量
        
        Returns:
            推荐列表，每个元素包含菜谱信息和推荐分数
        """
        # 获取用户的冰箱食材
        fridge = self._get_user_fridge_ingredients(user_id)
        
        # 获取K个最相似的用户
        neighbors = self._get_k_nearest_neighbors(user_id, k)
        
        # 收集推荐候选
        candidates = defaultdict(float)
        recipe_count = defaultdict(int)
        
        for neighbor_id, similarity in neighbors:
            if similarity <= 0:
                continue
            
            neighbor_ratings = self.user_item_matrix.get(neighbor_id, {})
            
            for recipe_id, rating in neighbor_ratings.items():
                # 跳过用户已经评分的菜谱
                if user_id in self.user_item_matrix and recipe_id in self.user_item_matrix[user_id]:
                    continue
                
                # 加权评分
                candidates[recipe_id] += similarity * rating
                recipe_count[recipe_id] += 1
        
        # 归一化分数并过滤可做的菜
        recommendations = []
        for recipe_id, weighted_score in candidates.items():
            if recipe_id not in self.recipes:
                continue
            
            recipe = self.recipes[recipe_id]
            
            # 检查用户是否有足够的食材
            if not self._can_make_recipe(fridge, recipe):
                continue
            
            # 平均加权分数
            avg_score = weighted_score / recipe_count[recipe_id]
            
            # 计算食材匹配度
            recipe_ingredients = set(recipe.get('ingredients', []))
            essential_ingredients = [i for i in recipe_ingredients 
                                     if i not in ['盐', '糖', '食用油', '生抽', '老抽', '料酒', 
                                                 '姜', '葱', '蒜', '水', '淀粉', '黑胡椒']]
            
            if essential_ingredients:
                match_count = sum(1 for ing in essential_ingredients 
                                 if any(ing in f or f in ing for f in fridge))
                ingredient_match = match_count / len(essential_ingredients)
            else:
                ingredient_match = 1.0
            
            # 综合推荐分数 = 协同过滤分数 * 0.6 + 食材匹配度 * 0.4
            final_score = avg_score * 0.6 + ingredient_match * 5 * 0.4
            
            recommendations.append({
                'recipe': recipe,
                'score': round(final_score, 2),
                'similarity_score': round(avg_score, 2),
                'ingredient_match': round(ingredient_match * 100, 1)
            })
        
        # 按分数降序排序
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        
        return recommendations[:n]
    
    def recommend_by_fridge(self, fridge_ingredients, n=10):
        """
        根据冰箱食材推荐菜谱（无用户历史时使用）
        
        Args:
            fridge_ingredients: 冰箱食材列表
            n: 返回的推荐数量
        
        Returns:
            推荐列表
        """
        fridge_set = set(fridge_ingredients)
        recommendations = []
        
        for recipe_id, recipe in self.recipes.items():
            recipe_ingredients = set(recipe.get('ingredients', []))
            
            # 排除调料
            essential_ingredients = [i for i in recipe_ingredients 
                                     if i not in ['盐', '糖', '食用油', '生抽', '老抽', '料酒', 
                                                 '姜', '葱', '蒜', '水', '淀粉', '黑胡椒']]
            
            if not essential_ingredients:
                match_count = 0
                total = 1
            else:
                match_count = sum(1 for ing in essential_ingredients 
                                 if any(ing in f or f in ing for f in fridge_set))
                total = len(essential_ingredients)
            
            match_rate = match_count / total if total > 0 else 0
            
            # 只有匹配度超过50%才推荐
            if match_rate >= 0.5:
                recommendations.append({
                    'recipe': recipe,
                    'score': round(match_rate * 5, 2),
                    'similarity_score': 0,
                    'ingredient_match': round(match_rate * 100, 1)
                })
        
        # 按匹配度降序排序
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        
        return recommendations[:n]
    
    def get_popular_recipes(self, n=10):
        """获取最受欢迎的菜谱（基于评分次数和平均评分）"""
        recipe_stats = defaultdict(lambda: {'count': 0, 'total': 0})
        
        for user_ratings in self.user_item_matrix.values():
            for recipe_id, rating in user_ratings.items():
                recipe_stats[recipe_id]['count'] += 1
                recipe_stats[recipe_id]['total'] += rating
        
        # 计算平均分并排序
        sorted_recipes = []
        for recipe_id, stats in recipe_stats.items():
            if recipe_id in self.recipes and stats['count'] >= 2:
                avg_rating = stats['total'] / stats['count']
                sorted_recipes.append({
                    'recipe': self.recipes[recipe_id],
                    'avg_rating': round(avg_rating, 2),
                    'rating_count': stats['count']
                })
        
        sorted_recipes.sort(key=lambda x: (x['avg_rating'], x['rating_count']), reverse=True)
        return sorted_recipes[:n]
    
    def add_rating(self, user_id, recipe_id, rating, date=None):
        """为用户的做菜历史添加评分"""
        if user_id not in self.users:
            return False
        
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        # 查找是否已有该菜谱的评分
        history = self.users[user_id].get('history', [])
        for h in history:
            if h['recipe_id'] == recipe_id:
                h['rating'] = rating
                h['date'] = date
                break
        else:
            history.append({
                'recipe_id': recipe_id,
                'rating': rating,
                'date': date
            })
        
        # 更新用户数据
        self.users[user_id]['history'] = history
        
        # 更新用户-物品矩阵
        if user_id not in self.user_item_matrix:
            self.user_item_matrix[user_id] = {}
        self.user_item_matrix[user_id][recipe_id] = rating
        
        return True
    
    def update_user_fridge(self, user_id, ingredients):
        """更新用户的冰箱内容"""
        if user_id not in self.users:
            return False
        
        self.users[user_id]['fridge'] = list(set(ingredients))
        return True
    
    def add_to_fridge(self, user_id, ingredient):
        """向用户冰箱添加食材"""
        if user_id not in self.users:
            return False
        
        fridge = self.users[user_id].get('fridge', [])
        if ingredient not in fridge:
            fridge.append(ingredient)
            self.users[user_id]['fridge'] = fridge
        
        return True
    
    def remove_from_fridge(self, user_id, ingredient):
        """从用户冰箱移除食材"""
        if user_id not in self.users:
            return False
        
        fridge = self.users[user_id].get('fridge', [])
        if ingredient in fridge:
            fridge.remove(ingredient)
            self.users[user_id]['fridge'] = fridge
        
        return True
    
    def save_users(self, path):
        """保存用户数据到文件"""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(list(self.users.values()), f, ensure_ascii=False, indent=2)
    
    def get_recipe_by_id(self, recipe_id):
        """根据ID获取菜谱详情"""
        return self.recipes.get(recipe_id)
    
    def get_user_history(self, user_id):
        """获取用户的历史做菜记录"""
        if user_id not in self.users:
            return []
        
        history = self.users[user_id].get('history', [])
        result = []
        for h in history:
            recipe = self.recipes.get(h['recipe_id'])
            if recipe:
                result.append({
                    'recipe': recipe,
                    'rating': h['rating'],
                    'date': h['date']
                })
        
        # 按日期降序排序
        result.sort(key=lambda x: x['date'], reverse=True)
        return result


# 测试代码
if __name__ == '__main__':
    import os
    
    # 获取当前目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(current_dir), 'data')
    
    recommender = Recommender(
        recipes_path=os.path.join(data_dir, 'recipes.json'),
        users_path=os.path.join(data_dir, 'users.json')
    )
    
    # 测试为用户1推荐
    print("为用户1的推荐：")
    recs = recommender.recommend(user_id=1, k=10, n=5)
    for rec in recs:
        print(f"  - {rec['recipe']['name']} (分数: {rec['score']}, 食材匹配: {rec['ingredient_match']}%)")
    
    print("\n用户1的冰箱:", recommender.users[1].get('fridge', []))
    print("\n最受欢迎的菜谱:")
    popular = recommender.get_popular_recipes(5)
    for p in popular:
        print(f"  - {p['recipe']['name']} (平均评分: {p['avg_rating']}, 评分次数: {p['rating_count']})")
