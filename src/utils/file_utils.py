"""
文件处理工具函数
"""
import os
import math
from pathlib import Path
from typing import List, Tuple


def format_file_size(size_bytes: int) -> str:
    """格式化文件大小"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_names[i]}"


def validate_shapefile(file_path: str) -> Tuple[bool, List[str]]:
    """验证Shapefile的完整性
    
    Args:
        file_path: shapefile路径
        
    Returns:
        (是否有效, 缺失的文件列表)
    """
    if not file_path or not os.path.exists(file_path):
        return False, ["主文件不存在"]
    
    if not file_path.lower().endswith('.shp'):
        return False, ["不是有效的.shp文件"]
    
    shp_path = Path(file_path)
    required_files = ['.shx', '.dbf']
    missing_files = []
    
    for ext in required_files:
        if not shp_path.with_suffix(ext).exists():
            missing_files.append(ext)
    
    return len(missing_files) == 0, missing_files


def get_output_path(input_path: str, suffix: str = '.geojson') -> str:
    """根据输入路径生成输出路径"""
    input_path_obj = Path(input_path)
    return str(input_path_obj.with_suffix(suffix))
