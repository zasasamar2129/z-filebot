import os
from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from utils.database import Database
from config import Config

async def register_admin_handlers(app: Client, db: Database):
    
    def is_admin(user_id: int) -> bool:
        return user_id == Config.ADMIN_ID
    
    @app.on_message(filters.command("admin") & filters.private)
    async def admin_panel(client, message: Message):
        if not is_admin(message.from_user.id):
            await message.reply_text("❌ Access denied.")
            return
        
        stats = await db.get_stats()
        
        admin_text = f"""
👑 **Admin Panel**

📊 **Statistics:**
• Total Users: {stats['total_users']}
• Premium Users: {stats['premium_users']} 
• Total Tasks: {stats['total_tasks']}
• Today's Tasks: {stats['today_tasks']}

🛠️ **Admin Tools:**
"""
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast")],
            [InlineKeyboardButton("👥 User Management", callback_data="admin_users")],
            [InlineKeyboardButton("📋 Pending Reports", callback_data="admin_reports")],
            [InlineKeyboardButton("💎 Premium Management", callback_data="admin_premium")],
            [InlineKeyboardButton("📊 Detailed Stats", callback_data="admin_stats")],
            [InlineKeyboardButton("🔄 Refresh", callback_data="admin_refresh")]
        ])
        
        await message.reply_text(admin_text, reply_markup=keyboard)
    
    @app.on_callback_query(filters.regex(r"^admin_"))
    async def admin_callbacks(client, callback_query: CallbackQuery):
        if not is_admin(callback_query.from_user.id):
            await callback_query.answer("❌ Access denied.", show_alert=True)
            return
        
        action = callback_query.data
        
        if action == "admin_refresh":
            await admin_panel(client, callback_query.message)
        
        elif action == "admin_broadcast":
            await callback_query.message.edit_text(
                "📢 **Broadcast Message**\n\n"
                "Send me the message you want to broadcast to all users.\n"
                "You can include text, photos, or documents."
            )
        
        elif action == "admin_reports":
            await show_pending_reports(client, callback_query)
        
        elif action == "admin_premium":
            await premium_management(client, callback_query)
        
        elif action == "admin_stats":
            await detailed_stats(client, callback_query)
        
        await callback_query.answer()
    
    @app.on_message(filters.command("addpremium") & filters.private)
    async def add_premium_command(client, message: Message):
        if not is_admin(message.from_user.id):
            await message.reply_text("❌ Access denied.")
            return
        
        if len(message.command) < 2:
            await message.reply_text("Usage: /addpremium <user_id> [days]")
            return
        
        try:
            user_id = int(message.command[1])
            days = int(message.command[2]) if len(message.command) > 2 else 30
            
            await db.add_premium(user_id, days)
            await message.reply_text(f"✅ Added {days} days of premium to user {user_id}")
            
        except ValueError:
            await message.reply_text("❌ Invalid user ID or days format.")
        except Exception as e:
            await message.reply_text(f"❌ Error: {str(e)}")
    
    @app.on_message(filters.command("removepremium") & filters.private)
    async def remove_premium_command(client, message: Message):
        if not is_admin(message.from_user.id):
            await message.reply_text("❌ Access denied.")
            return
        
        if len(message.command) < 2:
            await message.reply_text("Usage: /removepremium <user_id>")
            return
        
        try:
            user_id = int(message.command[1])
            await db.remove_premium(user_id)
            await message.reply_text(f"✅ Removed premium from user {user_id}")
            
        except ValueError:
            await message.reply_text("❌ Invalid user ID format.")
        except Exception as e:
            await message.reply_text(f"❌ Error: {str(e)}")
    
    @app.on_message(filters.command("broadcast") & filters.private)
    async def broadcast_command(client, message: Message):
        if not is_admin(message.from_user.id):
            await message.reply_text("❌ Access denied.")
            return
        
        if not message.reply_to_message:
            await message.reply_text("❌ Please reply to a message to broadcast.")
            return
        
        # This would require getting all users from database and sending messages
        # Implementation depends on specific database structure
        await message.reply_text("📢 Broadcast feature would be implemented here.")
    
    async def show_pending_reports(client, callback_query: CallbackQuery):
        reports = await db.get_pending_reports()
        
        if not reports:
            text = "📋 **No pending reports**"
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("📦 Back to Admin", callback_data="admin_refresh")]
            ])
        else:
            text = f"📋 **Pending Reports ({len(reports)})**\n\n"
            keyboard_buttons = []
            
            for report in reports[:5]:  # Show first 5 reports
                report_id, user_id, issue, file_info, status, created_at, username = report
                text += f"**#{report_id}** - User: {username or user_id}\n"
                text += f"Issue: {issue[:50]}...\n"
                text += f"Time: {created_at[:16]}\n\n"
                
                keyboard_buttons.append([
                    InlineKeyboardButton(f"View #{report_id}", callback_data=f"view_report_{report_id}")
                ])
            
            keyboard_buttons.append([InlineKeyboardButton("📦 Back to Admin", callback_data="admin_refresh")])
            keyboard = InlineKeyboardMarkup(keyboard_buttons)
        
        await callback_query.message.edit_text(text, reply_markup=keyboard)
    
    async def premium_management(client, callback_query: CallbackQuery):
        stats = await db.get_stats()
        
        text = f"""
💎 **Premium Management**

**Statistics:**
• Premium Users: {stats['premium_users']}
• Total Users: {stats['total_users']}
• Premium Rate: {(stats['premium_users']/stats['total_users']*100):.1f}%

**Quick Actions:**
"""
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("👥 List Premium Users", callback_data="list_premium")],
            [InlineKeyboardButton("💎 Add Premium", callback_data="add_premium_ui")],
            [InlineKeyboardButton("🚫 Remove Premium", callback_data="remove_premium_ui")],
            [InlineKeyboardButton("📦 Back to Admin", callback_data="admin_refresh")]
        ])
        
        await callback_query.message.edit_text(text, reply_markup=keyboard)
    
    async def detailed_stats(client, callback_query: CallbackQuery):
        stats = await db.get_stats()
        
        # This would include more detailed statistics
        text = f"""
📊 **Detailed Statistics**

**User Statistics:**
• Total Users: {stats['total_users']}
• Premium Users: {stats['premium_users']}
• Free Users: {stats['total_users'] - stats['premium_users']}
• Premium Rate: {(stats['premium_users']/stats['total_users']*100):.1f}%

**Usage Statistics:**
• Total Tasks: {stats['total_tasks']}
• Today's Tasks: {stats['today_tasks']}
• Average Tasks/User: {stats['total_tasks']/stats['total_users']:.1f}

**System Information:**
• Database: SQLite
• Admin: {Config.ADMIN_ID}
• Premium Enabled: {bool(Config.BMC_USERNAME)}
"""
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📦 Back to Admin", callback_data="admin_refresh")]
        ])
        
        await callback_query.message.edit_text(text, reply_markup=keyboard)