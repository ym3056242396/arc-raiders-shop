# 数据库集成指南

本指南将帮助你将项目从 JSON 文件存储迁移到 SQLite 数据库。

## 为什么选择 SQLite？

- ✅ **无需安装**：SQLite 是 Python 标准库的一部分
- ✅ **单文件存储**：所有数据存储在一个 `.db` 文件中
- ✅ **适合桌面应用**：打包时可以直接包含数据库文件
- ✅ **轻量级**：性能优秀，适合中小型应用
- ✅ **跨平台**：Windows、Linux、Mac 都支持

## 安装步骤

### 1. 安装依赖

```powershell
pip install Flask-SQLAlchemy
```

或者更新 requirements.txt：

```powershell
pip install -r requirements.txt
```

### 2. 初始化数据库

运行数据库初始化脚本：

```powershell
python database_setup.py
```

这将：
- 创建数据库文件 `instance/shop.db`
- 创建所有数据表
- 插入默认用户和道具数据

### 3. 迁移现有数据（可选）

如果你有现有的 JSON 数据需要迁移，可以运行：

```powershell
python migrate_json_to_db.py
```

## 数据库结构

### 表结构

1. **users** - 用户表
   - id, username, account, password, email, avatar, created_at

2. **items** - 道具表
   - id, name, price, category, icon, description, created_at

3. **item_sales** - 市场销售数据表
   - id, item_id, date, price, volume

4. **favorites** - 收藏表
   - id, user_id, item_id, created_at

5. **cart_items** - 购物车表
   - id, user_id, item_id, quantity, selected, created_at

## 使用数据库后的优势

1. **数据一致性**：数据库保证数据完整性
2. **查询性能**：SQL 查询比 JSON 文件操作更快
3. **并发支持**：多个用户同时访问不会冲突
4. **数据安全**：事务支持，数据更安全
5. **易于扩展**：可以轻松添加新功能

## 数据库文件位置

- **开发模式**：`instance/shop.db`
- **打包后**：与应用可执行文件同目录下的 `instance/shop.db`

## 备份数据库

定期备份 `instance/shop.db` 文件即可。SQLite 数据库是单个文件，备份非常方便。

## 切换到其他数据库

如果需要使用 MySQL 或 PostgreSQL，只需修改 `app.py` 中的数据库连接字符串：

```python
# SQLite (当前)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shop.db'

# MySQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://user:password@localhost/shop'

# PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@localhost/shop'
```

## 常见问题

### 1. 数据库文件在哪里？

数据库文件在 `instance/shop.db`。如果目录不存在，会自动创建。

### 2. 如何重置数据库？

删除 `instance/shop.db` 文件，然后重新运行 `python database_setup.py`

### 3. 如何查看数据库内容？

可以使用 SQLite 浏览器工具：
- **DB Browser for SQLite**（免费）
- **SQLiteStudio**（免费）
- 命令行：`sqlite3 instance/shop.db`

### 4. 打包时数据库会包含吗？

不会自动包含。你需要：
1. 在打包配置中添加 `instance/` 目录
2. 或者让应用在首次运行时自动创建数据库

## 下一步

- [ ] 添加密码哈希（使用 werkzeug.security）
- [ ] 添加数据库索引优化查询
- [ ] 添加数据迁移工具
- [ ] 实现数据库备份功能


