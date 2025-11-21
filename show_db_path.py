"""
显示数据库文件位置的工具
"""
import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

def get_database_path():
    """获取数据库文件的完整路径"""
    # 获取数据库 URI
    db_uri = 'sqlite:///shop.db'
    
    # 解析 SQLite URI
    if db_uri.startswith('sqlite:///'):
        # 移除 'sqlite:///' 前缀
        db_path = db_uri.replace('sqlite:///', '')
        
        # 如果是相对路径，需要确定实际位置
        if not os.path.isabs(db_path):
            # 在 Flask 中，SQLite 数据库默认存储在 instance 目录
            # 开发模式：项目根目录/instance/shop.db
            # 打包模式：可执行文件目录/instance/shop.db
            
            if getattr(sys, 'frozen', False):
                # 打包后的可执行文件
                # 数据库在可执行文件同目录的 instance 文件夹中
                base_dir = os.path.dirname(sys.executable)
            else:
                # 开发模式
                # 数据库在项目根目录的 instance 文件夹中
                base_dir = os.path.dirname(os.path.abspath(__file__))
            
            db_path = os.path.join(base_dir, 'instance', 'shop.db')
        else:
            db_path = db_path
        
        return db_path
    
    return None

def main():
    """主函数"""
    print("=" * 60)
    print("数据库文件位置查询工具")
    print("=" * 60)
    
    # 获取数据库路径
    db_path = get_database_path()
    
    if db_path:
        print(f"\n数据库文件路径：")
        print(f"  {db_path}")
        print(f"\n绝对路径：")
        abs_path = os.path.abspath(db_path)
        print(f"  {abs_path}")
        
        # 检查文件是否存在
        if os.path.exists(db_path):
            file_size = os.path.getsize(db_path)
            print(f"\n状态：✅ 文件存在")
            print(f"大小：{file_size:,} 字节 ({file_size / 1024:.2f} KB)")
            
            # 获取文件修改时间
            import datetime
            mtime = os.path.getmtime(db_path)
            mtime_str = datetime.datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
            print(f"修改时间：{mtime_str}")
        else:
            print(f"\n状态：❌ 文件不存在（首次运行时会自动创建）")
        
        # 显示目录信息
        db_dir = os.path.dirname(db_path)
        print(f"\n数据库目录：")
        print(f"  {db_dir}")
        
        if os.path.exists(db_dir):
            print(f"  状态：✅ 目录存在")
        else:
            print(f"  状态：❌ 目录不存在（首次运行时会自动创建）")
        
        # 显示运行模式
        print(f"\n运行模式：")
        if getattr(sys, 'frozen', False):
            print(f"  📦 打包模式（可执行文件）")
            print(f"  可执行文件位置：{sys.executable}")
        else:
            print(f"  🔧 开发模式（Python 脚本）")
            print(f"  脚本位置：{os.path.abspath(__file__)}")
    else:
        print("\n❌ 无法确定数据库路径")
    
    print("\n" + "=" * 60)
    print("\n提示：")
    print("  - 可以使用 DB Browser for SQLite 打开数据库文件")
    print("  - 下载地址：https://sqlitebrowser.org/")
    print("=" * 60)

if __name__ == '__main__':
    main()


