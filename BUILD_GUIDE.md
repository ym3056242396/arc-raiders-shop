# 打包桌面应用指南

本指南将帮助你将 ARC Raiders Shop 打包成 Windows 桌面应用程序。

## 准备工作

### 1. 确保已安装所有依赖

```powershell
pip install -r requirements.txt
```

### 2. 安装 PyInstaller（如果还没有）

```powershell
pip install pyinstaller
```

## 打包步骤

### 方法一：使用配置文件（推荐）

```powershell
pyinstaller build.spec
```

### 方法二：使用命令行参数

```powershell
pyinstaller --name="ARC_Raiders_Shop" ^
    --onefile ^
    --windowed ^
    --add-data "templates;templates" ^
    --add-data "static;static" ^
    --add-data "data;data" ^
    --hidden-import=flask ^
    --hidden-import=flask_socketio ^
    --hidden-import=flask_cors ^
    --hidden-import=eventlet ^
    --hidden-import=engineio ^
    --hidden-import=socketio ^
    app.py
```

## 打包后的文件位置

打包完成后，可执行文件位于：
```
dist/ARC_Raiders_Shop.exe
```

## 功能特性

打包后的应用具有以下特性：

1. **自动打开浏览器**：启动应用后会自动在默认浏览器中打开
2. **单文件执行**：所有依赖都打包在一个 `.exe` 文件中
3. **无控制台窗口**：运行时不会显示命令行窗口（`console=False`）
4. **数据持久化**：数据文件保存在应用同目录下的 `data/` 文件夹中

## 使用打包后的应用

1. 双击 `ARC_Raiders_Shop.exe` 启动应用
2. 应用会自动打开浏览器并访问 `http://localhost:5000`
3. 使用默认账号登录：
   - 账号：`admin`
   - 密码：`admin123`

## 打包优化建议

### 减小文件大小

如果打包后的文件太大，可以尝试：

1. **使用虚拟环境**：只安装必要的依赖
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **排除不必要的模块**：在 `build.spec` 中添加 `excludes`

3. **使用 UPX 压缩**（如果已安装 UPX）：
   ```powershell
   pyinstaller --upx-dir="C:\path\to\upx" build.spec
   ```

### 添加应用图标

1. 准备一个 `.ico` 格式的图标文件（如 `app.ico`）
2. 在 `build.spec` 中修改：
   ```python
   icon='app.ico',
   ```

### 创建安装程序

可以使用以下工具创建安装程序：

- **Inno Setup**（免费，Windows）
- **NSIS**（免费，跨平台）
- **Advanced Installer**（商业软件）

## 常见问题

### 1. 打包后无法启动

**问题**：双击 `.exe` 文件没有反应

**解决方案**：
- 使用命令行运行查看错误信息：
  ```powershell
  .\dist\ARC_Raiders_Shop.exe
  ```
- 检查是否缺少依赖文件
- 确保 `templates/`、`static/`、`data/` 文件夹已正确打包

### 2. 静态文件无法加载

**问题**：页面显示但样式/图片不显示

**解决方案**：
- 检查 `build.spec` 中的 `datas` 配置
- 确保路径使用正确的分隔符（Windows 使用 `;`，Linux/Mac 使用 `:`）

### 3. 文件过大

**问题**：打包后的 `.exe` 文件超过 100MB

**解决方案**：
- 这是正常的，因为包含了 Python 解释器和所有依赖
- 可以使用虚拟环境减少不必要的依赖
- 考虑使用 `--onedir` 模式（多文件模式）而不是 `--onefile`

### 4. 端口被占用

**问题**：启动时提示端口 5000 被占用

**解决方案**：
- 关闭其他使用 5000 端口的程序
- 或修改 `app.py` 中的端口号

## 测试打包后的应用

在分发应用之前，请在不同环境下测试：

1. **同一台电脑**：确保能正常启动和运行
2. **其他 Windows 电脑**：在没有安装 Python 的电脑上测试
3. **不同 Windows 版本**：Windows 10、Windows 11 等

## 分发应用

打包完成后，你可以：

1. **直接分发**：将 `dist/ARC_Raiders_Shop.exe` 分发给用户
2. **创建压缩包**：将 `.exe` 文件压缩后分发
3. **创建安装程序**：使用 Inno Setup 等工具创建专业的安装程序

## 注意事项

1. **杀毒软件**：打包后的 `.exe` 可能被误报为病毒，这是误报，可以添加到白名单
2. **首次运行**：首次运行可能需要较长时间解压文件
3. **数据备份**：提醒用户定期备份 `data/` 文件夹中的数据
4. **防火墙**：应用会在本地启动服务器，防火墙可能会询问权限

## 高级配置

### 修改应用名称和版本

在 `build.spec` 中修改：
```python
name='你的应用名称',
```

### 添加版本信息

创建 `version.txt` 文件，然后在 `build.spec` 中添加：
```python
version='version.txt',
```

### 多文件模式（可选）

如果单文件模式有问题，可以使用多文件模式：
```python
exe = EXE(
    ...
    onefile=False,  # 改为 False
    ...
)
```

这样会生成一个文件夹，包含所有依赖文件。

## 相关资源

- [PyInstaller 官方文档](https://pyinstaller.org/)
- [Flask 部署指南](https://flask.palletsprojects.com/en/latest/deploying/)


