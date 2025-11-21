# 修复 async_mode 问题

## 问题

打包后运行出现：
```
ValueError: Invalid async_mode specified
```

## 根本原因

Flask-SocketIO 在打包环境中无法正确检测或加载异步驱动模块。

## 解决方案

### 1. 修改 app.py

在打包环境中**强制使用 threading 模式**，并确保相关模块已导入：

```python
if getattr(sys, 'frozen', False):
    # 打包环境：强制使用 threading 模式
    import threading
    import queue
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading', ...)
```

### 2. 更新 build.spec

在 `hiddenimports` 中添加 engineio 的异步驱动模块：

```python
hiddenimports=[
    ...
    'engineio.async_drivers',
    'engineio.async_drivers.threading',
    'engineio.async_drivers.gevent',
    'engineio.async_drivers.eventlet',
    ...
]
```

## 重新打包步骤

1. **清理旧文件**：
   ```powershell
   Remove-Item -Recurse -Force dist, build, __pycache__ -ErrorAction SilentlyContinue
   ```

2. **重新打包**：
   ```powershell
   pyinstaller build.spec
   ```

3. **测试**：
   运行 `dist\ARC_Raiders_Shop.exe`

## 为什么使用 threading 模式？

- ✅ threading 是 Python 标准库，无需额外依赖
- ✅ 在打包环境中最稳定
- ✅ 不需要 eventlet 或 gevent
- ✅ 兼容性最好

## 验证

打包成功后，应用应该能够：
- ✅ 正常启动
- ✅ 自动打开浏览器
- ✅ SocketIO 连接正常（聊天室功能可用）


