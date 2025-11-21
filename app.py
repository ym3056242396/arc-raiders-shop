from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_cors import CORS
from models import db, User, Item, ItemSale, Favorite, CartItem
import json
import os
import sys
from datetime import datetime

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# 数据库配置
# 确定数据库文件位置
if getattr(sys, 'frozen', False):
    # 打包模式：数据库在可执行文件同目录的 instance 文件夹中
    base_dir = os.path.dirname(sys.executable)
else:
    # 开发模式：数据库在项目根目录的 instance 文件夹中
    base_dir = os.path.dirname(os.path.abspath(__file__))

instance_dir = os.path.join(base_dir, 'instance')
os.makedirs(instance_dir, exist_ok=True)
db_path = os.path.join(instance_dir, 'shop.db')

# 使用绝对路径配置数据库
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
db.init_app(app)

# 打印数据库位置（仅在开发模式或首次运行时）
if not getattr(sys, 'frozen', False) or not os.path.exists(db_path):
    print(f"\n📁 数据库文件位置：{db_path}")
    print(f"   绝对路径：{os.path.abspath(db_path)}\n")

# 明确指定 async_mode，避免打包后出现问题
if getattr(sys, 'frozen', False):
    # 打包后的可执行文件
    # 在打包环境中，强制使用 threading 模式（最稳定）
    # 需要先导入 threading 确保模块可用
    import threading
    import queue
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading', logger=False, engineio_logger=False)
else:
    # 开发模式，使用 eventlet
    try:
        socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')
    except ValueError:
        # 如果 eventlet 不可用，回退到 threading
        socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

CORS(app)

# 确保上传文件夹存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/images', exist_ok=True)
os.makedirs('instance', exist_ok=True)

# 初始化数据库（如果不存在）
with app.app_context():
    db.create_all()
    # 如果数据库为空，初始化默认数据
    if User.query.count() == 0:
        # 创建默认用户
        admin_user = User(
            username='admin',
            account='admin',
            password='admin123',
            email='admin@example.com',
            avatar='/static/images/default-avatar.png'
        )
        db.session.add(admin_user)
        db.session.commit()
        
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

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        account = data.get('account')
        password = data.get('password')
        
        user = User.query.filter_by(account=account, password=password).first()
        
        if user:
            session['user_id'] = user.id
            session['username'] = user.username
            return jsonify({'success': True, 'message': '登录成功'})
        else:
            return jsonify({'success': False, 'message': '账号或密码错误'})
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/user/profile', methods=['GET', 'POST'])
def user_profile():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    user = User.query.get(session['user_id'])
    
    if request.method == 'GET':
        if user:
            return jsonify({'success': True, 'data': user.to_dict()})
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    elif request.method == 'POST':
        data = request.get_json()
        if user:
            user.username = data.get('username', user.username)
            user.account = data.get('account', user.account)
            user.email = data.get('email', user.email)
            if data.get('password'):
                user.password = data.get('password')
            if data.get('avatar'):
                user.avatar = data.get('avatar')
            
            db.session.commit()
            session['username'] = user.username
            return jsonify({'success': True, 'message': '更新成功', 'data': user.to_dict()})
        return jsonify({'success': False, 'message': '用户不存在'}), 404

@app.route('/api/items', methods=['GET'])
def get_items():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    
    # 构建查询
    query = Item.query
    
    # 筛选
    if category:
        query = query.filter(Item.category == category)
    if search:
        query = query.filter(Item.name.like(f'%{search}%'))
    
    # 分页
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    items = [item.to_dict() for item in pagination.items]
    
    return jsonify({
        'success': True,
        'data': items,
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })

@app.route('/api/items/<int:item_id>', methods=['GET'])
def get_item_detail(item_id):
    item = Item.query.get(item_id)
    if item:
        return jsonify({'success': True, 'data': item.to_dict()})
    return jsonify({'success': False, 'message': '道具不存在'}), 404

@app.route('/api/favorites', methods=['GET', 'POST', 'DELETE'])
def favorites():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    user_id = session['user_id']
    
    if request.method == 'GET':
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        search = request.args.get('search', '')
        
        # 查询用户的收藏
        query = Item.query.join(Favorite).filter(Favorite.user_id == user_id)
        
        if search:
            query = query.filter(Item.name.like(f'%{search}%'))
        
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        items = [item.to_dict() for item in pagination.items]
        
        return jsonify({
            'success': True,
            'data': items,
            'total': pagination.total,
            'page': page,
            'per_page': per_page
        })
    
    elif request.method == 'POST':
        data = request.get_json()
        item_id = data.get('item_id')
        
        # 检查是否已收藏
        existing = Favorite.query.filter_by(user_id=user_id, item_id=item_id).first()
        if existing:
            return jsonify({'success': False, 'message': '已收藏'})
        
        favorite = Favorite(user_id=user_id, item_id=item_id)
        db.session.add(favorite)
        db.session.commit()
        return jsonify({'success': True, 'message': '收藏成功'})
    
    elif request.method == 'DELETE':
        data = request.get_json()
        item_id = data.get('item_id')
        
        favorite = Favorite.query.filter_by(user_id=user_id, item_id=item_id).first()
        if favorite:
            db.session.delete(favorite)
            db.session.commit()
        return jsonify({'success': True, 'message': '取消收藏成功'})

@app.route('/api/cart', methods=['GET', 'POST', 'PUT', 'DELETE'])
def cart():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    user_id = session['user_id']
    
    if request.method == 'GET':
        cart_items = CartItem.query.filter_by(user_id=user_id).all()
        cart_with_items = []
        for cart_item in cart_items:
            item_dict = cart_item.item.to_dict()
            item_dict['cart_id'] = cart_item.id
            item_dict['quantity'] = cart_item.quantity
            item_dict['selected'] = cart_item.selected
            cart_with_items.append(item_dict)
        return jsonify({'success': True, 'data': cart_with_items})
    
    elif request.method == 'POST':
        data = request.get_json()
        item_id = data.get('item_id')
        quantity = data.get('quantity', 1)
        
        # 检查是否已在购物车
        existing = CartItem.query.filter_by(user_id=user_id, item_id=item_id).first()
        if existing:
            existing.quantity += quantity
        else:
            cart_item = CartItem(user_id=user_id, item_id=item_id, quantity=quantity)
            db.session.add(cart_item)
        
        db.session.commit()
        return jsonify({'success': True, 'message': '添加成功'})
    
    elif request.method == 'PUT':
        data = request.get_json()
        cart_id = data.get('cart_id')
        quantity = data.get('quantity')
        selected = data.get('selected')
        
        cart_item = CartItem.query.filter_by(id=cart_id, user_id=user_id).first()
        if cart_item:
            if quantity is not None:
                cart_item.quantity = quantity
            if selected is not None:
                cart_item.selected = selected
            
            db.session.commit()
            return jsonify({'success': True, 'message': '更新成功'})
        return jsonify({'success': False, 'message': '购物车项不存在'}), 404
    
    elif request.method == 'DELETE':
        data = request.get_json()
        if data.get('clear_all'):
            CartItem.query.filter_by(user_id=user_id).delete()
        else:
            cart_id = data.get('cart_id')
            CartItem.query.filter_by(id=cart_id, user_id=user_id).delete()
        
        db.session.commit()
        return jsonify({'success': True, 'message': '删除成功'})

@app.route('/api/payment', methods=['POST'])
def payment():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    data = request.get_json()
    payment_type = data.get('type')  # alipay, wechat, paypal
    amount = data.get('amount')
    
    # 这里是支付demo，实际应该调用真实的支付接口
    return jsonify({
        'success': True,
        'message': f'支付成功（{payment_type}）',
        'payment_id': f'PAY_{datetime.now().strftime("%Y%m%d%H%M%S")}',
        'amount': amount
    })

# WebSocket 聊天室
@socketio.on('connect')
def handle_connect():
    if 'user_id' in session:
        join_room('chat')
        emit('message', {
            'type': 'system',
            'content': f'{session.get("username", "用户")} 加入了聊天室'
        }, room='chat')

@socketio.on('disconnect')
def handle_disconnect():
    if 'user_id' in session:
        leave_room('chat')
        emit('message', {
            'type': 'system',
            'content': f'{session.get("username", "用户")} 离开了聊天室'
        }, room='chat')

@socketio.on('chat_message')
def handle_message(data):
    if 'user_id' in session:
        emit('message', {
            'type': 'user',
            'username': session.get('username', '用户'),
            'content': data.get('message', ''),
            'timestamp': datetime.now().isoformat()
        }, room='chat')

if __name__ == '__main__':
    import webbrowser
    import threading
    
    # 如果是打包后的可执行文件，自动打开浏览器
    if getattr(sys, 'frozen', False):
        # 打包后的可执行文件
        print(f"\n📦 打包模式运行")
        print(f"📁 数据库位置：{db_path}")
        print(f"   绝对路径：{os.path.abspath(db_path)}\n")
        
        def open_browser():
            import time
            time.sleep(1.5)  # 等待服务器启动
            webbrowser.open('http://localhost:5000')
        
        threading.Thread(target=open_browser, daemon=True).start()
        # 打包环境：允许使用 Werkzeug 开发服务器（桌面应用场景）
        socketio.run(app, debug=False, host='127.0.0.1', port=5000, allow_unsafe_werkzeug=True)
    else:
        # 开发模式
        print("\n" + "="*60)
        print("🚀 开发服务器启动中...")
        print("="*60)
        print(f"📁 数据库文件位置：{db_path}")
        print(f"   绝对路径：{os.path.abspath(db_path)}")
        print("\n🌐 请在浏览器中访问以下地址：")
        print("   • http://localhost:5000")
        print("   • http://127.0.0.1:5000")
        print("\n💡 提示：0.0.0.0 是服务器监听地址，请使用 localhost 访问")
        print("="*60 + "\n")
        socketio.run(app, debug=True, host='0.0.0.0', port=5000)

