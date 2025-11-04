import os
import zipfile
import rarfile
import py7zr
import tarfile
from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from utils.helpers import download_file, upload_file, cleanup_temp_files
from utils.progress import ProgressTracker
from utils.validators import validate_file_size
from config import Config

async def register_compression_handlers(app: Client, db):
    
    @app.on_callback_query(filters.regex(r"^compression_menu$"))
    async def compression_menu(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        user_data = await db.get_user(user_id)
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📦 Compress Files", callback_data="compress_files")],
            [InlineKeyboardButton("📤 Extract Archive", callback_data="extract_menu")],
            [InlineKeyboardButton("🔐 Password Protect", callback_data="password_protect")],
            [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
        ])
        
        text = "📦 **Compression Tools**\n\nChoose an action:"
        
        await callback_query.message.edit_text(text, reply_markup=keyboard)
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^compress_files$"))
    async def handle_compress_files(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached! Upgrade to premium.", show_alert=True)
            return
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("ZIP", callback_data="compress_zip"),
             InlineKeyboardButton("TAR", callback_data="compress_tar")],
            [InlineKeyboardButton("7Z (Premium)", callback_data="compress_7z"),
             InlineKeyboardButton("RAR (Premium)", callback_data="compress_rar")],
            [InlineKeyboardButton("📦 Back", callback_data="compression_menu")]
        ])
        
        await callback_query.message.edit_text(
            "📦 **Choose compression format:**\n\n"
            "Note: 7Z and RAR creation require premium.",
            reply_markup=keyboard
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^extract_menu$"))
    async def extract_menu(client, callback_query: CallbackQuery):
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("ZIP", callback_data="extract_zip"),
             InlineKeyboardButton("RAR", callback_data="extract_rar")],
            [InlineKeyboardButton("7Z", callback_data="extract_7z"),
             InlineKeyboardButton("TAR/GZ", callback_data="extract_tar")],
            [InlineKeyboardButton("📦 Back", callback_data="compression_menu")]
        ])
        
        await callback_query.message.edit_text(
            "📤 **Choose archive type to extract:**",
            reply_markup=keyboard
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^compress_"))
    async def handle_compress_format(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        format_type = callback_query.data.split('_')[1]
        user_data = await db.get_user(user_id)
        
        # Check premium requirements
        if format_type in ['rar', '7z'] and not user_data.get('is_premium'):
            await callback_query.answer("❌ This feature requires premium subscription!", show_alert=True)
            return
        
        await callback_query.message.edit_text(
            f"📦 **Compress to {format_type.upper()}**\n\n"
            "Please send me the file(s) you want to compress.\n"
            "You can send multiple files - I'll combine them into one archive."
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^extract_"))
    async def handle_extract_format(client, callback_query: CallbackQuery):
        format_type = callback_query.data.split('_')[1]
        
        await callback_query.message.edit_text(
            f"📤 **Extract {format_type.upper()} Archive**\n\n"
            "Please send me the archive file to extract."
        )
        await callback_query.answer()
    
    @app.on_message(filters.document & filters.private)
    async def handle_compression_requests(client, message: Message):
        if not message.document:
            return
        
        user_id = message.from_user.id
        file_name = message.document.file_name or "file"
        file_ext = file_name.lower().split('.')[-1]
        
        # Check if this is an archive file for extraction
        if file_ext in Config.SUPPORTED_ARCHIVES:
            await extract_archive(client, message, db, file_ext)
        # Note: Compression is handled through callback context
    
    async def compress_file(client: Client, message: Message, db, format_type: str):
        """Compress files into specified format"""
        user_id = message.from_user.id
        user_data = await db.get_user(user_id)
        
        try:
            progress_msg = await message.reply_text("📦 **Downloading file...**")
            
            # Download file
            file_path = await download_file(client, message, progress_msg)
            if not file_path:
                return
            
            # Create compressed archive
            output_name = f"compressed_{os.path.basename(file_path).split('.')[0]}.{format_type}"
            output_path = f"temp/{output_name}"
            
            await progress_msg.edit_text(f"📦 **Compressing to {format_type.upper()}...**")
            
            if format_type == 'zip':
                with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    zipf.write(file_path, os.path.basename(file_path))
            
            elif format_type == 'tar':
                with tarfile.open(output_path, 'w') as tar:
                    tar.add(file_path, arcname=os.path.basename(file_path))
            
            elif format_type == '7z' and user_data.get('is_premium'):
                with py7zr.SevenZipFile(output_path, 'w') as z:
                    z.write(file_path, os.path.basename(file_path))
            
            elif format_type == 'rar' and user_data.get('is_premium'):
                # Note: rarfile doesn't support creation, would need rar command line
                await progress_msg.edit_text("❌ RAR creation requires system RAR installation.")
                cleanup_temp_files([file_path])
                return
            
            # Update usage
            await db.update_usage(user_id, f"compress_{format_type}", file_name=file_path, file_size=os.path.getsize(file_path))
            
            # Upload compressed file
            await progress_msg.edit_text("📤 **Uploading compressed file...**")
            await upload_file(client, message, output_path, progress_msg, "compressed")
            
            # Cleanup
            cleanup_temp_files([file_path, output_path])
            
        except Exception as e:
            await message.reply_text(f"❌ **Compression failed:** {str(e)}")
            # Notify admin about error
            await notify_admin(client, f"Compression error for user {user_id}: {str(e)}")
    
    async def extract_archive(client: Client, message: Message, db, file_ext: str):
        """Extract various archive formats"""
        user_id = message.from_user.id
        
        try:
            progress_msg = await message.reply_text("📥 **Downloading archive...**")
            
            # Download archive
            file_path = await download_file(client, message, progress_msg)
            if not file_path:
                return
            
            file_name = message.document.file_name
            extract_dir = f"temp/extracted_{user_id}"
            os.makedirs(extract_dir, exist_ok=True)
            
            await progress_msg.edit_text("📤 **Extracting archive...**")
            
            # Extract based on file type
            extracted_files = []
            
            if file_ext == 'zip':
                with zipfile.ZipFile(file_path, 'r') as zipf:
                    zipf.extractall(extract_dir)
                    extracted_files = zipf.namelist()
            
            elif file_ext == 'rar':
                with rarfile.RarFile(file_path) as rarf:
                    rarf.extractall(extract_dir)
                    extracted_files = rarf.namelist()
            
            elif file_ext == '7z':
                with py7zr.SevenZipFile(file_path, mode='r') as z:
                    z.extractall(extract_dir)
                    extracted_files = z.getnames()
            
            elif file_ext in ['tar', 'gz']:
                with tarfile.open(file_path, 'r:*') as tar:
                    tar.extractall(extract_dir)
                    extracted_files = tar.getnames()
            
            # Update usage
            await db.update_usage(user_id, f"extract_{file_ext}", file_name=file_name, file_size=os.path.getsize(file_path))
            
            # Upload extracted files
            await progress_msg.edit_text("📤 **Uploading extracted files...**")
            
            actual_files = []
            for root, dirs, files in os.walk(extract_dir):
                for file in files:
                    actual_files.append(os.path.join(root, file))
            
            if len(actual_files) == 0:
                await progress_msg.edit_text("❌ No files found in archive.")
            elif len(actual_files) == 1:
                # Single file - send directly
                await upload_file(client, message, actual_files[0], progress_msg, "extracted")
            else:
                # Multiple files - send count and first few files
                await progress_msg.edit_text(f"✅ **Extracted {len(actual_files)} files**")
                for i, file_path in enumerate(actual_files[:5]):  # Limit to first 5 files
                    if i == 4 and len(actual_files) > 5:
                        await message.reply_text(f"📁 ... and {len(actual_files) - 5} more files")
                        break
                    await upload_file(client, message, file_path, None, "extracted")
            
            # Cleanup
            cleanup_temp_files([file_path, extract_dir])
            
        except Exception as e:
            await message.reply_text(f"❌ **Extraction failed:** {str(e)}")
            await notify_admin(client, f"Extraction error for user {user_id}: {str(e)}")

async def notify_admin(client: Client, message: str):
    """Notify admin about errors"""
    from config import Config
    if Config.ADMIN_ID:
        try:
            await client.send_message(Config.ADMIN_ID, f"🚨 **Bot Error:** {message}")
        except:
            pass