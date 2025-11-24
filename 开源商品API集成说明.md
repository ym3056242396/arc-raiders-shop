# 开源商品API集成说明

## 📋 概述

项目已集成多个开源商品数据API，可以替换本地数据库的商品数据。支持自动切换和回退机制。

## 🎯 已集成的开源API

### 1. Fake Store API ⭐ 推荐
- **官网**: https://fakestoreapi.com
- **特点**:
  - ✅ 完全免费
  - ✅ 无需认证
  - ✅ 响应快速
  - ✅ 数据格式标准
- **数据量**: 20个商品
- **支持功能**: 商品列表、详情、分类
- **限制**: 无限制

### 2. DummyJSON
- **官网**: https://dummyjson.com
- **特点**:
  - ✅ 完全免费
  - ✅ 无需认证
  - ✅ 支持搜索和分页
  - ✅ 数据量大（100+商品）
- **数据量**: 100+商品
- **支持功能**: 商品列表、详情、搜索、分页
- **限制**: 无限制

## ⚙️ 配置方法

### 1. 编辑配置文件

打开 `external_apis_config.py` 文件：

```python
# 是否启用外部API（False时使用本地数据库）
USE_EXTERNAL_API = False  # 改为 True 启用外部API

# 当前使用的API（可以切换）
CURRENT_API = 'fakestore'  # 可选: 'fakestore', 'dummyjson'

# 缓存配置
CACHE_ENABLED = True  # 启用缓存
CACHE_DURATION = 300  # 缓存时间（秒）
```

### 2. 启用外部API

将 `USE_EXTERNAL_API` 设置为 `True`：

```python
USE_EXTERNAL_API = True
CURRENT_API = 'fakestore'  # 或 'dummyjson'
```

### 3. 切换API

修改 `CURRENT_API` 的值：

```python
# 使用 Fake Store API
CURRENT_API = 'fakestore'

# 使用 DummyJSON
CURRENT_API = 'dummyjson'
```

## 🔄 工作原理

### 自动回退机制

1. **优先使用外部API**: 如果 `USE_EXTERNAL_API=True`，优先从外部API获取数据
2. **自动回退**: 如果外部API失败（网络错误、超时等），自动回退到本地数据库
3. **无缝切换**: 用户无需关心数据来源，接口会自动处理

### 数据转换

外部API的数据格式会自动转换为项目标准格式：

```python
{
    'id': 商品ID,
    'name': 商品名称,
    'price': 价格,
    'category': 分类,
    'icon': 图片URL,
    'description': 描述
}
```

## 📊 API对比

| 特性 | Fake Store API | DummyJSON |
|------|---------------|-----------|
| 免费 | ✅ | ✅ |
| 无需认证 | ✅ | ✅ |
| 商品数量 | 20 | 100+ |
| 搜索功能 | ❌ | ✅ |
| 分页支持 | ❌ | ✅ |
| 分类筛选 | ✅ | ✅ |
| 响应速度 | 快 | 快 |
| 数据更新 | 静态 | 静态 |

## 🚀 使用示例

### 1. 启用 Fake Store API

```python
# external_apis_config.py
USE_EXTERNAL_API = True
CURRENT_API = 'fakestore'
```

### 2. 启用 DummyJSON

```python
# external_apis_config.py
USE_EXTERNAL_API = True
CURRENT_API = 'dummyjson'
```

### 3. 禁用外部API（使用本地数据库）

```python
# external_apis_config.py
USE_EXTERNAL_API = False
```

## 🔍 接口响应格式

启用外部API后，接口响应会包含数据来源信息：

```json
{
  "success": true,
  "data": [...],
  "total": 100,
  "page": 1,
  "per_page": 10,
  "source": "external_api",
  "api_name": "fakestore"
}
```

使用本地数据库时：

```json
{
  "success": true,
  "data": [...],
  "total": 100,
  "page": 1,
  "per_page": 10,
  "source": "database"
}
```

## ⚠️ 注意事项

1. **网络依赖**: 使用外部API需要网络连接
2. **响应时间**: 外部API可能有延迟，已启用缓存机制
3. **数据格式**: 不同API的数据格式可能不同，已自动转换
4. **分类映射**: 外部API的分类可能与项目不同，需要适配
5. **缓存机制**: 默认启用5分钟缓存，减少API调用

## 🛠️ 添加新的API

### 步骤1: 在配置文件中添加

编辑 `external_apis_config.py`：

```python
EXTERNAL_APIS = {
    'your_api': {
        'name': 'Your API Name',
        'base_url': 'https://api.example.com',
        'enabled': True,
        'description': 'API描述',
        'endpoints': {
            'products': '/products',
            'product_detail': '/products/{id}'
        },
        'data_mapping': {
            'id': 'id',
            'name': 'title',
            'price': 'price',
            'category': 'category',
            'icon': 'image',
            'description': 'description'
        }
    }
}
```

### 步骤2: 实现获取函数

在 `external_api_service.py` 中添加：

```python
def fetch_your_api_products(page=1, per_page=10, category=None, search=None):
    """从 Your API 获取商品数据"""
    try:
        # 实现API调用逻辑
        # ...
        return result
    except Exception as e:
        return {'success': False, 'message': str(e)}
```

### 步骤3: 在 fetch_external_products 中添加分支

```python
elif CURRENT_API == 'your_api':
    return fetch_your_api_products(page, per_page, category, search)
```

## 📝 测试

### 测试外部API

```bash
# 启动应用
python app.py

# 测试商品列表接口
curl "http://localhost:5000/api/items?page=1&per_page=10"

# 查看响应中的 source 字段
# 如果显示 "external_api"，说明正在使用外部API
```

## 🐛 故障排查

### 问题1: 外部API不工作

**检查**:
1. 网络连接是否正常
2. `USE_EXTERNAL_API` 是否为 `True`
3. `CURRENT_API` 是否配置正确
4. 查看控制台错误信息

### 问题2: 数据格式不匹配

**解决**: 检查 `data_mapping` 配置是否正确

### 问题3: 响应慢

**解决**: 
1. 启用缓存（`CACHE_ENABLED = True`）
2. 增加缓存时间（`CACHE_DURATION`）

## 📚 相关文件

- `external_apis_config.py` - API配置文件
- `external_api_service.py` - API服务实现
- `app.py` - 主应用（已集成外部API支持）

## 🔗 相关链接

- [Fake Store API 文档](https://fakestoreapi.com/docs)
- [DummyJSON 文档](https://dummyjson.com/docs)
- [项目API文档](./API文档.md)

