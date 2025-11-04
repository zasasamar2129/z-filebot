from utils.helpers import format_file_size

def get_welcome_message(user_name: str, user_data: dict) -> str:
    """Get welcome message for user"""
    status = "**Premium User** ✅" if user_data.get('is_premium') else "**Free User** (5 tasks/day)"
    usage = f"{user_data.get('daily_usage', 0)}/{'∞' if user_data.get('is_premium') else '5'}"
    
    return f"""
👋 **Welcome to File Master Bot, {user_name}!**

📦 **Compress/Extract:** ZIP, RAR, 7Z, TAR, GZ
📄 **Convert:** PDF, DOCX, TXT, PPTX, XLSX, EPUB
🎵 **Media Tools:** Audio/Video conversion & compression
🔧 **PDF Tools:** Merge, split, compress, image ↔ PDF

💎 **Your Status:** {status}
📊 **Today's Usage:** {usage}

Use the buttons below to get started!"""

def get_file_received_message(file_name: str, file_size: int, user_data: dict) -> str:
    """Get message when file is received"""
    max_size = "5GB+" if user_data.get('is_premium') else "500MB"
    
    return f"""
📄 **File Received:** `{file_name}`
📊 **Size:** {format_file_size(file_size)}
💎 **Your Limit:** {max_size}

Choose an action:"""

def get_error_message(error: str, user_data: dict) -> str:
    """Get formatted error message"""
    base_message = f"❌ **Error:** {error}"
    
    if "limit" in error.lower() and not user_data.get('is_premium'):
        base_message += "\n\n💎 **Upgrade to premium for higher limits!**"
    
    return base_message

def get_success_message(operation: str, original_size: int, new_size: int = None) -> str:
    """Get success message for completed operation"""
    message = f"✅ **{operation} completed successfully!**"
    
    if new_size and original_size:
        savings = original_size - new_size
        if savings > 0:
            percentage = (savings / original_size) * 100
            message += f"\n📊 **Size reduction:** {format_file_size(savings)} ({percentage:.1f}%)"
    
    return message

def get_premium_features_message() -> str:
    """Get premium features list"""
    return """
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
• Advanced PDF tools"""