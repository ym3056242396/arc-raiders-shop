"""
从 JSON 文件迁移数据到数据库
"""
import json
import os
from app import app
from database import db, User, Item, ItemSale, Favorite, CartItem
from werkzeug.security import generate_password_hash

def migrate_users():
    """迁移用户数据"""
    users_file = 'data/users.json'
    if not os.path.exists(users_file):
        print('用户文件不存在，跳过')
        return
    
    with open(users_file, 'r', encoding='utf-8') as f:
        users_data = json.load(f)
    
    for user_data in users_data:
        # 检查用户是否已存在
        existing = User.query.filter_by(account=user_data['account']).first()
        if existing:
            print(f'用户 {user_data["account"]} 已存在，跳过')
            continue
        
        user = User(
            username=user_data['username'],
            account=user_data['account'],
            email=user_data.get('email', ''),
            avatar=user_data.get('avatar', '/static/images/default-avatar.png')
        )
        # 如果密码是明文，使用哈希；如果已经是哈希，直接使用
        password = user_data.get('password', '')
        if password and not password.startswith('pbkdf2:'):
            user.set_password(password)
        else:
            user.password = password
        
        db.session.add(user)
        print(f'迁移用户: {user_data["account"]}')
    
    db.session.commit()
    print('用户迁移完成')

def migrate_items():
    """迁移道具数据"""
    items_file = 'data/items.json'
    if not os.path.exists(items_file):
        print('道具文件不存在，跳过')
        return
    
    with open(items_file, 'r', encoding='utf-8') as f:
        items_data = json.load(f)
    
    for item_data in items_data:
        # 检查道具是否已存在
        existing = Item.query.filter_by(id=item_data['id']).first()
        if existing:
            print(f'道具 {item_data["name"]} 已存在，跳过')
            continue
        
        item = Item(
            id=item_data['id'],
            name=item_data['name'],
            price=item_data['price'],
            category=item_data['category'],
            icon=item_data.get('icon', '/static/images/default-item.png'),
            description=item_data.get('description', '')
        )
        db.session.add(item)
        db.session.flush()  # 获取 item.id
        
        # 迁移销售记录
        if 'sales' in item_data:
            for sale_data in item_data['sales']:
                sale = ItemSale(
                    item_id=item.id,
                    date=sale_data['date'],
                    price=sale_data['price'],
                    volume=sale_data['volume']
                )
                db.session.add(sale)
        
        print(f'迁移道具: {item_data["name"]}')
    
    db.session.commit()
    print('道具迁移完成')

def migrate_favorites():
    """迁移收藏数据"""
    favorites_file = 'data/favorites.json'
    if not os.path.exists(favorites_file):
        print('收藏文件不存在，跳过')
        return
    
    with open(favorites_file, 'r', encoding='utf-8') as f:
        favorites_data = json.load(f)
    
    for fav_data in favorites_data:
        # 检查是否已存在
        existing = Favorite.query.filter_by(
            user_id=fav_data['user_id'],
            item_id=fav_data['item_id']
        ).first()
        if existing:
            continue
        
        favorite = Favorite(
            user_id=fav_data['user_id'],
            item_id=fav_data['item_id']
        )
        db.session.add(favorite)
    
    db.session.commit()
    print('收藏迁移完成')

def migrate_cart():
    """迁移购物车数据"""
    cart_file = 'data/cart.json'
    if not os.path.exists(cart_file):
        print('购物车文件不存在，跳过')
        return
    
    with open(cart_file, 'r', encoding='utf-8') as f:
        cart_data = json.load(f)
    
    for cart_item_data in cart_data:
        # 检查是否已存在
        existing = CartItem.query.filter_by(
            user_id=cart_item_data['user_id'],
            item_id=cart_item_data['item_id']
        ).first()
        if existing:
            existing.quantity = cart_item_data.get('quantity', 1)
            existing.selected = cart_item_data.get('selected', False)
            continue
        
        cart_item = CartItem(
            user_id=cart_item_data['user_id'],
            item_id=cart_item_data['item_id'],
            quantity=cart_item_data.get('quantity', 1),
            selected=cart_item_data.get('selected', False)
        )
        db.session.add(cart_item)
    
    db.session.commit()
    print('购物车迁移完成')

def main():
    """主迁移函数"""
    print('开始迁移数据...')
    print('=' * 50)
    
    with app.app_context():
        # 创建表
        db.create_all()
        print('数据库表已创建')
        print('=' * 50)
        
        # 迁移数据
        migrate_users()
        migrate_items()
        migrate_favorites()
        migrate_cart()
        
        print('=' * 50)
        print('迁移完成！')
        print('提示：原始 JSON 文件已保留，可以删除或备份')

if __name__ == '__main__':
    main()

