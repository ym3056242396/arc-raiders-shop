# ARC Raiders Shop

一个基于 Flask 的在线交易平台，支持道具交易、购物车、收藏、聊天等功能。

## 功能特性

- 🔐 用户登录系统
- 🏠 首页展示
- 💼 交易板（分页查询、分类筛选、详情查看）
- ⭐ 收藏栏（模糊搜索）
- 🛒 购物车（数量管理、批量购买）
- 💬 实时聊天室
- 👤 个人中心（修改用户信息）
- ⚙️ 主题设置（白天/黑夜模式）
- 💳 支付系统（支付宝、微信、PayPal - Demo）

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 准备图片资源

在 `static/images/` 目录下放置以下图片：
- `login-bg.jpg` - 登录页面背景
- `default-avatar.png` - 默认头像
- `default-item.png` - 默认道具图标

### 3. 运行应用

**Windows (PowerShell):**
```powershell
.\run.bat
```

**Windows (命令提示符 CMD):**
```cmd
run.bat
```

**或者直接运行:**
```bash
python app.py
```

应用将在 `http://localhost:5000` 启动

> **注意**: 在 PowerShell 中运行批处理文件时，必须使用 `.\run.bat` 而不是 `run.bat`。

### 4. 默认账号

- 账号: `admin`
- 密码: `admin123`

## 打包为可执行文件

使用 PyInstaller 打包：

```bash
pyinstaller build.spec
```

打包后的可执行文件将在 `dist/` 目录下。

## 项目结构

```
arc-raiders-shop/
├── app.py                 # Flask 主应用
├── requirements.txt       # Python 依赖
├── build.spec            # PyInstaller 打包配置
├── templates/            # HTML 模板
│   ├── login.html
│   └── index.html
├── static/               # 静态资源
│   ├── css/
│   │   ├── login.css
│   │   └── main.css
│   ├── js/
│   │   ├── login.js
│   │   └── main.js
│   └── images/           # 图片资源
└── data/                 # 数据存储（JSON文件）
    ├── users.json
    ├── items.json
    ├── cart.json
    └── favorites.json
```

## 技术栈

- **后端**: Flask, Flask-SocketIO
- **前端**: HTML, CSS, JavaScript
- **图表**: Chart.js
- **实时通信**: WebSocket (Socket.IO)

## 注意事项

1. 当前版本使用 JSON 文件存储数据，生产环境建议使用数据库（如 SQLite、MySQL、PostgreSQL）
2. 支付功能为 Demo 版本，实际部署需要接入真实的支付接口
3. 图片上传功能需要完善，当前使用 base64 编码
4. 建议在生产环境中使用 HTTPS 和更安全的会话管理

## 开发计划

- [ ] 数据库集成
- [ ] 真实支付接口
- [ ] 图片上传功能完善
- [ ] 用户注册功能
- [ ] 更多主题选项
- [ ] 响应式设计优化

## 许可证

MIT License

