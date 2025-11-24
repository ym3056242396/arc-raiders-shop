from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_cors import CORS
from models import db, User, Item, ItemSale, Favorite, CartItem
import json
import os
import sys
from datetime import datetime

# 导入外部API服务
try:
    from external_api_service import fetch_external_products, fetch_external_product_detail
    from external_apis_config import USE_EXTERNAL_API, CURRENT_API, EXTERNAL_APIS
    EXTERNAL_API_AVAILABLE = True
except ImportError:
    EXTERNAL_API_AVAILABLE = False
    USE_EXTERNAL_API = False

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
    """
    首页路由
    
    功能：
        - 检查用户是否已登录
        - 如果未登录，重定向到登录页面
        - 如果已登录，渲染主应用页面
    
    Returns:
        - 如果未登录：重定向到 /login
        - 如果已登录：渲染 index.html 模板
    """
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    用户登录接口
    
    功能：
        - GET: 返回登录页面
        - POST: 处理用户登录请求，验证账号密码
    
    请求参数（POST）:
        - account (str): 用户账号
        - password (str): 用户密码
    
    返回（POST）:
        - success (bool): 是否成功
        - message (str): 提示信息
        - 成功时设置 session['user_id'] 和 session['username']
    
    Returns:
        - GET: 渲染 login.html 模板
        - POST: JSON 响应
    """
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
    """
    用户退出登录接口
    
    功能：
        - 清除用户会话信息
        - 重定向到登录页面
    
    Returns:
        - 重定向到 /login
    """
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/user/profile', methods=['GET', 'POST'])
def user_profile():
    """
    用户资料接口
    
    功能：
        - GET: 获取当前登录用户的资料信息
        - POST: 更新当前登录用户的资料信息
    
    请求参数（POST）:
        - username (str, 可选): 用户名
        - account (str, 可选): 账号
        - email (str, 可选): 邮箱
        - password (str, 可选): 新密码
        - avatar (str, 可选): 头像（base64 编码）
    
    返回（GET）:
        - success (bool): 是否成功
        - data (dict): 用户信息对象
    
    返回（POST）:
        - success (bool): 是否成功
        - message (str): 提示信息
        - data (dict): 更新后的用户信息对象
    
    错误码:
        - 401: 未登录
        - 404: 用户不存在
    """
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
    """
    获取商品列表接口
    
    功能：
        - 支持分页查询商品列表
        - 支持按分类筛选（可多选）
        - 支持按商品名称模糊搜索
        - 支持从外部开源API获取数据（可配置）
    
    请求参数（Query String）:
        - page (int, 可选): 页码，默认为 1
        - per_page (int, 可选): 每页数量，默认为 10
        - category (str, 可选): 商品分类，可传多个（如 category=weapon&category=armor）
            - weapon: 武器
            - armor: 护甲
            - accessory: 饰品
        - search (str, 可选): 搜索关键词，模糊匹配商品名称
    
    返回:
        - success (bool): 是否成功
        - data (list): 商品列表数组
        - total (int): 总记录数
        - page (int): 当前页码
        - per_page (int): 每页数量
        - source (str, 可选): 数据来源（'database' 或 'external_api'）
    
    示例请求:
        GET /api/items?page=1&per_page=10&category=weapon&category=armor&search=剑
    
    注意:
        - 如果启用了外部API（USE_EXTERNAL_API=True），会优先从外部API获取数据
        - 如果外部API失败，会自动回退到本地数据库
    """
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    # 支持多个分类筛选
    categories = request.args.getlist('category')
    search = request.args.get('search', '').strip()
    
    # 尝试从外部API获取数据
    if EXTERNAL_API_AVAILABLE and USE_EXTERNAL_API:
        external_result = fetch_external_products(page, per_page, categories, search)
        if external_result and external_result.get('success'):
            # 外部API成功，返回外部数据
            result = external_result.copy()
            result['source'] = 'external_api'
            result['api_name'] = CURRENT_API
            return jsonify(result)
        # 外部API失败，继续使用本地数据库（回退机制）
    
    # 从本地数据库获取数据
    query = Item.query
    
    # 分类筛选（支持多个分类）
    if categories:
        query = query.filter(Item.category.in_(categories))
    
    # 搜索筛选（模糊匹配商品名称）
    if search:
        query = query.filter(Item.name.like(f'%{search}%'))
    
    # 分页
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    items = [item.to_dict() for item in pagination.items]
    
    result = {
        'success': True,
        'data': items,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'source': 'database'
    }
    
    return jsonify(result)

@app.route('/api/items/<int:item_id>', methods=['GET'])
def get_item_detail(item_id):
    """
    获取商品详情接口
    
    功能：
        - 根据商品ID获取商品的详细信息
        - 包含商品的基本信息和销售数据
        - 支持从外部开源API获取数据（可配置）
    
    路径参数:
        - item_id (int): 商品ID
    
    返回:
        - success (bool): 是否成功
        - data (dict): 商品详细信息对象
            - id: 商品ID
            - name: 商品名称
            - price: 商品价格
            - category: 商品分类
            - icon: 商品图标路径
            - description: 商品描述
            - sales: 销售数据列表（仅本地数据库有）
        - source (str, 可选): 数据来源
    
    错误码:
        - 404: 商品不存在
    
    示例请求:
        GET /api/items/1
    
    注意:
        - 如果启用了外部API，会优先从外部API获取
        - 如果外部API失败，会自动回退到本地数据库
    """
    # 尝试从外部API获取
    if EXTERNAL_API_AVAILABLE and USE_EXTERNAL_API:
        external_result = fetch_external_product_detail(item_id)
        if external_result and external_result.get('success'):
            result = external_result.copy()
            result['source'] = 'external_api'
            return jsonify(result)
    
    # 从本地数据库获取
    item = Item.query.get(item_id)
    if item:
        result = {'success': True, 'data': item.to_dict(), 'source': 'database'}
        return jsonify(result)
    return jsonify({'success': False, 'message': '道具不存在'}), 404

@app.route('/api/favorites', methods=['GET', 'POST', 'DELETE'])
def favorites():
    """
    收藏管理接口
    
    功能：
        - GET: 获取当前用户的收藏列表（支持分页和搜索）
        - POST: 添加商品到收藏
        - DELETE: 取消收藏商品
    
    请求参数（GET, Query String）:
        - page (int, 可选): 页码，默认为 1
        - per_page (int, 可选): 每页数量，默认为 10
        - search (str, 可选): 搜索关键词，模糊匹配商品名称
    
    请求参数（POST, JSON）:
        - item_id (int): 要收藏的商品ID
    
    请求参数（DELETE, JSON）:
        - item_id (int): 要取消收藏的商品ID
    
    返回（GET）:
        - success (bool): 是否成功
        - data (list): 收藏商品列表
        - total (int): 总记录数
        - page (int): 当前页码
        - per_page (int): 每页数量
    
    返回（POST/DELETE）:
        - success (bool): 是否成功
        - message (str): 提示信息
    
    错误码:
        - 401: 未登录
    
    示例请求:
        GET /api/favorites?page=1&per_page=10&search=剑
        POST /api/favorites {"item_id": 1}
        DELETE /api/favorites {"item_id": 1}
    """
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
    """
    购物车管理接口
    
    功能：
        - GET: 获取当前用户的购物车列表
        - POST: 添加商品到购物车（如果已存在则增加数量）
        - PUT: 更新购物车项（修改数量或选中状态）
        - DELETE: 删除购物车项（支持单个删除或清空全部）
    
    请求参数（POST, JSON）:
        - item_id (int): 商品ID
        - quantity (int, 可选): 数量，默认为 1
    
    请求参数（PUT, JSON）:
        - cart_id (int): 购物车项ID
        - quantity (int, 可选): 新数量
        - selected (bool, 可选): 是否选中
    
    请求参数（DELETE, JSON）:
        - cart_id (int, 可选): 购物车项ID（单个删除）
        - clear_all (bool, 可选): 是否清空全部，为 true 时清空所有
    
    返回（GET）:
        - success (bool): 是否成功
        - data (list): 购物车商品列表
            每个商品包含：
            - 商品基本信息（id, name, price, category, icon, description）
            - cart_id: 购物车项ID
            - quantity: 数量
            - selected: 是否选中
    
    返回（POST/PUT/DELETE）:
        - success (bool): 是否成功
        - message (str): 提示信息
    
    错误码:
        - 401: 未登录
        - 404: 购物车项不存在（PUT）
    
    示例请求:
        GET /api/cart
        POST /api/cart {"item_id": 1, "quantity": 2}
        PUT /api/cart {"cart_id": 1, "quantity": 3, "selected": true}
        DELETE /api/cart {"cart_id": 1} 或 {"clear_all": true}
    """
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
    """
    支付接口（Demo版本）
    
    功能：
        - 处理支付请求（当前为演示版本，不进行真实支付）
        - 生成支付订单号
        - 返回支付结果
    
    请求参数（JSON）:
        - type (str): 支付方式
            - alipay: 支付宝
            - wechat: 微信支付
            - paypal: PayPal
        - amount (float): 支付金额
    
    返回:
        - success (bool): 是否成功
        - message (str): 提示信息
        - payment_id (str): 支付订单号（格式：PAY_YYYYMMDDHHMMSS）
        - amount (float): 支付金额
    
    错误码:
        - 401: 未登录
    
    注意:
        - 当前为演示版本，不会进行真实支付
        - 实际部署时需要集成真实的支付接口（支付宝、微信、PayPal等）
    
    示例请求:
        POST /api/payment {"type": "alipay", "amount": 99.99}
    """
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
    """
    WebSocket 连接事件处理
    
    功能：
        - 处理客户端连接请求
        - 将已登录用户加入聊天室
        - 向聊天室广播用户加入消息
    
    触发条件:
        - 客户端建立 WebSocket 连接时自动触发
    
    广播消息:
        - type: 'system'
        - content: '{用户名} 加入了聊天室'
    
    注意:
        - 只有已登录用户才能加入聊天室
    """
    if 'user_id' in session:
        join_room('chat')
        emit('message', {
            'type': 'system',
            'content': f'{session.get("username", "用户")} 加入了聊天室'
        }, room='chat')

@socketio.on('disconnect')
def handle_disconnect():
    """
    WebSocket 断开连接事件处理
    
    功能：
        - 处理客户端断开连接
        - 将用户从聊天室移除
        - 向聊天室广播用户离开消息
    
    触发条件:
        - 客户端断开 WebSocket 连接时自动触发
    
    广播消息:
        - type: 'system'
        - content: '{用户名} 离开了聊天室'
    
    注意:
        - 只有已登录用户才会广播离开消息
    """
    if 'user_id' in session:
        leave_room('chat')
        emit('message', {
            'type': 'system',
            'content': f'{session.get("username", "用户")} 离开了聊天室'
        }, room='chat')

@socketio.on('chat_message')
def handle_message(data):
    """
    WebSocket 聊天消息事件处理
    
    功能：
        - 接收客户端发送的聊天消息
        - 将消息广播到聊天室所有用户
    
    请求参数（data）:
        - message (str): 聊天消息内容
    
    广播消息:
        - type: 'user'
        - username: 发送者用户名
        - content: 消息内容
        - timestamp: 消息时间戳（ISO格式）
    
    触发条件:
        - 客户端发送 'chat_message' 事件时触发
    
    注意:
        - 只有已登录用户才能发送消息
        - 消息会广播到聊天室所有用户
    """
    if 'user_id' in session:
        emit('message', {
            'type': 'user',
            'username': session.get('username', '用户'),
            'content': data.get('message', ''),
            'timestamp': datetime.now().isoformat()
        }, room='chat')

if __name__ == '__main__':
    import threading
    import time
    
    # 如果是打包后的可执行文件，使用桌面窗口
    if getattr(sys, 'frozen', False):
        # 打包后的可执行文件 - 使用桌面窗口
        import webview
        
        def start_server():
            """在后台线程中启动 Flask 服务器"""
            socketio.run(app, debug=False, host='127.0.0.1', port=5000, allow_unsafe_werkzeug=True)
        
        # 在后台线程启动服务器
        server_thread = threading.Thread(target=start_server, daemon=True)
        server_thread.start()
        
        # 等待服务器启动
        time.sleep(1.5)
        
        # 创建桌面窗口
        webview.create_window(
            'ARC Raiders Shop',
            'http://127.0.0.1:5000',
            width=1400,
            height=900,
            min_size=(1200, 700),
            resizable=True
        )
        
        # 启动窗口（这会阻塞直到窗口关闭）
        webview.start(debug=False)
    else:
        # 开发模式 - 使用浏览器
        import webbrowser
        
        # 使用文件标记是否已经打开过浏览器（避免重载时重复打开）
        browser_marker_file = os.path.join(os.path.dirname(__file__), '.browser_opened')
        browser_opened = os.path.exists(browser_marker_file)
        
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
        
        # 只在首次启动时自动打开浏览器（避免代码重载时重复打开）
        if not browser_opened:
            def open_browser():
                time.sleep(1.5)
                webbrowser.open('http://localhost:5000')
                # 创建标记文件，表示浏览器已打开
                try:
                    with open(browser_marker_file, 'w') as f:
                        f.write('1')
                except:
                    pass  # 如果无法创建文件，忽略错误
            
            threading.Thread(target=open_browser, daemon=True).start()
        
        socketio.run(app, debug=True, host='0.0.0.0', port=5000)

