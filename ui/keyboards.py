from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu_keyboard():
    """Get the main menu keyboard"""
    return InlineKeyboardMarkup([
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

def get_back_button(back_to: str = "main_menu"):
    """Get a simple back button"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📦 Back", callback_data=back_to)]
    ])

def get_compression_keyboard():
    """Get compression tools keyboard"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📦 Compress Files", callback_data="compress_files")],
        [InlineKeyboardButton("📤 Extract Archive", callback_data="extract_menu")],
        [InlineKeyboardButton("🔐 Password Protect", callback_data="password_protect")],
        [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
    ])

def get_conversion_keyboard():
    """Get conversion tools keyboard"""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📄 Document Conversion", callback_data="doc_conversion")],
        [InlineKeyboardButton("🖼️ Image Conversion", callback_data="image_conversion")],
        [InlineKeyboardButton("🎵 Audio Conversion", callback_data="audio_conversion")],
        [InlineKeyboardButton("🎥 Video Conversion", callback_data="video_conversion")],
        [InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")]
    ])

def get_premium_keyboard(is_premium: bool = False):
    """Get premium info keyboard"""
    keyboard = []
    
    if is_premium:
        keyboard.append([InlineKeyboardButton("✅ Already Premium", callback_data="already_premium")])
    else:
        keyboard.append([InlineKeyboardButton("💎 Upgrade Now", callback_data="premium_info")])
    
    keyboard.append([InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")])
    
    return InlineKeyboardMarkup(keyboard)