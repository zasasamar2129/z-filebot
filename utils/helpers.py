import os
import asyncio
import aiofiles
from typing import Optional
from pyrogram import Client
from pyrogram.types import Message
import shutil
from config import Config

async def download_file(client: Client, message: Message, progress_msg: Message = None) -> Optional[str]:
    """Download file from Telegram with progress tracking"""
    try:
        if progress_msg:
            await progress_msg.edit_text("📥 **Downloading file...**")
        
        # Create temp directory
        os.makedirs("temp", exist_ok=True)
        
        # Determine file information
        if message.document:
            file_id = message.document.file_id
            file_name = message.document.file_name or "file"
            file_size = message.document.file_size
        elif message.video:
            file_id = message.video.file_id
            file_name = "video.mp4"
            file_size = message.video.file_size
        elif message.audio:
            file_id = message.audio.file_id
            file_name = message.audio.file_name or "audio.mp3"
            file_size = message.audio.file_size
        elif message.photo:
            file_id = message.photo.file_id
            file_name = "photo.jpg"
            file_size = message.photo.file_size
        else:
            return None
        
        # Generate unique file path
        file_path = f"temp/{message.from_user.id}_{file_name}"
        
        # Download file
        if progress_msg:
            from utils.progress import ProgressTracker
            progress_tracker = ProgressTracker(progress_msg, "Downloading")
            
            async def progress_callback(current, total):
                await progress_tracker.update(current, total)
            
            file = await client.download_media(
                message,
                file_name=file_path,
                progress=progress_callback,
                progress_args=(progress_tracker,)
            )
        else:
            file = await client.download_media(message, file_name=file_path)
        
        return file_path if file else None
        
    except Exception as e:
        if progress_msg:
            await progress_msg.edit_text(f"❌ **Download failed:** {str(e)}")
        return None

async def upload_file(client: Client, message: Message, file_path: str, progress_msg: Message = None, operation: str = "processed") -> bool:
    """Upload file to Telegram with progress tracking"""
    try:
        if progress_msg:
            await progress_msg.edit_text("📤 **Uploading file...**")
        
        file_name = os.path.basename(file_path)
        caption = f"✅ **{operation.title()} File:** `{file_name}`"
        
        if progress_msg:
            from utils.progress import ProgressTracker
            progress_tracker = ProgressTracker(progress_msg, "Uploading")
            
            async def progress_callback(current, total):
                await progress_tracker.update(current, total)
            
            await client.send_document(
                chat_id=message.chat.id,
                document=file_path,
                caption=caption,
                progress=progress_callback,
                progress_args=(progress_tracker,)
            )
        else:
            await client.send_document(
                chat_id=message.chat.id,
                document=file_path,
                caption=caption
            )
        
        return True
        
    except Exception as e:
        if progress_msg:
            await progress_msg.edit_text(f"❌ **Upload failed:** {str(e)}")
        return False

def cleanup_temp_files(file_paths):
    """Clean up temporary files"""
    for path in file_paths if isinstance(file_paths, list) else [file_paths]:
        try:
            if os.path.isfile(path):
                os.remove(path)
            elif os.path.isdir(path):
                shutil.rmtree(path)
        except Exception as e:
            print(f"Error cleaning up {path}: {e}")

async def is_user_premium(user_id: int, db) -> bool:
    """Check if user has premium access"""
    user_data = await db.get_user(user_id)
    return user_data and user_data.get('is_premium', False)

async def check_file_size_limit(file_size: int, user_id: int, db) -> bool:
    """Check if file size is within user's limit"""
    user_data = await db.get_user(user_id)
    max_size = Config.PREMIUM_MAX_SIZE if user_data and user_data.get('is_premium') else Config.FREE_MAX_SIZE
    return file_size <= max_size

def format_user_info(user_data: dict) -> str:
    """Format user information for display"""
    if not user_data:
        return "User not found"
    
    premium_status = "✅ Premium" if user_data.get('is_premium') else "❌ Free"
    usage_info = f"Daily: {user_data.get('daily_usage', 0)} | Total: {user_data.get('total_tasks', 0)}"
    
    if user_data.get('premium_expiry'):
        from datetime import datetime
        expiry = user_data['premium_expiry']
        if isinstance(expiry, str):
            expiry = datetime.fromisoformat(expiry)
        premium_status += f" (expires: {expiry.strftime('%Y-%m-%d')})"
    
    return f"👤 User: {user_data.get('username', 'N/A')}\n💎 Status: {premium_status}\n📊 Usage: {usage_info}"