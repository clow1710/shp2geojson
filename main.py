"""
Shapefile 解析与分析工具 - 项目启动入口
"""
import sys
import os
from pathlib import Path

# 将src目录添加到Python路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# 导入并运行主程序
from main import main

if __name__ == "__main__":
    main()
