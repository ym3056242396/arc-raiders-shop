"""
数据库初始化脚本
用于创建数据库表和初始化默认数据
"""
from app import app, db
from models import User, Item, ItemSale
import os

def init_database():
    """初始化数据库"""
    with app.app_context():
        # 创建所有表
        db.create_all()
        
        # 检查是否已有数据
        if User.query.count() == 0:
            # 创建默认用户
            admin_user = User(
                username='admin',
                account='admin',
                password='admin123',  # 实际应用中应该使用哈希密码
                email='admin@example.com',
                avatar='/static/images/default-avatar.png'
            )
            db.session.add(admin_user)
            db.session.commit()
            print('创建默认用户: admin / admin123')
        
        if Item.query.count() == 0:
            # 创建默认道具
            items_data = [
                {
                    'name': '传奇武器',
                    'price': 999.99,
                    'category': 'weapon',
                    'icon': '/static/images/item1.png',
                    'description': '强大的传奇武器',
                    'sales': [
                        {'date': '2024-01-01', 'price': 950, 'volume': 10},
                        {'date': '2024-01-02', 'price': 980, 'volume': 15},
                        {'date': '2024-01-03', 'price': 999, 'volume': 8}
                    ]
                },
                {
                    'name': '史诗护甲',
                    'price': 599.99,
                    'category': 'armor',
                    'icon': '/static/images/item2.png',
                    'description': '坚固的史诗护甲',
                    'sales': [
                        {'date': '2024-01-01', 'price': 580, 'volume': 20},
                        {'date': '2024-01-02', 'price': 590, 'volume': 25},
                        {'date': '2024-01-03', 'price': 599, 'volume': 18}
                    ]
                },
                {
                    'name': '稀有饰品',
                    'price': 299.99,
                    'category': 'accessory',
                    'icon': '/static/images/item3.png',
                    'description': '精美的稀有饰品',
                    'sales': [
                        {'date': '2024-01-01', 'price': 290, 'volume': 30},
                        {'date': '2024-01-02', 'price': 295, 'volume': 35},
                        {'date': '2024-01-03', 'price': 299, 'volume': 28}
                    ]
                }
            ]
            
            for item_data in items_data:
                item = Item(
                    name=item_data['name'],
                    price=item_data['price'],
                    category=item_data['category'],
                    icon=item_data['icon'],
                    description=item_data['description']
                )
                db.session.add(item)
                db.session.flush()  # 获取 item.id
                
                # 添加销售数据
                for sale_data in item_data['sales']:
                    sale = ItemSale(
                        item_id=item.id,
                        date=sale_data['date'],
                        price=sale_data['price'],
                        volume=sale_data['volume']
                    )
                    db.session.add(sale)
            
            db.session.commit()
            print('创建默认道具数据')
        
        print('数据库初始化完成！')

if __name__ == '__main__':
    init_database()

