import os
from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from utils.database import Database
from config import Config

async def register_premium_handlers(app: Client, db: Database):
    
    @app.on_callback_query(filters.regex(r"^premium_info$"))
    async def premium_info(client, callback_query: CallbackQuery):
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
• Create 7Z archives  
• PDF encryption/decryption
• Video trimming & editing
• High-quality media processing

🔧 **Exclusive Features:**
• Batch processing
• Cloud storage integration
• Custom compression settings
• Advanced PDF tools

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
    async def already_premium(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        user_data = await db.get_user(user_id)
        
        if user_data and user_data.get('is_premium'):
            expiry_info = ""
            if user_data.get('premium_expiry'):
                expiry_info = f"\n⏰ **Expires:** {user_data['premium_expiry'][:10]}"
            
            await callback_query.answer(f"✅ You are a premium user!{expiry_info}", show_alert=True)
        else:
            await callback_query.answer("❌ You are not a premium user.", show_alert=True)
    
    @app.on_message(filters.command("upgrade"))
    async def upgrade_command(client, message: Message):
        user_id = message.from_user.id
        user_data = await db.get_user(user_id)
        
        upgrade_text = """
🔄 **Upgrade to Premium**

Ready to unlock all features? Choose your payment method:

**Benefits:**
• 5GB+ file size limit
• Unlimited daily tasks  
• Priority processing
• Advanced tools (RAR, 7Z, PDF edit)
• High-quality media processing
"""
        
        keyboard = []
        
        if user_data and user_data.get('is_premium'):
            keyboard.append([InlineKeyboardButton("✅ Already Premium", callback_data="already_premium")])
        else:
            if Config.BMC_USERNAME:
                keyboard.append([InlineKeyboardButton("☕ Buy Me a Coffee", url=f"https://buymeacoffee.com/{Config.BMC_USERNAME}")])
            keyboard.append([InlineKeyboardButton("💳 Telegram Stars", callback_data="stars_payment")])
            keyboard.append([InlineKeyboardButton("👤 Contact Admin", url=f"https://t.me/{Config.ADMIN_ID}")])
        
        keyboard.append([InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")])
        
        await message.reply_text(upgrade_text, reply_markup=InlineKeyboardMarkup(keyboard))
    
    @app.on_callback_query(filters.regex(r"^stars_payment$"))
    async def stars_payment_info(client, callback_query: CallbackQuery):
        stars_text = """
⭐ **Telegram Stars Payment**

Telegram Stars is not yet fully implemented for bots, but you can:

1. **Contact Admin** directly for manual upgrade
2. **Use Buy Me a Coffee** for instant activation
3. **Wait for update** when Stars become available

For manual upgrade, contact the admin with your user ID below:
"""
        
        keyboard = [
            [InlineKeyboardButton("👤 Contact Admin", url=f"https://t.me/{Config.ADMIN_ID}")],
            [InlineKeyboardButton("☕ Buy Me a Coffee", url=f"https://buymeacoffee.com/{Config.BMC_USERNAME}")] if Config.BMC_USERNAME else [],
            [InlineKeyboardButton("📦 Back", callback_data="premium_info")]
        ]
        
        # Remove empty buttons
        keyboard = [btn for btn in keyboard if btn]
        
        text = stars_text + f"\n`{callback_query.from_user.id}`"
        
        await callback_query.message.edit_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
        await callback_query.answer()