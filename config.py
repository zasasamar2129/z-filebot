import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Bot Configuration
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    API_ID = int(os.getenv("API_ID", 0))
    API_HASH = os.getenv("API_HASH")
    ADMIN_ID = int(os.getenv("ADMIN_ID", 0))
    
    # Database
    DB_URI = os.getenv("DB_URI", "sqlite:///file_bot.db")
    
    # File Size Limits (in bytes)
    FREE_MAX_SIZE = 500 * 1024 * 1024  # 500MB
    PREMIUM_MAX_SIZE = 5 * 1024 * 1024 * 1024  # 5GB
    
    # Rate Limits
    FREE_DAILY_LIMIT = 5
    PREMIUM_DAILY_LIMIT = float('inf')
    
    # Payment (Buy Me a Coffee)
    BMC_USERNAME = os.getenv("BMC_USERNAME", "")
    
    # Cloud Storage (Optional)
    GOOGLE_DRIVE_CREDENTIALS = os.getenv("GOOGLE_DRIVE_CREDENTIALS", "")
    DROPBOX_TOKEN = os.getenv("DROPBOX_TOKEN", "")
    
    # Temporary files cleanup
    TEMP_CLEANUP_INTERVAL = 3600  # 1 hour
    
    # Supported formats
    SUPPORTED_ARCHIVES = ['zip', 'rar', 'tar', 'gz']
    SUPPORTED_DOCUMENTS = ['pdf', 'docx', 'txt', 'pptx', 'xlsx', 'epub']
    SUPPORTED_IMAGES = ['jpg', 'jpeg', 'png', 'webp', 'bmp', 'gif']
    SUPPORTED_VIDEOS = ['mp4', 'avi', 'mov', 'mkv', 'webm']
    SUPPORTED_AUDIO = ['mp3', 'wav', 'flac', 'ogg', 'm4a']