"""
Shapefile数据分析器
"""
import os
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional
import geopandas as gpd
import pandas as pd

from utils.file_utils import format_file_size
from utils.data_utils import calculate_geometry_stats


class ShapefileDataAnalyzer:
    """Shapefile数据分析器"""
    
    def __init__(self):
        self.gdf: Optional[gpd.GeoDataFrame] = None
        self.file_path: Optional[str] = None
        self.classification_results: Dict[str, Dict] = {}
    
    def load_shapefile(self, file_path: str) -> bool:
        """加载Shapefile
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否加载成功
        """
        try:
            self.gdf = gpd.read_file(file_path)
            self.file_path = file_path
            self.classification_results = {}
            return True
        except Exception as e:
            print(f"加载文件失败: {e}")
            return False
    
    def get_basic_info(self) -> List[Tuple[str, str]]:
        """获取基本信息
        
        Returns:
            基本信息列表 [(键, 值), ...]
        """
        if self.gdf is None or self.file_path is None:
            return []
        
        file_path_obj = Path(self.file_path)
        file_size = file_path_obj.stat().st_size
        
        # 获取坐标参考系统信息
        crs_info = str(self.gdf.crs) if self.gdf.crs else "未定义"
        
        # 计算边界框
        bounds = self.gdf.total_bounds
        
        basic_info = [
            ("文件名", file_path_obj.name),
            ("文件路径", str(file_path_obj.parent)),
            ("文件大小", format_file_size(file_size)),
            ("要素数量", f"{len(self.gdf):,}"),
            ("字段数量", f"{len(self.gdf.columns) - 1}"),  # 减去geometry列
            ("坐标参考系统", crs_info),
            ("边界框 (最小X)", f"{bounds[0]:.6f}"),
            ("边界框 (最小Y)", f"{bounds[1]:.6f}"),
            ("边界框 (最大X)", f"{bounds[2]:.6f}"),
            ("边界框 (最大Y)", f"{bounds[3]:.6f}"),
            ("几何类型", str(self.gdf.geometry.geom_type.iloc[0]) if len(self.gdf) > 0 else "无"),
        ]
        
        return basic_info
    
    def get_fields_info(self) -> List[Tuple[str, str, str]]:
        """获取字段信息
        
        Returns:
            字段信息列表 [(字段名, 数据类型, 示例值), ...]
        """
        if self.gdf is None:
            return []
        
        fields_info = []
        
        for column in self.gdf.columns:
            if column == 'geometry':
                continue
                
            dtype = str(self.gdf[column].dtype)
            
            # 获取示例值（非空值）
            non_null_values = self.gdf[column].dropna()
            if len(non_null_values) > 0:
                sample_value = str(non_null_values.iloc[0])
                # 限制示例值长度
                if len(sample_value) > 50:
                    sample_value = sample_value[:47] + "..."
            else:
                sample_value = "无数据"
            
            fields_info.append((column, dtype, sample_value))
        
        return fields_info
    
    def get_geometry_info(self) -> List[Tuple[str, str]]:
        """获取几何信息
        
        Returns:
            几何信息列表 [(属性, 值), ...]
        """
        if self.gdf is None:
            return [("状态", "无数据")]
        
        stats = calculate_geometry_stats(self.gdf)
        return list(stats.items())
    
    def get_available_fields(self) -> List[str]:
        """获取可用于分类的字段列表
        
        Returns:
            字段名列表
        """
        if self.gdf is None:
            return []
        
        return [col for col in self.gdf.columns if col != 'geometry']
    
    def classify_by_field(self, field_name: str) -> bool:
        """按字段进行分类
        
        Args:
            field_name: 字段名
            
        Returns:
            是否分类成功
        """
        if self.gdf is None or field_name not in self.gdf.columns:
            return False
        
        try:
            # 按选择的字段进行分组统计
            value_counts = self.gdf[field_name].value_counts()
            
            # 存储分类结果
            self.classification_results = {}
            for value, count in value_counts.items():
                self.classification_results[str(value)] = {
                    'count': count,
                    'data': self.gdf[self.gdf[field_name] == value]
                }
            
            return True
        except Exception as e:
            print(f"分类失败: {e}")
            return False
    
    def get_classification_results(self) -> List[Tuple[str, int]]:
        """获取分类结果
        
        Returns:
            分类结果列表 [(分类值, 数量), ...]
        """
        return [(value, data['count']) for value, data in self.classification_results.items()]
    
    def get_classified_data(self, class_value: str) -> Optional[gpd.GeoDataFrame]:
        """获取指定分类的数据
        
        Args:
            class_value: 分类值
            
        Returns:
            该分类的GeoDataFrame，如果不存在则返回None
        """
        if class_value in self.classification_results:
            return self.classification_results[class_value]['data']
        return None
    
    def get_all_data(self) -> Optional[gpd.GeoDataFrame]:
        """获取所有数据
        
        Returns:
            完整的GeoDataFrame
        """
        return self.gdf
