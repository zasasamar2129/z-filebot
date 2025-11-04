from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from utils.database import Database

async def register_start_handlers(app: Client, db: Database):
    
    @app.on_message(filters.command("start"))
    async def start_command(client, message: Message):
        user_id = message.from_user.id
        user_data = await db.get_user(user_id)
        
        if not user_data:
            await db.create_user(user_id, message.from_user.username)
            user_data = await db.get_user(user_id)
        
        welcome_text = f"""
👋 **Welcome to File Master Bot, {message.from_user.first_name}!**

📦 **Compress/Extract:** ZIP, RAR, 7Z, TAR, GZ
📄 **Convert:** PDF, DOCX, TXT, PPTX, XLSX, EPUB
🎵 **Media Tools:** Audio/Video conversion & compression
🔧 **PDF Tools:** Merge, split, compress, image ↔ PDF

💎 **Your Status:** {'**Premium User** ✅' if user_data.get('is_premium') else '**Free User** (5 tasks/day)'}
📊 **Today's Usage:** {user_data.get('daily_usage', 0)}/{'∞' if user_data.get('is_premium') else '5'}

Use the buttons below to get started!"""
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📦 Compression", callback_data="compression_menu"),
             InlineKeyboardButton("🧩 Conversion", callback_data="conversion_menu")],
            [InlineKeyboardButton("🎧 Audio Tools", callback_data="audio_menu"),
             InlineKeyboardButton("🎥 Video Tools", callback_data="video_menu")],
            [InlineKeyboardButton("📄 PDF Tools", callback_data="pdf_menu"),
             InlineKeyboardButton("⚙️ File Tools", callback_data="tools_menu")],
            [InlineKeyboardButton("💎 Premium", callback_data="premium_info"),
             InlineKeyboardButton("📢 Report", callback_data="report_issue")],
            [InlineKeyboardButton("ℹ️ Help", callback_data="help_info"),
             InlineKeyboardButton("📊 Stats", callback_data="user_stats")]
        ])
        
        await message.reply_text(welcome_text, reply_markup=keyboard)
    
    @app.on_callback_query(filters.regex("^main_menu$"))
    async def main_menu_callback(client, callback_query: CallbackQuery):
        await client.send_message(
            callback_query.message.chat.id,
            "Returning to main menu...",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📦 Compression", callback_data="compression_menu")],
                [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
            ])
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex("^help_info$"))
    async def help_info_callback(client, callback_query: CallbackQuery):
        help_text = """
📖 **How to use File Master Bot:**

1. **Send any file** to the bot
2. **Choose an action** from the menu that appears
3. **Wait for processing** - you'll see progress updates
4. **Download your processed file**

🔧 **Available Tools:**

• **Compression:** Reduce file size (ZIP, RAR, 7Z)
• **Extraction:** Extract archives (ZIP, RAR, 7Z, TAR)
• **Conversion:** Convert between formats (PDF, DOCX, etc.)
• **Media Tools:** Compress & convert audio/video
• **PDF Tools:** Merge, split, compress PDFs
• **File Tools:** Rename, hash, password protection

💎 **Premium Benefits:**
• 5GB+ file size limit
• Unlimited daily tasks  
• Priority processing
• Advanced tools (RAR creation, PDF editing)

Need help? Use /report to contact admin."""
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
        ])
        
        await callback_query.message.edit_text(help_text, reply_markup=keyboard)
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex("^user_stats$"))
    async def user_stats_callback(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        user_data = await db.get_user(user_id)
        
        if not user_data:
            await callback_query.answer("User data not found!")
            return
        
        stats_text = f"""
📊 **Your Statistics**

👤 **User:** {user_data.get('username', 'N/A')}
💎 **Status:** {'Premium ✅' if user_data.get('is_premium') else 'Free'}
📅 **Member since:** {user_data.get('created_at', 'N/A')[:10]}

📈 **Usage Today:** {user_data.get('daily_usage', 0)}/{'∞' if user_data.get('is_premium') else '5'}
📊 **Total Tasks:** {user_data.get('total_tasks', 0)}

💾 **File Limits:** {'5GB+' if user_data.get('is_premium') else '500MB'}"""
        
        if user_data.get('premium_expiry'):
            stats_text += f"\n⏰ **Premium expires:** {user_data['premium_expiry'][:10]}"
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
        ])
        
        await callback_query.message.edit_text(stats_text, reply_markup=keyboard)
        await callback_query.answer()