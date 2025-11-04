import os
from pyrogram import Client, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from utils.helpers import download_file, upload_file, cleanup_temp_files

async def register_pdf_handlers(app: Client, db):
    
    @app.on_callback_query(filters.regex(r"^pdf_menu$"))
    async def pdf_menu(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        user_data = await db.get_user(user_id)
        
        keyboard = [
            [InlineKeyboardButton("📄 Compress PDF", callback_data="compress_pdf")],
            [InlineKeyboardButton("🖼️ Images → PDF", callback_data="images_to_pdf")],
            [InlineKeyboardButton("📄 PDF → Images", callback_data="pdf_to_images")],
            [InlineKeyboardButton("🔗 Merge PDFs", callback_data="merge_pdfs")],
            [InlineKeyboardButton("✂️ Split PDF", callback_data="split_pdf")],
        ]
        
        # Premium features
        if user_data.get('is_premium'):
            keyboard.append([InlineKeyboardButton("🔒 Encrypt PDF", callback_data="encrypt_pdf")])
            keyboard.append([InlineKeyboardButton("🔓 Decrypt PDF", callback_data="decrypt_pdf")])
        
        keyboard.append([InlineKeyboardButton("📦 Back to Main", callback_data="main_menu")])
        
        await callback_query.message.edit_text(
            "📄 **PDF Tools**\n\n"
            "Choose a PDF operation:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^compress_pdf$"))
    async def handle_compress_pdf(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached! Upgrade to premium.", show_alert=True)
            return
        
        await callback_query.message.edit_text(
            "📄 **PDF Compression**\n\n"
            "Send me a PDF file to compress.\n"
            "I'll reduce the file size while maintaining readability."
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^images_to_pdf$"))
    async def handle_images_to_pdf(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached! Upgrade to premium.", show_alert=True)
            return
        
        await callback_query.message.edit_text(
            "🖼️ **Images to PDF**\n\n"
            "Send me image files (one or multiple).\n"
            "I'll combine them into a single PDF document.\n\n"
            "You can send multiple images - I'll process them in order."
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^pdf_to_images$"))
    async def handle_pdf_to_images(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached! Upgrade to premium.", show_alert=True)
            return
        
        await callback_query.message.edit_text(
            "📄 **PDF to Images**\n\n"
            "Send me a PDF file to convert to images.\n"
            "I'll convert each page to a separate image file."
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^merge_pdfs$"))
    async def handle_merge_pdfs(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached! Upgrade to premium.", show_alert=True)
            return
        
        await callback_query.message.edit_text(
            "🔗 **Merge PDFs**\n\n"
            "Send me multiple PDF files to merge.\n"
            "I'll combine them into a single PDF in the order you send them."
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^split_pdf$"))
    async def handle_split_pdf(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached! Upgrade to premium.", show_alert=True)
            return
        
        await callback_query.message.edit_text(
            "✂️ **Split PDF**\n\n"
            "Send me a PDF file to split.\n"
            "After sending, I'll ask for page ranges or split options."
        )
        await callback_query.answer()
    
    @app.on_callback_query(filters.regex(r"^(encrypt|decrypt)_pdf$"))
    async def handle_pdf_security(client, callback_query: CallbackQuery):
        user_id = callback_query.from_user.id
        user_data = await db.get_user(user_id)
        action = callback_query.data.split('_')[0]
        
        if not user_data.get('is_premium'):
            await callback_query.answer("❌ PDF security features require premium!", show_alert=True)
            return
        
        if not await db.check_daily_limit(user_id):
            await callback_query.answer("❌ Daily limit reached!", show_alert=True)
            return
        
        action_text = "encrypt" if action == "encrypt" else "decrypt"
        await callback_query.message.edit_text(
            f"🔒 **PDF {action_text.title()}**\n\n"
            f"Send me a PDF file to {action_text}.\n"
            f"{'I will add password protection.' if action == 'encrypt' else 'I will remove password protection if possible.'}"
        )
        await callback_query.answer()

# PDF processing would use:
# - PyPDF2 for basic operations
# - img2pdf for image to PDF
# - pdf2image for PDF to images