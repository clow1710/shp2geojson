"""
分类和导出组件
"""
from typing import List, Tuple, Callable, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel, 
    QComboBox, QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QCheckBox, QLineEdit, QProgressBar, QMessageBox
)
from PySide6.QtCore import Signal, Qt


class ClassificationWidget(QWidget):
    """分类和导出组件"""
    
    # 信号定义
    classification_requested = Signal(str)  # 请求分类信号
    export_all_requested = Signal(str)      # 导出全部数据信号
    export_classified_requested = Signal(str)  # 导出分类数据信号
    browse_output_requested = Signal()      # 浏览输出路径信号
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 属性归类区域
        self._create_classification_group(layout)
        
        # 导出设置区域
        self._create_export_group(layout)
        
        # 清空按钮
        self.clear_btn = QPushButton("清空所有数据")
        layout.addWidget(self.clear_btn)
    
    def _create_classification_group(self, parent_layout: QVBoxLayout):
        """创建分类组件"""
        classification_group = QGroupBox("属性归类")
        classification_layout = QVBoxLayout()
        classification_group.setLayout(classification_layout)
        
        # 归类选择区域
        classify_control_layout = QHBoxLayout()
        classify_control_layout.addWidget(QLabel("归类属性:"))
        
        self.classification_field_combo = QComboBox()
        self.classification_field_combo.currentTextChanged.connect(self._on_field_changed)
        classify_control_layout.addWidget(self.classification_field_combo)
        
        self.classify_btn = QPushButton("开始归类")
        self.classify_btn.clicked.connect(self._on_classify_clicked)
        self.classify_btn.setEnabled(False)
        classify_control_layout.addWidget(self.classify_btn)
        
        classification_layout.addLayout(classify_control_layout)
        
        # 属性选择区域
        attributes_group = QGroupBox("导出属性选择")
        attributes_layout = QVBoxLayout()
        attributes_group.setLayout(attributes_layout)
        
        # 属性选择说明
        attributes_layout.addWidget(QLabel("选择导出时要包含的属性字段:"))
        
        # 属性选择表格
        self.attributes_table = QTableWidget()
        self.attributes_table.setColumnCount(2)
        self.attributes_table.setHorizontalHeaderLabels(["属性名", "包含"])
        self.attributes_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.attributes_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.attributes_table.setAlternatingRowColors(True)
        self.attributes_table.setMaximumHeight(150)
        attributes_layout.addWidget(self.attributes_table)
        
        # 全选/取消全选按钮
        select_buttons_layout = QHBoxLayout()
        self.select_all_btn = QPushButton("全选")
        self.select_all_btn.clicked.connect(self._select_all_attributes)
        select_buttons_layout.addWidget(self.select_all_btn)
        
        self.deselect_all_btn = QPushButton("取消全选")
        self.deselect_all_btn.clicked.connect(self._deselect_all_attributes)
        select_buttons_layout.addWidget(self.deselect_all_btn)
        
        attributes_layout.addLayout(select_buttons_layout)
        classification_layout.addWidget(attributes_group)
        
        # 归类结果显示
        self.classification_results_table = QTableWidget()
        self.classification_results_table.setColumnCount(2)
        self.classification_results_table.setHorizontalHeaderLabels(["分类值", "要素数量"])
        self.classification_results_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.classification_results_table.setAlternatingRowColors(True)
        classification_layout.addWidget(self.classification_results_table)
        
        parent_layout.addWidget(classification_group)
    
    def _create_export_group(self, parent_layout: QVBoxLayout):
        """创建导出组件"""
        export_group = QGroupBox("导出设置")
        export_layout = QVBoxLayout()
        export_group.setLayout(export_layout)
        
        # 导出选项
        export_options_layout = QVBoxLayout()
        
        self.export_all_radio = QCheckBox("导出全部数据")
        self.export_all_radio.setChecked(True)
        export_options_layout.addWidget(self.export_all_radio)
        
        self.export_classified_radio = QCheckBox("按分类导出（每个分类一个文件）")
        export_options_layout.addWidget(self.export_classified_radio)
        
        export_layout.addLayout(export_options_layout)
        
        # 输出路径选择
        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel("输出路径:"))
        
        self.output_line_edit = QLineEdit()
        self.output_line_edit.setPlaceholderText("选择 GeoJSON 文件保存位置...")
        output_layout.addWidget(self.output_line_edit)
        
        self.browse_output_btn = QPushButton("浏览...")
        self.browse_output_btn.clicked.connect(self.browse_output_requested.emit)
        output_layout.addWidget(self.browse_output_btn)
        
        export_layout.addLayout(output_layout)
        
        # 导出按钮和进度条
        export_control_layout = QVBoxLayout()
        
        self.export_btn = QPushButton("导出 GeoJSON")
        self.export_btn.setMinimumHeight(40)
        self.export_btn.clicked.connect(self._on_export_clicked)
        self.export_btn.setEnabled(False)
        export_control_layout.addWidget(self.export_btn)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        export_control_layout.addWidget(self.progress_bar)
        
        export_layout.addLayout(export_control_layout)
        
        parent_layout.addWidget(export_group)
    
    def _on_field_changed(self):
        """字段改变时的处理"""
        self.classification_results_table.setRowCount(0)
    
    def _on_classify_clicked(self):
        """分类按钮点击处理"""
        field_name = self.classification_field_combo.currentText()
        if field_name:
            self.classification_requested.emit(field_name)
    
    def _on_export_clicked(self):
        """导出按钮点击处理"""
        output_path = self.output_line_edit.text().strip()
        if not output_path:
            QMessageBox.warning(self, "错误", "请选择输出位置！")
            return
        
        if self.export_all_radio.isChecked():
            self.export_all_requested.emit(output_path)
        else:
            self.export_classified_requested.emit(output_path)
    
    def update_available_fields(self, fields: List[str]):
        """更新可用字段列表
        
        Args:
            fields: 字段名列表
        """
        self.classification_field_combo.clear()
        self.classification_field_combo.addItems(fields)
        self.classify_btn.setEnabled(len(fields) > 0)
    
    def update_classification_results(self, results: List[Tuple[str, int]]):
        """更新分类结果显示
        
        Args:
            results: 分类结果 [(分类值, 数量), ...]
        """
        self.classification_results_table.setRowCount(len(results))
        for i, (value, count) in enumerate(results):
            self.classification_results_table.setItem(i, 0, QTableWidgetItem(str(value)))
            self.classification_results_table.setItem(i, 1, QTableWidgetItem(f"{count:,}"))
    
    def set_output_path(self, path: str):
        """设置输出路径
        
        Args:
            path: 输出路径
        """
        self.output_line_edit.setText(path)
    
    def get_output_path(self) -> str:
        """获取输出路径"""
        return self.output_line_edit.text().strip()
    
    def set_export_enabled(self, enabled: bool):
        """设置导出按钮状态
        
        Args:
            enabled: 是否启用
        """
        self.export_btn.setEnabled(enabled)
    
    def show_progress(self, show: bool):
        """显示/隐藏进度条
        
        Args:
            show: 是否显示
        """
        self.progress_bar.setVisible(show)
        if show:
            self.progress_bar.setRange(0, 0)  # 不确定进度
    
    def clear_all(self):
        """清空所有内容"""
        self.classification_field_combo.clear()
        self.classification_results_table.setRowCount(0)
        self.attributes_table.setRowCount(0)
        self.output_line_edit.clear()
        self.classify_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
    
    def _select_all_attributes(self):
        """全选所有属性"""
        for row in range(self.attributes_table.rowCount()):
            checkbox_item = self.attributes_table.item(row, 1)
            if checkbox_item and hasattr(checkbox_item, 'setCheckState'):
                checkbox_item.setCheckState(Qt.Checked)
    
    def _deselect_all_attributes(self):
        """取消全选所有属性"""
        for row in range(self.attributes_table.rowCount()):
            checkbox_item = self.attributes_table.item(row, 1)
            if checkbox_item and hasattr(checkbox_item, 'setCheckState'):
                checkbox_item.setCheckState(Qt.Unchecked)
    
    def get_selected_attributes(self) -> List[str]:
        """获取选中的属性列表
        
        Returns:
            选中的属性名列表
        """
        selected_attributes = []
        for row in range(self.attributes_table.rowCount()):
            checkbox_item = self.attributes_table.item(row, 1)
            if (checkbox_item and hasattr(checkbox_item, 'setCheckState') and 
                checkbox_item.checkState() == Qt.Checked):
                name_item = self.attributes_table.item(row, 0)
                if name_item:
                    selected_attributes.append(name_item.text())
        return selected_attributes
    
    def update_attributes_table(self, fields: List[str]):
        """更新属性选择表格
        
        Args:
            fields: 字段名列表
        """
        self.attributes_table.setRowCount(len(fields))
        for i, field in enumerate(fields):
            # 属性名
            name_item = QTableWidgetItem(field)
            name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
            self.attributes_table.setItem(i, 0, name_item)
            
            # 复选框
            checkbox_item = QTableWidgetItem()
            checkbox_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            checkbox_item.setCheckState(Qt.Checked)  # 默认全选
            self.attributes_table.setItem(i, 1, checkbox_item)
