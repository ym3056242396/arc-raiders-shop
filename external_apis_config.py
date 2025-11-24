"""
外部商品API配置
支持多个开源商品数据API，可以切换使用
"""

# 可用的外部API配置
EXTERNAL_APIS = {
    'fakestore': {
        'name': 'Fake Store API',
        'base_url': 'https://fakestoreapi.com',
        'enabled': True,
        'description': '完全免费，无需认证，提供模拟电商商品数据',
        'endpoints': {
            'products': '/products',
            'product_detail': '/products/{id}',
            'categories': '/products/categories',
            'category_products': '/products/category/{category}'
        },
        'rate_limit': None,  # 无限制
        'data_mapping': {
            'id': 'id',
            'name': 'title',
            'price': 'price',
            'category': 'category',
            'icon': 'image',
            'description': 'description'
        }
    },
    'dummyjson': {
        'name': 'DummyJSON',
        'base_url': 'https://dummyjson.com',
        'enabled': True,
        'description': '免费JSON数据API，支持搜索和分页',
        'endpoints': {
            'products': '/products',
            'product_detail': '/products/{id}',
            'search': '/products/search',
            'categories': '/products/categories'
        },
        'rate_limit': None,
        'data_mapping': {
            'id': 'id',
            'name': 'title',
            'price': 'price',
            'category': 'category',
            'icon': 'thumbnail',
            'description': 'description'
        }
    },
    'jsonplaceholder': {
        'name': 'JSONPlaceholder',
        'base_url': 'https://jsonplaceholder.typicode.com',
        'enabled': False,  # 这个API不提供商品数据，仅作示例
        'description': '测试用REST API（不包含商品数据）',
        'endpoints': {},
        'rate_limit': None,
        'data_mapping': {}
    }
}

# 当前使用的API（可以切换）
CURRENT_API = 'fakestore'  # 可选: 'fakestore', 'dummyjson'

# 是否启用外部API（False时使用本地数据库）
USE_EXTERNAL_API = True  # 设置为 True 启用外部API

# 缓存配置
CACHE_ENABLED = True
CACHE_DURATION = 300  # 缓存时间（秒）

