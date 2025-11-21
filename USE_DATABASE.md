# 使用数据库版本

## 快速开始

### 1. 安装数据库依赖

```bash
pip install Flask-SQLAlchemy
```

或安装所有依赖：

```bash
pip install -r requirements.txt
```

### 2. 选择使用数据库版本

**方法一：直接替换（推荐）**

1. 备份当前的 `app.py`：
   ```bash
   copy app.py app_json_backup.py
   ```

2. 替换为数据库版本：
   ```bash
   copy app_db.py app.py
   ```

**方法二：手动修改**

按照 `DATABASE_MIGRATION.md` 中的说明手动修改 `app.py`。

### 3. 迁移现有数据（可选）

如果你有现有的 JSON 数据需要迁移：

```bash
python migrate_json_to_db.py
```

### 4. 启动应用

```bash
python app.py
```

首次运行会自动创建数据库和默认数据。

## 数据库文件位置

- **开发模式**：`instance/shop.db`
- **打包后**：与可执行文件同目录的 `instance/shop.db`

## 优势

✅ **性能更好**：数据库查询比 JSON 文件读写快得多  
✅ **数据安全**：支持事务，数据更安全  
✅ **并发支持**：多用户同时访问不会冲突  
✅ **易于扩展**：可以轻松迁移到 MySQL/PostgreSQL  
✅ **密码加密**：使用 Werkzeug 的密码哈希，更安全  

## 数据库结构

- **users** - 用户表
- **items** - 道具表
- **item_sales** - 道具销售记录（用于图表）
- **favorites** - 收藏表
- **cart_items** - 购物车表

## 备份数据库

```bash
# Windows
copy instance\shop.db instance\shop_backup.db

# Linux/Mac
cp instance/shop.db instance/shop_backup.db
```

## 注意事项

1. 首次运行会自动创建数据库和默认数据
2. 默认账号密码不变：`admin` / `admin123`
3. 数据库文件会自动创建，无需手动操作
4. 如果迁移数据，原始 JSON 文件会保留作为备份

