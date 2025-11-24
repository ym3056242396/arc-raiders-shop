"""
外部商品API服务
支持从多个开源API获取商品数据
"""
import requests
import time
from functools import lru_cache
from external_apis_config import EXTERNAL_APIS, CURRENT_API, USE_EXTERNAL_API, CACHE_ENABLED, CACHE_DURATION

# 简单的内存缓存
_cache = {}
_cache_time = {}


def get_cached_data(key):
    """获取缓存数据"""
    if not CACHE_ENABLED:
        return None
    
    if key in _cache:
        if time.time() - _cache_time.get(key, 0) < CACHE_DURATION:
            return _cache[key]
        else:
            # 缓存过期，删除
            del _cache[key]
            del _cache_time[key]
    return None


def set_cached_data(key, value):
    """设置缓存数据"""
    if CACHE_ENABLED:
        _cache[key] = value
        _cache_time[key] = time.time()


def fetch_fakestore_products(page=1, per_page=10, category=None, search=None):
    """
    从 Fake Store API 获取商品数据
    API: https://fakestoreapi.com
    """
    try:
        base_url = EXTERNAL_APIS['fakestore']['base_url']
        endpoint = EXTERNAL_APIS['fakestore']['endpoints']['products']
        
        # 构建缓存key
        cache_key = f"fakestore_{page}_{per_page}_{category}_{search}"
        cached = get_cached_data(cache_key)
        if cached:
            return cached
        
        # 获取所有商品
        url = f"{base_url}{endpoint}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        all_products = response.json()
        
        # 分类筛选
        if category:
            all_products = [p for p in all_products if p.get('category') == category]
        
        # 搜索筛选
        if search:
            search_lower = search.lower()
            all_products = [p for p in all_products if search_lower in p.get('title', '').lower()]
        
        # 分页
        total = len(all_products)
        start = (page - 1) * per_page
        end = start + per_page
        products = all_products[start:end]
        
        # 数据转换
        mapping = EXTERNAL_APIS['fakestore']['data_mapping']
        items = []
        for product in products:
            item = {
                'id': product.get(mapping['id']),
                'name': product.get(mapping['name']),
                'price': float(product.get(mapping['price'], 0)),
                'category': product.get(mapping['category'], 'other'),
                'icon': product.get(mapping['icon']),
                'description': product.get(mapping['description'], '')
            }
            items.append(item)
        
        result = {
            'success': True,
            'data': items,
            'total': total,
            'page': page,
            'per_page': per_page
        }
        
        set_cached_data(cache_key, result)
        return result
        
    except Exception as e:
        return {
            'success': False,
            'message': f'Fake Store API 错误: {str(e)}',
            'data': [],
            'total': 0,
            'page': page,
            'per_page': per_page
        }


def fetch_dummyjson_products(page=1, per_page=10, category=None, search=None):
    """
    从 DummyJSON API 获取商品数据
    API: https://dummyjson.com
    """
    try:
        base_url = EXTERNAL_APIS['dummyjson']['base_url']
        
        # 构建缓存key
        cache_key = f"dummyjson_{page}_{per_page}_{category}_{search}"
        cached = get_cached_data(cache_key)
        if cached:
            return cached
        
        # 构建请求URL
        if search:
            # 使用搜索接口
            url = f"{base_url}/products/search"
            params = {
                'q': search,
                'limit': per_page,
                'skip': (page - 1) * per_page
            }
        else:
            # 使用商品列表接口
            url = f"{base_url}/products"
            params = {
                'limit': per_page,
                'skip': (page - 1) * per_page
            }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        products = data.get('products', [])
        total = data.get('total', len(products))
        
        # 分类筛选（如果提供了分类）
        if category:
            products = [p for p in products if p.get('category') == category]
            total = len(products)
        
        # 数据转换
        mapping = EXTERNAL_APIS['dummyjson']['data_mapping']
        items = []
        for product in products:
            item = {
                'id': product.get(mapping['id']),
                'name': product.get(mapping['name']),
                'price': float(product.get(mapping['price'], 0)),
                'category': product.get(mapping['category'], 'other'),
                'icon': product.get(mapping['icon']),
                'description': product.get(mapping['description'], '')
            }
            items.append(item)
        
        result = {
            'success': True,
            'data': items,
            'total': total,
            'page': page,
            'per_page': per_page
        }
        
        set_cached_data(cache_key, result)
        return result
        
    except Exception as e:
        return {
            'success': False,
            'message': f'DummyJSON API 错误: {str(e)}',
            'data': [],
            'total': 0,
            'page': page,
            'per_page': per_page
        }


def fetch_external_product_detail(item_id):
    """
    从外部API获取商品详情
    """
    if not USE_EXTERNAL_API:
        return None
    
    api_config = EXTERNAL_APIS.get(CURRENT_API)
    if not api_config or not api_config.get('enabled'):
        return None
    
    try:
        base_url = api_config['base_url']
        endpoint_template = api_config['endpoints'].get('product_detail', '/products/{id}')
        url = f"{base_url}{endpoint_template.format(id=item_id)}"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        product = response.json()
        
        # 数据转换
        mapping = api_config['data_mapping']
        item = {
            'id': product.get(mapping['id']),
            'name': product.get(mapping['name']),
            'price': float(product.get(mapping['price'], 0)),
            'category': product.get(mapping['category'], 'other'),
            'icon': product.get(mapping['icon']),
            'description': product.get(mapping['description'], ''),
            'sales': []  # 外部API通常不提供销售数据
        }
        
        return {
            'success': True,
            'data': item
        }
    except Exception as e:
        return {
            'success': False,
            'message': f'获取商品详情失败: {str(e)}'
        }


def fetch_external_products(page=1, per_page=10, categories=None, search=None):
    """
    从外部API获取商品列表
    根据配置自动选择API
    """
    if not USE_EXTERNAL_API:
        return None
    
    api_config = EXTERNAL_APIS.get(CURRENT_API)
    if not api_config or not api_config.get('enabled'):
        return None
    
    # 根据当前API选择对应的函数
    if CURRENT_API == 'fakestore':
        # Fake Store API 只支持单个分类
        category = categories[0] if categories else None
        return fetch_fakestore_products(page, per_page, category, search)
    elif CURRENT_API == 'dummyjson':
        # DummyJSON 支持搜索和分页
        category = categories[0] if categories else None
        return fetch_dummyjson_products(page, per_page, category, search)
    else:
        return {
            'success': False,
            'message': f'不支持的API: {CURRENT_API}',
            'data': [],
            'total': 0,
            'page': page,
            'per_page': per_page
        }

