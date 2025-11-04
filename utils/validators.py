import os
from config import Config

def validate_file_size(file_size: int, is_premium: bool = False) -> bool:
    """Validate file size against user limits"""
    max_size = Config.PREMIUM_MAX_SIZE if is_premium else Config.FREE_MAX_SIZE
    return file_size <= max_size

def validate_file_type(file_name: str, allowed_types: list) -> bool:
    """Validate file type"""
    if not file_name:
        return False
    
    file_ext = file_name.lower().split('.')[-1]
    return file_ext in allowed_types

def get_supported_formats(file_category: str) -> list:
    """Get supported formats for a file category"""
    format_map = {
        'archive': Config.SUPPORTED_ARCHIVES,
        'document': Config.SUPPORTED_DOCUMENTS,
        'image': Config.SUPPORTED_IMAGES,
        'video': Config.SUPPORTED_VIDEOS,
        'audio': Config.SUPPORTED_AUDIO
    }
    return format_map.get(file_category, [])

def can_use_feature(feature: str, is_premium: bool) -> bool:
    """Check if user can use a specific feature"""
    premium_features = ['rar_create', '7z_create', 'pdf_edit', 'high_quality']
    return is_premium or feature not in premium_features