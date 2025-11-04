import asyncio
import logging
import os
import signal
from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from config import Config
from utils.database import Database
from utils.helpers import cleanup_temp_files

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Check if config is loaded properly
if not Config.BOT_TOKEN:
    logger.error("BOT_TOKEN not found in environment variables!")
    logger.error("Please check your .env file")
    exit(1)

if not Config.API_ID:
    logger.error("API_ID not found in environment variables!")
    exit(1)

if not Config.API_HASH:
    logger.error("API_HASH not found in environment variables!")
    exit(1)

logger.info(f"Config loaded: Bot Token: {Config.BOT_TOKEN[:10]}...")
logger.info(f"API ID: {Config.API_ID}, Admin ID: {Config.ADMIN_ID}")

app = Client(
    "file_compression_bot",
    api_id=Config.API_ID,
    api_hash=Config.API_HASH,
    bot_token=Config.BOT_TOKEN
)

db = Database()

# Basic handlers
@app.on_message(filters.command("start"))
async def start_command(client, message: Message):
    user_id = message.from_user.id
    
    try:
        # Initialize user in database
        await db.create_user(user_id, message.from_user.username)
        user_data = await db.get_user(user_id)
        
        welcome_text = f"""
👋 **Welcome to File Master Bot, {message.from_user.first_name}!**

📦 **Compress/Extract:** ZIP, RAR, TAR, GZ
📄 **Convert:** PDF, DOCX, TXT, PPTX, XLSX, EPUB
🎵 **Media Tools:** Audio/Video conversion & compression
🔧 **PDF Tools:** Merge, split, compress, image ↔ PDF

💎 **Your Status:** {'**Premium User** ✅' if user_data and user_data.get('is_premium') else '**Free User** (5 tasks/day)'}
📊 **Today's Usage:** {user_data.get('daily_usage', 0) if user_data else 0}/{'∞' if user_data and user_data.get('is_premium') else '5'}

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
        logger.info(f"Start command handled for user {user_id}")
        
    except Exception as e:
        logger.error(f"Error in start command: {e}")
        await message.reply_text("❌ An error occurred. Please try again.")

@app.on_message(filters.command("admin"))
async def admin_command(client, message: Message):
    user_id = message.from_user.id
    
    # Check if user is admin
    if user_id != Config.ADMIN_ID:
        await message.reply_text("❌ Access denied.")
        return
    
    try:
        stats = await db.get_stats()
        
        admin_text = f"""
👑 **Admin Panel**

📊 **Statistics:**
• Total Users: {stats['total_users']}
• Premium Users: {stats['premium_users']} 
• Total Tasks: {stats['total_tasks']}
• Today's Tasks: {stats['today_tasks']}

🛠️ **Admin Tools:**"""
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")],
            [InlineKeyboardButton("👥 User Management", callback_data="admin_users")],
            [InlineKeyboardButton("📋 Pending Reports", callback_data="admin_reports")],
            [InlineKeyboardButton("💎 Premium Management", callback_data="admin_premium")],
            [InlineKeyboardButton("📊 Detailed Stats", callback_data="admin_stats")]
        ])
        
        await message.reply_text(admin_text, reply_markup=keyboard)
        logger.info(f"Admin command handled for user {user_id}")
        
    except Exception as e:
        logger.error(f"Error in admin command: {e}")
        await message.reply_text("❌ An error occurred in admin panel.")

@app.on_message(filters.command("help"))
async def help_command(client, message: Message):
    help_text = """
📖 **How to use File Master Bot:**

1. **Send any file** to the bot
2. **Choose an action** from the menu that appears
3. **Wait for processing** - you'll see progress updates
4. **Download your processed file**

🔧 **Available Tools:**
• **Compression:** Reduce file size (ZIP, RAR)
• **Extraction:** Extract archives (ZIP, RAR, TAR)
• **Conversion:** Convert between formats
• **Media Tools:** Compress & convert audio/video
• **PDF Tools:** Merge, split, compress PDFs

💎 **Premium Benefits:**
• 5GB+ file size limit
• Unlimited daily tasks  
• Priority processing
• Advanced tools

Need help? Use /report to contact admin."""
    
    await message.reply_text(help_text)

@app.on_message(filters.command("stats"))
async def stats_command(client, message: Message):
    user_id = message.from_user.id
    user_data = await db.get_user(user_id)
    
    if not user_data:
        await message.reply_text("❌ User data not found!")
        return
    
    stats_text = f"""
📊 **Your Statistics**

👤 **User:** {user_data.get('username', 'N/A')}
💎 **Status:** {'Premium ✅' if user_data.get('is_premium') else 'Free'}
📅 **Member since:** {user_data.get('created_at', 'N/A')[:10] if user_data.get('created_at') else 'N/A'}

📈 **Usage Today:** {user_data.get('daily_usage', 0)}/{'∞' if user_data.get('is_premium') else '5'}
📊 **Total Tasks:** {user_data.get('total_tasks', 0)}

💾 **File Limits:** {'5GB+' if user_data.get('is_premium') else '500MB'}"""
    
    if user_data.get('premium_expiry'):
        stats_text += f"\n⏰ **Premium expires:** {user_data['premium_expiry'][:10]}"
    
    await message.reply_text(stats_text)

# Basic callback handlers
@app.on_callback_query(filters.regex("^main_menu$"))
async def main_menu_callback(client, callback_query: CallbackQuery):
    await start_command(client, callback_query.message)
    await callback_query.answer()

@app.on_callback_query(filters.regex("^help_info$"))
async def help_info_callback(client, callback_query: CallbackQuery):
    help_text = """
📖 **How to use File Master Bot:**

1. **Send any file** to the bot
2. **Choose an action** from the menu that appears
3. **Wait for processing** - you'll see progress updates
4. **Download your processed file**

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
📅 **Member since:** {user_data.get('created_at', 'N/A')[:10] if user_data.get('created_at') else 'N/A'}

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

@app.on_callback_query(filters.regex(r"^report_issue$"))
async def report_issue_callback(client, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    
    await callback_query.message.edit_text(
        "📢 **Report an Issue**\n\n"
        "Found a bug or having trouble?\n\n"
        "Please describe the issue and include:\n"
        "• What you were trying to do\n"
        "• What went wrong\n"
        "• File type (if relevant)\n\n"
        "Send your report as a message, and our admin will review it."
    )
    await callback_query.answer()

@app.on_callback_query(filters.regex(r"^premium_info$"))
async def premium_info_callback(client, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    user_data = await db.get_user(user_id)
    
    premium_text = """
💎 **Premium Features**

✨ **Enhanced Limits:**
• File size: **5GB+** (vs 500MB free)
• Daily tasks: **Unlimited** (vs 5 free)
• Priority processing queue

🛠️ **Advanced Tools:**
• Create RAR archives
• PDF encryption/decryption
• Video trimming & editing
• High-quality media processing

💰 **Pricing:**
• 1 month: $5
• 3 months: $12 (20% off)
• 1 year: $40 (33% off)
"""
    
    keyboard = []
    
    if user_data and user_data.get('is_premium'):
        keyboard.append([InlineKeyboardButton("✅ Already Premium", callback_data="already_premium")])
    else:
        if Config.BMC_USERNAME:
            keyboard.append([InlineKeyboardButton("☕ Buy Me a Coffee", url=f"https://buymeacoffee.com/{Config.BMC_USERNAME}")])
        keyboard.append([InlineKeyboardButton("💳 Contact Admin", url=f"https://t.me/{Config.ADMIN_ID}")])
    
    keyboard.append([InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")])
    
    await callback_query.message.edit_text(premium_text, reply_markup=InlineKeyboardMarkup(keyboard))
    await callback_query.answer()

@app.on_callback_query(filters.regex(r"^already_premium$"))
async def already_premium_callback(client, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    user_data = await db.get_user(user_id)
    
    if user_data and user_data.get('is_premium'):
        expiry_info = ""
        if user_data.get('premium_expiry'):
            expiry_info = f"\n⏰ **Expires:** {user_data['premium_expiry'][:10]}"
        
        await callback_query.answer(f"✅ You are a premium user!{expiry_info}", show_alert=True)
    else:
        await callback_query.answer("❌ You are not a premium user.", show_alert=True)

# File handling
@app.on_message(filters.document | filters.photo | filters.video | filters.audio)
async def handle_files(client, message: Message):
    """Handle incoming files and show processing options"""
    user_id = message.from_user.id
    user_data = await db.get_user(user_id)
    
    if not await db.check_daily_limit(user_id):
        await message.reply_text("❌ **Daily limit reached!** Upgrade to premium for unlimited usage.")
        return
    
    file_size = 0
    file_name = "Unknown"
    
    if message.document:
        file_size = message.document.file_size
        file_name = message.document.file_name
    elif message.video:
        file_size = message.video.file_size
        file_name = "video.mp4"
    elif message.audio:
        file_size = message.audio.file_size
        file_name = message.audio.file_name or "audio.mp3"
    elif message.photo:
        file_size = message.photo.file_size
        file_name = "photo.jpg"
    
    # Check file size limits
    max_size = Config.PREMIUM_MAX_SIZE if user_data and user_data.get('is_premium') else Config.FREE_MAX_SIZE
    if file_size > max_size:
        await message.reply_text(f"❌ **File too large!** Maximum size for {'premium' if user_data and user_data.get('is_premium') else 'free'} users: {max_size/1024/1024}MB")
        return
    
    # Show file options based on type
    await show_file_options(message, file_name, file_size)

async def show_file_options(message: Message, file_name: str, file_size: int):
    """Show appropriate processing options based on file type"""
    file_ext = file_name.lower().split('.')[-1] if '.' in file_name else ''
    
    # Basic file type detection
    if file_ext in ['zip', 'rar', 'tar', 'gz']:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📤 Extract Archive", callback_data=f"extract_{file_ext}")],
            [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
        ])
    elif file_ext in ['pdf']:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📄 PDF Tools", callback_data="pdf_tools")],
            [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
        ])
    elif file_ext in ['jpg', 'jpeg', 'png', 'webp', 'bmp']:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🖼️ Compress Image", callback_data="compress_image")],
            [InlineKeyboardButton("📄 Convert to PDF", callback_data="image_to_pdf")],
            [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
        ])
    elif file_ext in ['mp4', 'avi', 'mov', 'mkv']:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🎥 Compress Video", callback_data="compress_video")],
            [InlineKeyboardButton("🎵 Extract Audio", callback_data="extract_audio")],
            [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
        ])
    elif file_ext in ['mp3', 'wav', 'flac']:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🎵 Compress Audio", callback_data="compress_audio")],
            [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
        ])
    else:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📦 Compress", callback_data="compress_file")],
            [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
        ])
    
    file_info = f"""
📄 **File Received:** `{file_name}`
📊 **Size:** {file_size / 1024 / 1024:.2f} MB

Choose an action:"""
    
    await message.reply_text(file_info, reply_markup=keyboard)

# Text message handler for reports
@app.on_message(filters.text & filters.private & ~filters.command(["start", "admin", "help", "stats"]))
async def handle_text_messages(client, message: Message):
    """Handle text messages for reporting issues"""
    user_id = message.from_user.id
    
    # Check if this might be a report
    if len(message.text) > 20:
        await db.add_report(user_id, message.text)
        await message.reply_text(
            "✅ **Report received!**\n\n"
            "Thank you for your feedback. Our admin will review your report soon."
        )

async def startup():
    """Run startup tasks"""
    logger.info("Starting up File Compression Bot...")
    
    # Create necessary directories
    os.makedirs("temp", exist_ok=True)
    
    # Initialize database
    await db.init_db()
    logger.info("Database initialized")
    
    logger.info("Bot started successfully!")

async def shutdown():
    """Run shutdown tasks"""
    logger.info("Shutting down...")
    cleanup_temp_files(["temp"])

async def main():
    """Main async function to run the bot"""
    await startup()
    try:
        await app.start()
        logger.info("Bot is now running and ready to receive commands...")
        logger.info("Try sending /start to test the bot")
        
        # Keep the bot running
        while True:
            await asyncio.sleep(3600)  # Sleep for 1 hour
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot crashed with error: {e}")
    finally:
        await app.stop()
        await shutdown()

if __name__ == "__main__":
    # Run the bot
    asyncio.run(main())