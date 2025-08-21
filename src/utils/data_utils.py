"""
数据处理工具函数
"""
import pandas as pd
import numpy as np
import geopandas as gpd


def convert_unsupported_types(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """转换不支持 JSON 序列化的数据类型
    
    Args:
        gdf: 输入的GeoDataFrame
        
    Returns:
        处理后的GeoDataFrame
    """
    gdf_copy = gdf.copy()
    
    for column in gdf_copy.columns:
        if column == 'geometry':  # 跳过几何列
            continue
            
        # 处理时间戳类型
        if pd.api.types.is_datetime64_any_dtype(gdf_copy[column]):
            # 转换为 ISO 格式字符串
            gdf_copy[column] = gdf_copy[column].dt.strftime('%Y-%m-%d %H:%M:%S')
            # 处理 NaT (Not a Time) 值
            gdf_copy[column] = gdf_copy[column].fillna('')
        
        # 处理 numpy 数据类型
        elif hasattr(gdf_copy[column].dtype, 'type'):
            if issubclass(gdf_copy[column].dtype.type, np.integer):
                # 转换为标准 Python int，处理 NaN
                gdf_copy[column] = gdf_copy[column].astype('Int64')  # 支持 NA 的整数类型
            elif issubclass(gdf_copy[column].dtype.type, np.floating):
                # 转换为标准 Python float
                gdf_copy[column] = gdf_copy[column].astype(float)
            elif issubclass(gdf_copy[column].dtype.type, np.bool_):
                # 转换为标准 Python bool
                gdf_copy[column] = gdf_copy[column].astype('boolean')  # 支持 NA 的布尔类型
        
        # 处理其他对象类型
        if gdf_copy[column].dtype == 'object':
            # 尝试转换为字符串，处理 None 值
            gdf_copy[column] = gdf_copy[column].astype(str).replace('None', '')
            gdf_copy[column] = gdf_copy[column].replace('nan', '')
            gdf_copy[column] = gdf_copy[column].replace('<NA>', '')
    
    return gdf_copy


def calculate_geometry_stats(gdf: gpd.GeoDataFrame) -> dict:
    """计算几何统计信息
    
    Args:
        gdf: GeoDataFrame
        
    Returns:
        包含统计信息的字典
    """
    if len(gdf) == 0:
        return {'status': '无几何数据'}
    
    stats = {}
    
    # 统计几何类型
    geom_types = gdf.geometry.geom_type.value_counts()
    for geom_type, count in geom_types.items():
        stats[f"{geom_type} 数量"] = f"{count:,}"
    
    # 计算面积（如果是面要素）
    if gdf.geometry.geom_type.iloc[0] in ['Polygon', 'MultiPolygon']:
        if gdf.crs and gdf.crs.is_geographic:
            try:
                gdf_projected = gdf.to_crs('EPSG:3857')  # Web Mercator
                total_area = gdf_projected.geometry.area.sum()
            except:
                total_area = gdf.geometry.area.sum()
        else:
            total_area = gdf.geometry.area.sum()
        
        if total_area > 0:
            stats["总面积"] = f"{total_area:,.2f} 平方单位"
    
    # 计算长度（如果是线要素）
    if gdf.geometry.geom_type.iloc[0] in ['LineString', 'MultiLineString']:
        if gdf.crs and gdf.crs.is_geographic:
            try:
                gdf_projected = gdf.to_crs('EPSG:3857')
                total_length = gdf_projected.geometry.length.sum()
            except:
                total_length = gdf.geometry.length.sum()
        else:
            total_length = gdf.geometry.length.sum()
        
        if total_length > 0:
            stats["总长度"] = f"{total_length:,.2f} 单位"
    
    # 有效几何检查
    invalid_geoms = gdf.geometry.isna().sum() + (~gdf.geometry.is_valid).sum()
    stats["无效几何"] = f"{invalid_geoms}"
    
    # 空几何检查
    empty_geoms = gdf.geometry.is_empty.sum()
    stats["空几何"] = f"{empty_geoms}"
    
    return stats
