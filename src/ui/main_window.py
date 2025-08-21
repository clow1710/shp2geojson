"""
主窗口组件
"""
from pathlib import Path
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGroupBox,
    QLabel, QLineEdit, QPushButton, QFileDialog, QMessageBox, QSplitter
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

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
        self.setGeometry(100, 100, 1400, 900)
        
        # 创建中央窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 标题
        self._create_title(main_layout)
        
        # 文件选择区域
        self._create_file_selection(main_layout)
        
        # 主要内容区域
        self._create_content_area(main_layout)
    
    def _create_title(self, parent_layout: QVBoxLayout):
        """创建标题"""
        title_label = QLabel("Shapefile 解析与分析工具")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        parent_layout.addWidget(title_label)
    
    def _create_file_selection(self, parent_layout: QVBoxLayout):
        """创建文件选择区域"""
        file_group = QGroupBox("文件加载")
        file_layout = QHBoxLayout()
        file_group.setLayout(file_layout)
        
        # 输入文件选择
        file_layout.addWidget(QLabel("Shapefile:"))
        self.input_line_edit = QLineEdit()
        self.input_line_edit.setPlaceholderText("请选择要分析的 .shp 文件...")
        file_layout.addWidget(self.input_line_edit)
        
        self.browse_input_btn = QPushButton("浏览...")
        self.browse_input_btn.clicked.connect(self._browse_input_file)
        file_layout.addWidget(self.browse_input_btn)
        
        parent_layout.addWidget(file_group)
    
    def _create_content_area(self, parent_layout: QVBoxLayout):
        """创建主要内容区域"""
        # 创建水平分割器
        content_splitter = QSplitter(Qt.Horizontal)
        parent_layout.addWidget(content_splitter)
        
        # 左侧：文件信息显示区域
        info_group = QGroupBox("文件信息")
        info_layout = QVBoxLayout()
        info_group.setLayout(info_layout)
        
        self.info_tabs = InfoTabs()
        info_layout.addWidget(self.info_tabs)
        
        content_splitter.addWidget(info_group)
        
        # 右侧：分类和导出区域
        self.classification_widget = ClassificationWidget()
        self._connect_classification_signals()
        
        content_splitter.addWidget(self.classification_widget)
        
        # 设置分割器比例
        content_splitter.setSizes([700, 600])
    
    def _connect_classification_signals(self):
        """连接分类组件的信号"""
        self.classification_widget.classification_requested.connect(self._perform_classification)
        self.classification_widget.export_all_requested.connect(self._export_all_data)
        self.classification_widget.export_classified_requested.connect(self._export_classified_data)
        self.classification_widget.browse_output_requested.connect(self._browse_output_file)
        self.classification_widget.clear_btn.clicked.connect(self._clear_all_data)
    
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
            
            # 自动设置输出文件名
            if not self.classification_widget.get_output_path():
                output_path = get_output_path(file_path)
                self.classification_widget.set_output_path(output_path)
            
            # 自动解析文件
            self._analyze_shapefile(file_path)
    
    def _browse_output_file(self):
        """浏览输出文件"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存 GeoJSON 文件",
            "",
            "GeoJSON (*.geojson);;JSON (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            self.classification_widget.set_output_path(file_path)
    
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
            self.classification_widget.update_available_fields(fields)
            
            # 启用导出功能
            self.classification_widget.set_export_enabled(True)
            
        except Exception as e:
            QMessageBox.critical(self, "分析错误", f"分析文件时发生错误:\n{str(e)}")
    
    def _perform_classification(self, field_name: str):
        """执行分类"""
        try:
            if self.data_analyzer.classify_by_field(field_name):
                results = self.data_analyzer.get_classification_results()
                self.classification_widget.update_classification_results(results)
            else:
                QMessageBox.warning(self, "分类错误", f"无法按字段 '{field_name}' 进行分类")
        except Exception as e:
            QMessageBox.critical(self, "分类错误", f"分类时发生错误:\n{str(e)}")
    
    def _export_all_data(self, output_path: str):
        """导出全部数据"""
        try:
            self.classification_widget.show_progress(True)
            self.classification_widget.set_export_enabled(False)
            
            gdf = self.data_analyzer.get_all_data()
            if gdf is None:
                QMessageBox.warning(self, "错误", "没有可导出的数据！")
                return
            
            if self.exporter.export_single_file(gdf, output_path):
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
            self.classification_widget.show_progress(False)
            self.classification_widget.set_export_enabled(True)
    
    def _export_classified_data(self, output_path: str):
        """导出分类数据"""
        try:
            self.classification_widget.show_progress(True)
            self.classification_widget.set_export_enabled(False)
            
            if not self.data_analyzer.classification_results:
                QMessageBox.warning(self, "错误", "请先执行属性归类！")
                return
            
            exported_files = self.exporter.export_classified_files(
                self.data_analyzer.classification_results,
                output_path
            )
            
            if exported_files:
                files_list = "\n".join(exported_files)
                QMessageBox.information(
                    self,
                    "成功",
                    f"按分类导出完成，共生成 {len(exported_files)} 个文件:\n{files_list}"
                )
            else:
                QMessageBox.critical(self, "导出错误", "分类导出失败！")
                
        except Exception as e:
            QMessageBox.critical(self, "导出错误", f"导出时发生错误:\n{str(e)}")
        finally:
            self.classification_widget.show_progress(False)
            self.classification_widget.set_export_enabled(True)
    
    def _clear_all_data(self):
        """清空所有数据"""
        self.input_line_edit.clear()
        self.info_tabs.clear_all()
        self.classification_widget.clear_all()
        self.data_analyzer = ShapefileDataAnalyzer()  # 重新初始化
