"""
GeoJSON导出器
"""
import json
from pathlib import Path
from typing import List, Dict, Any
import geopandas as gpd

from utils.data_utils import convert_unsupported_types


class GeoJSONExporter:
    """GeoJSON导出器"""
    
    @staticmethod
    def export_single_file(gdf: gpd.GeoDataFrame, output_path: str, selected_attributes: List[str] = None) -> bool:
        """导出到单个GeoJSON文件
        
        Args:
            gdf: 要导出的GeoDataFrame
            output_path: 输出路径
            selected_attributes: 要包含的属性列表，None表示包含所有属性
            
        Returns:
            是否导出成功
        """
        try:
            # 如果指定了属性，则只保留选中的属性
            if selected_attributes:
                # 确保几何列始终包含
                geometry_column = gdf.geometry.name
                columns_to_keep = [geometry_column] + [col for col in selected_attributes if col in gdf.columns]
                gdf_filtered = gdf[columns_to_keep]
            else:
                gdf_filtered = gdf
            
            # 处理不支持 JSON 序列化的数据类型
            gdf_processed = convert_unsupported_types(gdf_filtered)
            
            # 转换为 GeoJSON 格式
            geojson_data = gdf_processed.to_json()
            
            # 保存到文件
            with open(output_path, 'w', encoding='utf-8') as f:
                json_obj = json.loads(geojson_data)
                json.dump(json_obj, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"导出失败: {e}")
            return False
    
    @staticmethod
    def export_classified_files(
        classification_results: Dict[str, Dict],
        output_path: str,
        selected_attributes: List[str] = None
    ) -> List[str]:
        """按分类导出到多个GeoJSON文件
        
        Args:
            classification_results: 分类结果字典
            output_path: 基础输出路径
            selected_attributes: 要包含的属性列表，None表示包含所有属性
            
        Returns:
            成功导出的文件列表
        """
        if not classification_results:
            return []
        
        base_path = Path(output_path)
        parent_dir = base_path.parent
        base_name = base_path.stem
        
        exported_files = []
        
        try:
            for class_value, class_data in classification_results.items():
                # 为每个分类创建文件名
                safe_class_name = GeoJSONExporter._sanitize_filename(str(class_value))
                
                class_filename = f"{base_name}_{safe_class_name}.geojson"
                class_path = parent_dir / class_filename
                
                # 如果指定了属性，则只保留选中的属性
                if selected_attributes:
                    # 确保几何列始终包含
                    geometry_column = class_data['data'].geometry.name
                    columns_to_keep = [geometry_column] + [col for col in selected_attributes if col in class_data['data'].columns]
                    gdf_filtered = class_data['data'][columns_to_keep]
                else:
                    gdf_filtered = class_data['data']
                
                # 处理数据类型并导出
                gdf_processed = convert_unsupported_types(gdf_filtered)
                geojson_data = gdf_processed.to_json()
                
                with open(class_path, 'w', encoding='utf-8') as f:
                    json_obj = json.loads(geojson_data)
                    json.dump(json_obj, f, ensure_ascii=False, indent=2)
                
                exported_files.append(str(class_path))
                
        except Exception as e:
            print(f"分类导出失败: {e}")
        
        return exported_files
    
    @staticmethod
    def _sanitize_filename(filename: str) -> str:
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
