"""
使用数据库版本的 app.py
将原来的 JSON 文件存储替换为 SQLite 数据库
"""
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_cors import CORS
import os
import sys
from datetime import datetime
from database import db, init_db, User, Item, ItemSale, Favorite, CartItem

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
# SQLite 数据库配置
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 明确指定 async_mode，避免打包后出现问题
if getattr(sys, 'frozen', False):
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
else:
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

CORS(app)

# 初始化数据库
init_db(app)

# 确保上传文件夹存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/images', exist_ok=True)
os.makedirs('instance', exist_ok=True)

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
        
        user = User.query.filter_by(account=account).first()
        
        if user and user.check_password(password):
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
                user.set_password(data.get('password'))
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
    
    query = Item.query
    
    # 筛选
    if category:
        query = query.filter_by(category=category)
    if search:
        query = query.filter(Item.name.contains(search))
    
    # 分页
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    items = pagination.items
    
    return jsonify({
        'success': True,
        'data': [item.to_dict() for item in items],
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
        
        query = Favorite.query.filter_by(user_id=user_id).join(Item)
        
        if search:
            query = query.filter(Item.name.contains(search))
        
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        favorites = pagination.items
        
        return jsonify({
            'success': True,
            'data': [fav.item.to_dict() for fav in favorites],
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
        return jsonify({'success': False, 'message': '收藏不存在'}), 404

@app.route('/api/cart', methods=['GET', 'POST', 'PUT', 'DELETE'])
def cart():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    user_id = session['user_id']
    
    if request.method == 'GET':
        cart_items = CartItem.query.filter_by(user_id=user_id).all()
        result = []
        for cart_item in cart_items:
            item_dict = cart_item.item.to_dict()
            item_dict['cart_id'] = cart_item.id
            item_dict['quantity'] = cart_item.quantity
            item_dict['selected'] = cart_item.selected
            result.append(item_dict)
        return jsonify({'success': True, 'data': result})
    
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
            cart_item = CartItem.query.filter_by(id=cart_id, user_id=user_id).first()
            if cart_item:
                db.session.delete(cart_item)
        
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
        def open_browser():
            import time
            time.sleep(1.5)
            webbrowser.open('http://localhost:5000')
        
        threading.Thread(target=open_browser, daemon=True).start()
        socketio.run(app, debug=False, host='127.0.0.1', port=5000)
    else:
        socketio.run(app, debug=True, host='0.0.0.0', port=5000)

