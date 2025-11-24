# ARC Raiders Shop API 文档

## 基础信息

- **Base URL**: `http://localhost:5000`
- **认证方式**: Session（登录后自动设置）
- **数据格式**: JSON

## 接口列表

### 1. 用户认证接口

#### 1.1 登录
- **接口**: `POST /login`
- **功能**: 用户登录
- **请求参数**:
  ```json
  {
    "account": "admin",
    "password": "admin123"
  }
  ```
- **返回**:
  ```json
  {
    "success": true,
    "message": "登录成功"
  }
  ```

#### 1.2 退出登录
- **接口**: `GET /logout`
- **功能**: 退出登录，清除会话
- **返回**: 重定向到登录页

### 2. 用户资料接口

#### 2.1 获取用户资料
- **接口**: `GET /api/user/profile`
- **功能**: 获取当前登录用户的资料
- **需要登录**: 是
- **返回**:
  ```json
  {
    "success": true,
    "data": {
      "id": 1,
      "username": "管理员",
      "account": "admin",
      "email": "admin@example.com",
      "avatar": "/static/images/default-avatar.png"
    }
  }
  ```

#### 2.2 更新用户资料
- **接口**: `POST /api/user/profile`
- **功能**: 更新当前登录用户的资料
- **需要登录**: 是
- **请求参数**:
  ```json
  {
    "username": "新用户名",
    "account": "新账号",
    "email": "new@example.com",
    "password": "新密码（可选）",
    "avatar": "base64编码的图片（可选）"
  }
  ```
- **返回**:
  ```json
  {
    "success": true,
    "message": "更新成功",
    "data": { /* 更新后的用户信息 */ }
  }
  ```

### 3. 商品接口

#### 3.1 获取商品列表
- **接口**: `GET /api/items`
- **功能**: 获取商品列表，支持分页、分类筛选、搜索
- **请求参数**:
  - `page` (int, 可选): 页码，默认 1
  - `per_page` (int, 可选): 每页数量，默认 10
  - `category` (str, 可选): 分类筛选，可传多个（如 `category=weapon&category=armor`）
    - `weapon`: 武器
    - `armor`: 护甲
    - `accessory`: 饰品
  - `search` (str, 可选): 搜索关键词，模糊匹配商品名称
- **返回**:
  ```json
  {
    "success": true,
    "data": [
      {
        "id": 1,
        "name": "商品名称",
        "price": 99.99,
        "category": "weapon",
        "icon": "/static/images/item.png",
        "description": "商品描述"
      }
    ],
    "total": 100,
    "page": 1,
    "per_page": 10
  }
  ```
- **示例**:
  ```
  GET /api/items?page=1&per_page=10&category=weapon&category=armor&search=剑
  ```

#### 3.2 获取商品详情
- **接口**: `GET /api/items/<item_id>`
- **功能**: 获取指定商品的详细信息
- **路径参数**:
  - `item_id` (int): 商品ID
- **返回**:
  ```json
  {
    "success": true,
    "data": {
      "id": 1,
      "name": "商品名称",
      "price": 99.99,
      "category": "weapon",
      "icon": "/static/images/item.png",
      "description": "商品描述",
      "sales": [ /* 销售数据 */ ]
    }
  }
  ```
- **错误码**: 404 - 商品不存在

### 4. 收藏接口

#### 4.1 获取收藏列表
- **接口**: `GET /api/favorites`
- **功能**: 获取当前用户的收藏列表
- **需要登录**: 是
- **请求参数**:
  - `page` (int, 可选): 页码，默认 1
  - `per_page` (int, 可选): 每页数量，默认 10
  - `search` (str, 可选): 搜索关键词
- **返回**:
  ```json
  {
    "success": true,
    "data": [ /* 商品列表 */ ],
    "total": 10,
    "page": 1,
    "per_page": 10
  }
  ```

#### 4.2 添加收藏
- **接口**: `POST /api/favorites`
- **功能**: 添加商品到收藏
- **需要登录**: 是
- **请求参数**:
  ```json
  {
    "item_id": 1
  }
  ```
- **返回**:
  ```json
  {
    "success": true,
    "message": "收藏成功"
  }
  ```

#### 4.3 取消收藏
- **接口**: `DELETE /api/favorites`
- **功能**: 取消收藏商品
- **需要登录**: 是
- **请求参数**:
  ```json
  {
    "item_id": 1
  }
  ```
- **返回**:
  ```json
  {
    "success": true,
    "message": "取消收藏成功"
  }
  ```

### 5. 购物车接口

#### 5.1 获取购物车
- **接口**: `GET /api/cart`
- **功能**: 获取当前用户的购物车列表
- **需要登录**: 是
- **返回**:
  ```json
  {
    "success": true,
    "data": [
      {
        "id": 1,
        "name": "商品名称",
        "price": 99.99,
        "cart_id": 1,
        "quantity": 2,
        "selected": true
      }
    ]
  }
  ```

#### 5.2 添加商品到购物车
- **接口**: `POST /api/cart`
- **功能**: 添加商品到购物车（如果已存在则增加数量）
- **需要登录**: 是
- **请求参数**:
  ```json
  {
    "item_id": 1,
    "quantity": 2
  }
  ```
- **返回**:
  ```json
  {
    "success": true,
    "message": "添加成功"
  }
  ```

#### 5.3 更新购物车项
- **接口**: `PUT /api/cart`
- **功能**: 更新购物车项（数量或选中状态）
- **需要登录**: 是
- **请求参数**:
  ```json
  {
    "cart_id": 1,
    "quantity": 3,
    "selected": true
  }
  ```
- **返回**:
  ```json
  {
    "success": true,
    "message": "更新成功"
  }
  ```

#### 5.4 删除购物车项
- **接口**: `DELETE /api/cart`
- **功能**: 删除购物车项或清空购物车
- **需要登录**: 是
- **请求参数**:
  ```json
  {
    "cart_id": 1  // 单个删除
  }
  ```
  或
  ```json
  {
    "clear_all": true  // 清空全部
  }
  ```
- **返回**:
  ```json
  {
    "success": true,
    "message": "删除成功"
  }
  ```

### 6. 支付接口

#### 6.1 支付（Demo）
- **接口**: `POST /api/payment`
- **功能**: 处理支付请求（当前为演示版本）
- **需要登录**: 是
- **请求参数**:
  ```json
  {
    "type": "alipay",  // alipay, wechat, paypal
    "amount": 99.99
  }
  ```
- **返回**:
  ```json
  {
    "success": true,
    "message": "支付成功（alipay）",
    "payment_id": "PAY_20240101120000",
    "amount": 99.99
  }
  ```
- **注意**: 当前为演示版本，不会进行真实支付

## WebSocket 接口

### 聊天室

#### 连接事件
- **事件**: `connect`
- **功能**: 客户端连接时自动触发，加入聊天室

#### 断开事件
- **事件**: `disconnect`
- **功能**: 客户端断开时自动触发，离开聊天室

#### 发送消息
- **事件**: `chat_message`
- **功能**: 发送聊天消息
- **请求参数**:
  ```json
  {
    "message": "消息内容"
  }
  ```

#### 接收消息
- **事件**: `message`
- **功能**: 接收聊天消息
- **消息格式**:
  ```json
  {
    "type": "user",  // user 或 system
    "username": "用户名",
    "content": "消息内容",
    "timestamp": "2024-01-01T12:00:00"
  }
  ```

## 错误码

- **200**: 成功
- **401**: 未登录
- **404**: 资源不存在

## 使用示例

### JavaScript (Fetch API)

```javascript
// 登录
const response = await fetch('/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    account: 'admin',
    password: 'admin123'
  })
});

// 获取商品列表
const items = await fetch('/api/items?page=1&per_page=10&category=weapon')
  .then(res => res.json());

// 添加收藏
await fetch('/api/favorites', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    item_id: 1
  })
});
```

### Python (Requests)

```python
import requests

# 登录
session = requests.Session()
response = session.post('http://localhost:5000/login', json={
    'account': 'admin',
    'password': 'admin123'
})

# 获取商品列表
items = session.get('http://localhost:5000/api/items', params={
    'page': 1,
    'per_page': 10,
    'category': 'weapon'
}).json()

# 添加收藏
session.post('http://localhost:5000/api/favorites', json={
    'item_id': 1
})
```

## 注意事项

1. 所有需要登录的接口都需要先调用 `/login` 接口
2. 登录后会自动设置 Session，后续请求会自动携带
3. 支付接口当前为演示版本，不会进行真实支付
4. WebSocket 连接需要客户端支持 Socket.IO

