"""
数据库模型和操作
使用 SQLite 数据库
"""
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

# 用户模型
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False)
    account = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    avatar = db.Column(db.Text, default='/static/images/default-avatar.png')
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'account': self.account,
            'email': self.email,
            'avatar': self.avatar
        }
    
    def set_password(self, password):
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password, password)

# 道具模型
class Item(db.Model):
    __tablename__ = 'items'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)  # weapon, armor, accessory
    icon = db.Column(db.String(200), default='/static/images/default-item.png')
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关联销售记录
    sales = db.relationship('ItemSale', backref='item', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'category': self.category,
            'icon': self.icon,
            'description': self.description,
            'sales': [sale.to_dict() for sale in self.sales]
        }

# 道具销售记录模型（用于图表）
class ItemSale(db.Model):
    __tablename__ = 'item_sales'
    
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    date = db.Column(db.String(20), nullable=False)  # 日期字符串
    price = db.Column(db.Float, nullable=False)
    volume = db.Column(db.Integer, nullable=False)
    
    def to_dict(self):
        return {
            'date': self.date,
            'price': self.price,
            'volume': self.volume
        }

# 收藏模型
class Favorite(db.Model):
    __tablename__ = 'favorites'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关联
    user = db.relationship('User', backref='favorites')
    item = db.relationship('Item', backref='favorited_by')
    
    # 唯一约束：一个用户不能重复收藏同一个道具
    __table_args__ = (db.UniqueConstraint('user_id', 'item_id', name='unique_user_item'),)

# 购物车模型
class CartItem(db.Model):
    __tablename__ = 'cart_items'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    selected = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # 关联
    user = db.relationship('User', backref='cart_items')
    item = db.relationship('Item', backref='cart_items')

# 初始化数据库
def init_db(app):
    """初始化数据库"""
    db.init_app(app)
    
    with app.app_context():
        # 创建所有表
        db.create_all()
        
        # 检查是否已有数据
        if User.query.count() == 0:
            # 创建默认管理员用户
            admin = User(
                username='admin',
                account='admin',
                email='admin@example.com',
                avatar='/static/images/default-avatar.png'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            # 创建示例道具
            items = [
                Item(
                    name='传奇武器',
                    price=999.99,
                    category='weapon',
                    icon='/static/images/item1.png',
                    description='强大的传奇武器'
                ),
                Item(
                    name='史诗护甲',
                    price=599.99,
                    category='armor',
                    icon='/static/images/item2.png',
                    description='坚固的史诗护甲'
                ),
                Item(
                    name='稀有饰品',
                    price=299.99,
                    category='accessory',
                    icon='/static/images/item3.png',
                    description='精美的稀有饰品'
                )
            ]
            
            # 为每个道具添加销售记录
            for item in items:
                db.session.add(item)
                db.session.flush()  # 获取 item.id
                
                sales = [
                    ItemSale(item_id=item.id, date='2024-01-01', price=950, volume=10),
                    ItemSale(item_id=item.id, date='2024-01-02', price=980, volume=15),
                    ItemSale(item_id=item.id, date='2024-01-03', price=999, volume=8)
                ]
                for sale in sales:
                    db.session.add(sale)
            
            db.session.commit()
            print('数据库初始化完成，已创建默认数据')

