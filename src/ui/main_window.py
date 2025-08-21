"""
主窗口组件
"""
from pathlib import Path
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGroupBox,
    QLabel, QLineEdit, QPushButton, QFileDialog, QMessageBox, QSplitter,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QCheckBox, QProgressBar
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from typing import List, Tuple

from ui.info_tabs import InfoTabs
from ui.classification_widget import ClassificationWidget
from core.shapefile_analyzer import ShapefileDataAnalyzer
from core.exporter import GeoJSONExporter
from utils.file_utils import validate_shapefile, get_output_path


class ShapefileAnalyzer(QMainWindow):
    """主应用程序窗口"""
    
    def __init__(self):
        super().__init__()
        self.data_analyzer = ShapefileDataAnalyzer()
        self.exporter = GeoJSONExporter()
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("Shapefile 解析与分析工具")
        self.setGeometry(100, 100, 1280, 720)
        
        # 创建中央窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 主要内容区域
        self._create_content_area(main_layout)
    
    def _create_title(self, parent_layout: QVBoxLayout):
        """创建标题 - 已删除，不再使用"""
        pass
    
    def _create_content_area(self, parent_layout: QVBoxLayout):
        """创建主要内容区域"""
        # 创建三栏布局
        content_splitter = QSplitter(Qt.Horizontal)
        parent_layout.addWidget(content_splitter)
        
        # 第一栏：文件加载（包含文件信息）
        self._create_file_info_column(content_splitter)
        
        # 第二栏：属性归类
        self._create_classification_column(content_splitter)
        
        # 第三栏：JSON导出（包含导出属性选择）
        self._create_export_column(content_splitter)
        
        # 设置分割器比例：文件信息、属性归类、JSON导出
        content_splitter.setSizes([200, 400, 200])
    
    def _create_file_info_column(self, parent_splitter: QSplitter):
        """创建文件信息栏"""
        file_info_group = QGroupBox("文件信息")
        file_info_layout = QVBoxLayout()
        file_info_group.setLayout(file_info_layout)
        
        # 文件加载区域
        file_selection_group = QGroupBox("文件加载")
        file_layout = QHBoxLayout()
        file_selection_group.setLayout(file_layout)
        
        # 输入文件选择
        file_layout.addWidget(QLabel("Shapefile:"))
        self.input_line_edit = QLineEdit()
        self.input_line_edit.setPlaceholderText("请选择要分析的 .shp 文件...")
        file_layout.addWidget(self.input_line_edit)
        
        self.browse_input_btn = QPushButton("浏览...")
        self.browse_input_btn.clicked.connect(self._browse_input_file)
        file_layout.addWidget(self.browse_input_btn)
        
        file_info_layout.addWidget(file_selection_group)
        
        # 文件信息显示
        self.info_tabs = InfoTabs()
        file_info_layout.addWidget(self.info_tabs)
        
        parent_splitter.addWidget(file_info_group)
    
    def _create_classification_column(self, parent_splitter: QSplitter):
        """创建属性归类栏"""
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
        
        # 归类结果显示
        self.classification_results_table = QTableWidget()
        self.classification_results_table.setColumnCount(2)
        self.classification_results_table.setHorizontalHeaderLabels(["分类值", "要素数量"])
        self.classification_results_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.classification_results_table.setAlternatingRowColors(True)
        classification_layout.addWidget(self.classification_results_table)
        
        parent_splitter.addWidget(classification_group)
    
    def _create_export_column(self, parent_splitter: QSplitter):
        """创建JSON导出栏"""
        export_group = QGroupBox("JSON导出")
        export_layout = QVBoxLayout()
        export_group.setLayout(export_layout)
        
        # 导出属性选择区域
        attributes_group = QGroupBox("导出属性选择")
        attributes_layout = QVBoxLayout()
        attributes_group.setLayout(attributes_layout)
        
        # 属性选择表格
        self.attributes_table = QTableWidget()
        self.attributes_table.setColumnCount(2)
        self.attributes_table.setHorizontalHeaderLabels(["属性名", "包含"])
        self.attributes_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.attributes_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.attributes_table.setAlternatingRowColors(True)
        self.attributes_table.setMinimumHeight(200)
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
        export_layout.addWidget(attributes_group)
        
        # 导出设置区域
        export_settings_group = QGroupBox("导出设置")
        export_settings_layout = QVBoxLayout()
        export_settings_group.setLayout(export_settings_layout)
        
        # 导出选项
        export_options_layout = QVBoxLayout()
        
        self.export_all_radio = QCheckBox("导出全部数据")
        self.export_all_radio.setChecked(True)
        self.export_all_radio.toggled.connect(self._on_export_option_changed)
        export_options_layout.addWidget(self.export_all_radio)
        
        # 按分类导出选项
        classified_export_layout = QHBoxLayout()
        self.export_classified_radio = QCheckBox("按")
        self.export_classified_radio.toggled.connect(self._on_export_option_changed)
        classified_export_layout.addWidget(self.export_classified_radio)
        
        self.classification_export_combo = QComboBox()
        self.classification_export_combo.setEnabled(False)
        classified_export_layout.addWidget(self.classification_export_combo)
        
        classified_export_layout.addWidget(QLabel("属性分类导出"))
        export_options_layout.addLayout(classified_export_layout)
        
        export_settings_layout.addLayout(export_options_layout)
        
        # 输出目录选择
        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel("输出目录:"))
        
        self.output_line_edit = QLineEdit()
        self.output_line_edit.setPlaceholderText("选择输出目录...")
        output_layout.addWidget(self.output_line_edit)
        
        self.browse_output_btn = QPushButton("浏览...")
        self.browse_output_btn.clicked.connect(self._browse_output_file)
        output_layout.addWidget(self.browse_output_btn)
        
        export_settings_layout.addLayout(output_layout)
        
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
        
        export_settings_layout.addLayout(export_control_layout)
        
        export_layout.addWidget(export_settings_group)
        
        # 清空按钮
        self.clear_btn = QPushButton("清空所有数据")
        self.clear_btn.clicked.connect(self._clear_all_data)
        export_layout.addWidget(self.clear_btn)
        
        parent_splitter.addWidget(export_group)
    
    def _connect_classification_signals(self):
        """连接分类组件的信号"""
        # 不再需要连接ClassificationWidget的信号，因为现在直接在主窗口中处理
        pass
    
    def _on_field_changed(self):
        """字段改变时的处理"""
        self.classification_results_table.setRowCount(0)
    
    def _on_classify_clicked(self):
        """分类按钮点击处理"""
        field_name = self.classification_field_combo.currentText()
        if field_name:
            self._perform_classification(field_name)
        else:
            QMessageBox.warning(self, "错误", "请选择一个归类属性！")
    
    def _on_export_option_changed(self):
        """导出选项变化处理"""
        # 实现单选框互斥逻辑
        if self.sender() == self.export_all_radio and self.export_all_radio.isChecked():
            self.export_classified_radio.setChecked(False)
            self.classification_export_combo.setEnabled(False)
        elif self.sender() == self.export_classified_radio and self.export_classified_radio.isChecked():
            self.export_all_radio.setChecked(False)
            self.classification_export_combo.setEnabled(True)
        elif self.sender() == self.export_all_radio and not self.export_all_radio.isChecked():
            # 如果取消选择导出全部数据，但分类导出也没选中，则重新选中导出全部数据
            if not self.export_classified_radio.isChecked():
                self.export_all_radio.setChecked(True)
        elif self.sender() == self.export_classified_radio and not self.export_classified_radio.isChecked():
            # 如果取消选择分类导出，但导出全部数据也没选中，则重新选中导出全部数据
            if not self.export_all_radio.isChecked():
                self.export_all_radio.setChecked(True)
                
        # 更新下拉框状态
        self.classification_export_combo.setEnabled(self.export_classified_radio.isChecked())
    
    def _get_output_file_path(self, output_dir: str, classification_value: str = None) -> str:
        """获取输出文件路径
        
        Args:
            output_dir: 输出目录
            classification_value: 分类值，None表示导出全部数据
            
        Returns:
            完整的输出文件路径
        """
        if classification_value is None:
            # 导出全部数据，使用原始文件名
            if hasattr(self, 'input_line_edit') and self.input_line_edit.text().strip():
                input_file = Path(self.input_line_edit.text().strip())
                base_name = input_file.stem
                return str(Path(output_dir) / f"{base_name}.geojson")
            else:
                return str(Path(output_dir) / "exported_data.geojson")
        else:
            # 按分类导出，使用分类值作为文件名
            safe_class_name = self._sanitize_filename(str(classification_value))
            return str(Path(output_dir) / f"{safe_class_name}.geojson")
    
    def _sanitize_filename(self, filename: str) -> str:
        """清理文件名，移除不安全字符
        
        Args:
            filename: 原始文件名
            
        Returns:
            清理后的文件名
        """
        safe_name = "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_')).rstrip()
        if not safe_name:
            safe_name = "unknown"
        return safe_name
    
    def _on_export_clicked(self):
        """导出按钮点击处理"""
        output_dir = self.output_line_edit.text().strip()
        if not output_dir:
            QMessageBox.warning(self, "错误", "请选择输出目录！")
            return
        
        if self.export_all_radio.isChecked():
            # 导出全部数据，使用原始文件名
            output_path = self._get_output_file_path(output_dir, None)
            self._export_all_data(output_path)
        else:
            # 按分类导出
            selected_field = self.classification_export_combo.currentText()
            if not selected_field:
                QMessageBox.warning(self, "错误", "请选择分类属性！")
                return
            self._export_classified_data(output_dir, selected_field)
    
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
    
    def _browse_input_file(self):
        """浏览输入文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择 Shapefile",
            "",
            "Shapefile (*.shp);;所有文件 (*.*)"
        )
        
        if file_path:
            # 验证文件
            is_valid, missing_files = validate_shapefile(file_path)
            if not is_valid:
                QMessageBox.warning(
                    self,
                    "文件错误",
                    f"Shapefile 无效或不完整:\n{', '.join(missing_files)}"
                )
                return
            
            self.input_line_edit.setText(file_path)
            
            # 自动设置输出目录
            if not self.output_line_edit.text().strip():
                input_file = Path(file_path)
                output_dir = str(input_file.parent)  # 使用输入文件的父目录
                self.output_line_edit.setText(output_dir)
            
            # 自动解析文件
            self._analyze_shapefile(file_path)
    
    def _browse_output_file(self):
        """浏览输出目录"""
        dir_path = QFileDialog.getExistingDirectory(
            self,
            "选择输出目录",
            ""
        )
        
        if dir_path:
            self.output_line_edit.setText(dir_path)
    
    def _analyze_shapefile(self, file_path: str):
        """分析Shapefile"""
        try:
            # 加载数据
            if not self.data_analyzer.load_shapefile(file_path):
                QMessageBox.critical(self, "错误", "无法加载Shapefile文件！")
                return
            
            # 更新信息显示
            self.info_tabs.update_basic_info(self.data_analyzer.get_basic_info())
            self.info_tabs.update_fields_info(self.data_analyzer.get_fields_info())
            self.info_tabs.update_geometry_info(self.data_analyzer.get_geometry_info())
            
            # 更新可用字段
            fields = self.data_analyzer.get_available_fields()
            self.classification_field_combo.clear()
            self.classification_field_combo.addItems(fields)
            self.classify_btn.setEnabled(len(fields) > 0)
            
            # 更新分类导出下拉框
            self.classification_export_combo.clear()
            self.classification_export_combo.addItems(fields)
            
            self.update_attributes_table(fields)
            
            # 启用导出功能
            self.export_btn.setEnabled(True)
            
        except Exception as e:
            QMessageBox.critical(self, "分析错误", f"分析文件时发生错误:\n{str(e)}")
    
    def _perform_classification(self, field_name: str):
        """执行分类"""
        try:
            if self.data_analyzer.classify_by_field(field_name):
                results = self.data_analyzer.get_classification_results()
                self.update_classification_results(results)
            else:
                QMessageBox.warning(self, "分类错误", f"无法按字段 '{field_name}' 进行分类")
        except Exception as e:
            QMessageBox.critical(self, "分类错误", f"分类时发生错误:\n{str(e)}")
    
    def update_classification_results(self, results: List[Tuple[str, int]]):
        """更新分类结果显示
        
        Args:
            results: 分类结果 [(分类值, 数量), ...]
        """
        self.classification_results_table.setRowCount(len(results))
        for i, (value, count) in enumerate(results):
            self.classification_results_table.setItem(i, 0, QTableWidgetItem(str(value)))
            self.classification_results_table.setItem(i, 1, QTableWidgetItem(f"{count:,}"))
    
    def _export_all_data(self, output_path: str):
        """导出全部数据"""
        try:
            self.show_progress(True)
            self.export_btn.setEnabled(False)
            
            gdf = self.data_analyzer.get_all_data()
            if gdf is None:
                QMessageBox.warning(self, "错误", "没有可导出的数据！")
                return
            
            # 获取选中的属性
            selected_attributes = self.get_selected_attributes()
            
            if self.exporter.export_single_file(gdf, output_path, selected_attributes):
                QMessageBox.information(
                    self, 
                    "成功", 
                    f"成功导出 {len(gdf)} 个要素到:\n{output_path}"
                )
            else:
                QMessageBox.critical(self, "导出错误", "导出失败！")
                
        except Exception as e:
            QMessageBox.critical(self, "导出错误", f"导出时发生错误:\n{str(e)}")
        finally:
            self.show_progress(False)
            self.export_btn.setEnabled(True)
    
    def _export_classified_data(self, output_dir: str, classification_field: str):
        """按指定属性分类导出数据"""
        try:
            self.show_progress(True)
            self.export_btn.setEnabled(False)
            
            # 按指定字段重新分类
            if not self.data_analyzer.classify_by_field(classification_field):
                QMessageBox.warning(self, "分类错误", f"无法按字段 '{classification_field}' 进行分类")
                return
            
            # 获取分类结果
            classification_results = self.data_analyzer.get_classification_results()
            if not classification_results:
                QMessageBox.warning(self, "错误", "分类结果为空！")
                return
            
            # 获取选中的属性
            selected_attributes = self.get_selected_attributes()
            
            exported_files = []
            for class_value, count in classification_results:
                # 获取该分类的数据
                class_data = self.data_analyzer.get_classified_data(class_value)
                if class_data is None:
                    QMessageBox.warning(self, "导出警告", f"无法获取分类 '{class_value}' 的数据")
                    continue
                
                # 为每个分类创建文件名
                output_path = self._get_output_file_path(output_dir, class_value)
                
                # 导出单个分类文件
                if self.exporter.export_single_file(class_data, output_path, selected_attributes):
                    exported_files.append(output_path)
                else:
                    QMessageBox.warning(self, "导出警告", f"分类 '{class_value}' 导出失败")
            
            if exported_files:
                files_list = "\n".join(exported_files)
                QMessageBox.information(
                    self,
                    "成功",
                    f"按 '{classification_field}' 属性分类导出完成，共生成 {len(exported_files)} 个文件:\n{files_list}"
                )
            else:
                QMessageBox.critical(self, "导出错误", "分类导出失败！")
                
        except Exception as e:
            QMessageBox.critical(self, "导出错误", f"导出时发生错误:\n{str(e)}")
        finally:
            self.show_progress(False)
            self.export_btn.setEnabled(True)
    
    def show_progress(self, show: bool):
        """显示/隐藏进度条
        
        Args:
            show: 是否显示
        """
        self.progress_bar.setVisible(show)
        if show:
            self.progress_bar.setRange(0, 0)  # 不确定进度
    
    def _clear_all_data(self):
        """清空所有数据"""
        self.input_line_edit.clear()
        self.info_tabs.clear_all()
        self.classification_field_combo.clear()
        self.classification_results_table.setRowCount(0)
        self.attributes_table.setRowCount(0)
        self.output_line_edit.clear()
        self.classification_export_combo.clear()
        self.classify_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
        self.data_analyzer = ShapefileDataAnalyzer()  # 重新初始化
