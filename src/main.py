"""
Shapefile 解析与分析工具 - 主程序入口
"""
import sys
from PySide6.QtWidgets import QApplication

from ui.main_window import ShapefileAnalyzer


def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 设置应用程序信息
    app.setApplicationName("Shapefile Analyzer")
    app.setApplicationVersion("2.0")
    app.setOrganizationName("ShapefileAnalyzer")
    
    # 创建主窗口
    window = ShapefileAnalyzer()
    window.show()
    
    # 运行应用程序
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
