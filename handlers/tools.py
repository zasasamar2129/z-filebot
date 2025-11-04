import os
from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from utils.helpers import download_file, upload_file, cleanup_temp_files
from utils.file_utils import get_file_hash, format_file_size

async def register_tools_handlers(app: Client, db):
    
    @app.on_callback_query(filters.regex(r"^tools_menu$"))
    async def tools_menu(client, callback_query: CallbackQuery):
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📝 Rename File", callback_data="rename_file")],
            [InlineKeyboardButton("🔐 Add Password", callback_data="add_password")],
            [InlineKeyboardButton("🔍 File Hash", callback_data="file_hash")],
            [InlineKeyboardButton("📁 Split File", callback_data="split_file")],
            [InlineKeyboardButton("📁 Merge Files", callback_data="merge_files")],
            [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
        ])
        
        await callback_query.message.edit_text(
            "⚙️ **File Tools**\n\n"
            "Choose a file operation:",
            reply_markup=keyboard
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^rename_file$"))
    async def handle_rename_file(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached! Upgrade to premium.", show_alert=True)
            return
        
        await callback_query.message.edit_text(
            "📝 **Rename File**\n\n"
            "Send me a file, then I'll ask for the new name."
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^add_password$"))
    async def handle_add_password(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        user_data = await db.get_user(user_id)
        
        if not user_data.get('is_premium'):
            await callback_query.answer("❌ Password protection requires premium!", show_alert=True)
            return
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached!", show_alert=True)
            return
        
        await callback_query.message.edit_text(
            "🔐 **Add Password Protection**\n\n"
            "Send me a file to protect with password.\n"
            "After sending, I'll ask for the password."
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^file_hash$"))
    async def handle_file_hash(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached! Upgrade to premium.", show_alert=True)
            return
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("MD5", callback_data="hash_md5"),
             InlineKeyboardButton("SHA1", callback_data="hash_sha1")],
            [InlineKeyboardButton("SHA256", callback_data="hash_sha256"),
             InlineKeyboardButton("All Hashes", callback_data="hash_all")],
            [InlineKeyboardButton("📦 Back", callback_data="tools_menu")]
        ])
        
        await callback_query.message.edit_text(
            "🔍 **File Hash Calculator**\n\n"
            "Choose hash algorithm:",
            reply_markup=keyboard
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^split_file$"))
    async def handle_split_file(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        user_data = await db.get_user(user_id)
        
        if not user_data.get('is_premium'):
            await callback_query.answer("❌ File splitting requires premium!", show_alert=True)
            return
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached!", show_alert=True)
            return
        
        await callback_query.message.edit_text(
            "📁 **Split Large File**\n\n"
            "Send me a large file to split into smaller parts.\n"
            "After sending, I'll ask for the part size."
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^merge_files$"))
    async def handle_merge_files(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        user_data = await db.get_user(user_id)
        
        if not user_data.get('is_premium'):
            await callback_query.answer("❌ File merging requires premium!", show_alert=True)
            return
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached!", show_alert=True)
            return
        
        await callback_query.message.edit_text(
            "📁 **Merge Files**\n\n"
            "Send me multiple file parts to merge.\n"
            "Send them in order for proper merging."
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^hash_"))
    async def handle_hash_algorithm(client, callback_query: CallbackQuery):
        algorithm = callback_query.data.split('_')[1]
        
        await callback_query.message.edit_text(
            f"🔍 **Calculate {algorithm.upper()} Hash**\n\n"
            "Send me a file to calculate its hash."
        )
        await callback_query.answer()

# Tool implementations would be added here