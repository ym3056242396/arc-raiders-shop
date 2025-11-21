# 数据库迁移指南

本指南将帮助你从 JSON 文件存储迁移到 SQLite 数据库。

## 为什么使用数据库？

- ✅ **更好的性能**：查询和更新更快
- ✅ **数据完整性**：支持事务和外键约束
- ✅ **并发安全**：多用户同时访问更安全
- ✅ **易于扩展**：可以轻松迁移到 MySQL/PostgreSQL
- ✅ **数据备份**：单个数据库文件，易于备份

## 迁移步骤

### 1. 安装数据库依赖

```bash
pip install Flask-SQLAlchemy
```

### 2. 更新 requirements.txt

已自动添加 `Flask-SQLAlchemy` 到依赖列表。

### 3. 修改 app.py

将 `app.py` 中的 JSON 文件操作替换为数据库操作。主要修改：

- 导入数据库模块
- 初始化数据库
- 替换所有 `load_json` 和 `save_json` 调用为数据库查询

### 4. 运行迁移脚本（可选）

如果你想保留现有的 JSON 数据，可以运行迁移脚本：

```bash
python migrate_json_to_db.py
```

### 5. 测试

启动应用，确保所有功能正常工作。

## 数据库结构

### 表结构

1. **users** - 用户表
   - id, username, account, password, email, avatar, created_at

2. **items** - 道具表
   - id, name, price, category, icon, description, created_at

3. **item_sales** - 道具销售记录表
   - id, item_id, date, price, volume

4. **favorites** - 收藏表
   - id, user_id, item_id, created_at

5. **cart_items** - 购物车表
   - id, user_id, item_id, quantity, selected, created_at

## 数据迁移

### 从 JSON 迁移到数据库

运行迁移脚本：

```bash
python migrate_json_to_db.py
```

这将：
1. 读取现有的 JSON 文件
2. 将数据导入到数据库
3. 保留原始 JSON 文件作为备份

## 备份数据库

SQLite 数据库文件位于 `instance/shop.db`，定期备份此文件即可。

```bash
# 备份
copy instance\shop.db instance\shop_backup.db

# 恢复
copy instance\shop_backup.db instance\shop.db
```

## 升级到其他数据库

如果需要使用 MySQL 或 PostgreSQL：

1. 修改 `app.py` 中的数据库连接字符串
2. 安装对应的数据库驱动：
   - MySQL: `pip install pymysql`
   - PostgreSQL: `pip install psycopg2`

## 注意事项

1. 首次运行会自动创建数据库和表
2. 如果数据库文件不存在，会自动创建默认数据
3. 密码使用 Werkzeug 的哈希加密，更安全
4. 数据库文件位于 `instance/shop.db`

