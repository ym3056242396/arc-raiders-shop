# 快速开始指南

## 安装步骤

### 1. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 2. （可选）创建默认图片

如果你想生成默认的图片文件，可以运行：

```bash
pip install Pillow
python create_default_images.py
```

或者手动在 `static/images/` 目录下放置以下图片：
- `login-bg.jpg` - 登录页面背景（1920x1080 推荐）
- `default-avatar.png` - 默认头像（100x100 推荐）
- `default-item.png` - 默认道具图标（100x100 推荐）

### 3. 启动应用

**Windows (PowerShell):**
```powershell
.\run.bat
```

**Windows (命令提示符 CMD):**
```cmd
run.bat
```

**Windows (文件资源管理器):**
直接双击 `run.bat` 文件

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

**或者直接运行:**
```bash
python app.py
```

> **注意**: 在 PowerShell 中运行批处理文件时，必须使用 `.\run.bat` 而不是 `run.bat`，这是 PowerShell 的安全特性。

### 4. 访问应用

打开浏览器访问: `http://localhost:5000`

### 5. 登录

- **账号**: `admin`
- **密码**: `admin123`

## 功能说明

### 登录界面
- 支持背景图片渲染
- 账号密码登录

### 主界面
- **左侧菜单栏**: 可收起/展开
- **头像图标**: 点击可跳转到个人详情页
- **设置图标**: 可切换白天/黑夜模式
- **首页**: 全屏图片展示，可选择跳转到各个模块

### 交易板
- 分页查询道具列表
- 支持按分类筛选（武器、护甲、饰品）
- 操作功能：
  - 查看详情（弹框显示详细信息和市场数据图表）
  - 收藏
  - 加入购物车
  - 直接购买

### 收藏栏
- 分页查询收藏的道具
- 支持模糊名称搜索
- 可取消收藏

### 购物车
- 显示已添加的商品
- 支持勾选、修改数量
- 支持全选、清空、一键购买
- 结算时可选择支付方式（支付宝、微信、PayPal - Demo）

### 聊天室
- 实时聊天功能
- 支持商品交易讨论

### 个人详情
- 修改用户名
- 修改账号
- 修改密码
- 修改邮箱
- 上传头像

## 打包为可执行文件

### 使用 PyInstaller

```bash
pip install pyinstaller
pyinstaller build.spec
```

打包后的可执行文件在 `dist/` 目录下。

### 注意事项

1. 首次打包可能需要较长时间
2. 打包后的文件会比较大（包含 Python 解释器）
3. 建议在目标系统上测试打包后的程序

## 常见问题

### 1. 端口被占用

如果 5000 端口被占用，可以修改 `app.py` 最后一行的端口号：

```python
socketio.run(app, debug=True, host='0.0.0.0', port=5000)
```

### 2. 图片不显示

确保 `static/images/` 目录下有相应的图片文件，或者运行 `create_default_images.py` 生成默认图片。

### 3. 数据丢失

当前版本使用 JSON 文件存储数据，数据文件在 `data/` 目录下。请定期备份这些文件。

## 下一步

- 集成真实数据库（SQLite/MySQL/PostgreSQL）
- 接入真实支付接口
- 完善图片上传功能
- 添加用户注册功能
- 优化响应式设计

