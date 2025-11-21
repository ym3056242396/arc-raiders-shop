#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
创建默认图片文件的脚本
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_default_avatar():
    """创建默认头像"""
    img = Image.new('RGB', (100, 100), color='#4CAF50')
    draw = ImageDraw.Draw(img)
    # 绘制一个简单的用户图标
    draw.ellipse([20, 20, 80, 80], fill='white')
    draw.ellipse([35, 35, 65, 65], fill='#4CAF50')
    os.makedirs('static/images', exist_ok=True)
    img.save('static/images/default-avatar.png')
    print('创建默认头像成功')

def create_default_item():
    """创建默认道具图标"""
    img = Image.new('RGB', (100, 100), color='#2196F3')
    draw = ImageDraw.Draw(img)
    # 绘制一个简单的盒子图标
    draw.rectangle([20, 20, 80, 80], fill='white', outline='#2196F3', width=3)
    draw.line([20, 40, 80, 40], fill='#2196F3', width=2)
    os.makedirs('static/images', exist_ok=True)
    img.save('static/images/default-item.png')
    print('创建默认道具图标成功')

def create_login_bg():
    """创建登录背景"""
    img = Image.new('RGB', (1920, 1080), color='#667eea')
    draw = ImageDraw.Draw(img)
    # 创建渐变效果
    for i in range(1080):
        r = int(102 + (118 - 102) * i / 1080)
        g = int(126 + (75 - 126) * i / 1080)
        b = int(234 + (162 - 234) * i / 1080)
        draw.line([(0, i), (1920, i)], fill=(r, g, b))
    os.makedirs('static/images', exist_ok=True)
    img.save('static/images/login-bg.jpg', quality=85)
    print('创建登录背景成功')

if __name__ == '__main__':
    try:
        create_default_avatar()
        create_default_item()
        create_login_bg()
        print('所有默认图片创建完成！')
    except ImportError:
        print('需要安装 Pillow 库: pip install Pillow')
        print('或者手动在 static/images/ 目录下放置以下图片:')
        print('  - login-bg.jpg (登录背景)')
        print('  - default-avatar.png (默认头像)')
        print('  - default-item.png (默认道具图标)')


