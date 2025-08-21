"""
信息显示选项卡组件
"""
from typing import List, Tuple
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTabWidget, QTableWidget, 
    QTableWidgetItem, QHeaderView
)


class InfoTabs(QWidget):
    """信息显示选项卡组件"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 创建选项卡窗口
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        
        # 基本信息选项卡
        self.basic_info_table = self._create_table(["属性", "值"])
        self.tabs.addTab(self.basic_info_table, "基本信息")
        
        # 字段信息选项卡
        self.fields_info_table = self._create_table(["字段名", "数据类型", "示例值"])
        self.tabs.addTab(self.fields_info_table, "字段信息")
        
        # 几何信息选项卡
        self.geometry_info_table = self._create_table(["属性", "值"])
        self.tabs.addTab(self.geometry_info_table, "几何信息")
    
    def _create_table(self, headers: List[str]) -> QTableWidget:
        """创建表格
        
        Args:
            headers: 表头列表
            
        Returns:
            配置好的表格组件
        """
        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setAlternatingRowColors(True)
        return table
    
    def update_basic_info(self, info_data: List[Tuple[str, str]]):
        """更新基本信息
        
        Args:
            info_data: 基本信息数据 [(属性, 值), ...]
        """
        self.basic_info_table.setRowCount(len(info_data))
        for i, (key, value) in enumerate(info_data):
            self.basic_info_table.setItem(i, 0, QTableWidgetItem(key))
            self.basic_info_table.setItem(i, 1, QTableWidgetItem(str(value)))
    
    def update_fields_info(self, fields_data: List[Tuple[str, str, str]]):
        """更新字段信息
        
        Args:
            fields_data: 字段信息数据 [(字段名, 数据类型, 示例值), ...]
        """
        self.fields_info_table.setRowCount(len(fields_data))
        for i, (field_name, field_type, sample_value) in enumerate(fields_data):
            self.fields_info_table.setItem(i, 0, QTableWidgetItem(field_name))
            self.fields_info_table.setItem(i, 1, QTableWidgetItem(field_type))
            self.fields_info_table.setItem(i, 2, QTableWidgetItem(sample_value))
    
    def update_geometry_info(self, geometry_data: List[Tuple[str, str]]):
        """更新几何信息
        
        Args:
            geometry_data: 几何信息数据 [(属性, 值), ...]
        """
        self.geometry_info_table.setRowCount(len(geometry_data))
        for i, (key, value) in enumerate(geometry_data):
            self.geometry_info_table.setItem(i, 0, QTableWidgetItem(key))
            self.geometry_info_table.setItem(i, 1, QTableWidgetItem(str(value)))
    
    def clear_all(self):
        """清空所有表格"""
        self.basic_info_table.setRowCount(0)
        self.fields_info_table.setRowCount(0)
        self.geometry_info_table.setRowCount(0)
