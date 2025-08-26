import logging
import json
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ConversationHandler, CallbackQueryHandler
from config import BOT_TOKEN, ADMIN_CHAT_ID
from handlers import bot
from utils import get_all_responses

# Enhanced logging configuration
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


async def admin_responses(update, context):
    """Admin command to view recent responses with security checks."""
    try:
        if str(update.effective_user.id) != ADMIN_CHAT_ID:
            logger.warning(f"Unauthorized access attempt by user {update.effective_user.id}")
            await update.message.reply_text("❌ Access denied.")
            return
        
        responses = get_all_responses()
        
        if not responses:
            await update.message.reply_text("📭 No responses yet.")
            return
        
        message = f"📊 **Total Responses: {len(responses)}**\n\n"
        
        for i, response in enumerate(responses[-5:], 1):
            data = response.get('data', {})
            timestamp = response.get('timestamp', '')[:19].replace('T', ' ')
            name = str(data.get('name', 'N/A'))[:50]  # Limit length for safety
            
            message += f"**{i}. {name}**\n"
            if isinstance(data.get('service'), list):
                services = ', '.join(str(s)[:30] for s in data.get('service', []))
                message += f"Service: {services}\n"
            else:
                service = str(data.get('service', 'N/A'))[:30]
                message += f"Service: {service}\n"
            email = str(data.get('email', 'N/A'))[:50]
            message += f"Email: {email}\n"
            message += f"Submitted: {timestamp}\n\n"
        
        if len(responses) > 5:
            message += f"... and {len(responses) - 5} more responses"
        
        await update.message.reply_text(message, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error in admin_responses: {e}")
        await update.message.reply_text("❌ Error retrieving responses.")

async def admin_export(update, context):
    """Admin command to export responses as CSV with security checks."""
    try:
        if str(update.effective_user.id) != ADMIN_CHAT_ID:
            logger.warning(f"Unauthorized export attempt by user {update.effective_user.id}")
            await update.message.reply_text("❌ Access denied.")
            return
        
        responses = get_all_responses()
        
        if not responses:
            await update.message.reply_text("📭 No responses to export.")
            return
        
        # Ensure data directory exists
        import os
        os.makedirs('data', exist_ok=True)
        
        csv_content = "Timestamp,Name,Service,Associations,Active Since,Links,Fee,Hear About,Telegram,Email\n"
        
        for response in responses:
            data = response.get('data', {})
            timestamp = response.get('timestamp', '')
            
            # Handle service field (can be list or string) with sanitization
            service_value = data.get('service', '')
            if isinstance(service_value, list):
                service_value = '; '.join(str(s)[:100] for s in service_value if s)
            else:
                service_value = str(service_value)[:100] if service_value else ''
            
            # Sanitize all fields
            row = [
                str(timestamp)[:30],
                str(data.get('name', ''))[:100],
                service_value,
                str(data.get('associations', ''))[:200],
                str(data.get('active_since', ''))[:50],
                str(data.get('links', ''))[:200],
                str(data.get('fee', ''))[:50],
                str(data.get('hear_about', ''))[:100],
                str(data.get('telegram', ''))[:50],
                str(data.get('email', ''))[:100]
            ]
            
            # Properly escape CSV content
            csv_content += ','.join([f'"{str(item).replace('"', '""')}"' for item in row]) + '\n'
        
        export_path = 'data/export.csv'
        with open(export_path, 'w', encoding='utf-8') as f:
            f.write(csv_content)
        
        with open(export_path, 'rb') as f:
            await update.message.reply_document(
                document=f,
                filename=f'zuvomo_responses_{len(responses)}.csv',
                caption=f"📄 Export complete: {len(responses)} responses"
            )
            
        logger.info(f"Data export completed by admin: {len(responses)} responses")
        
    except Exception as e:
        logger.error(f"Error in admin_export: {e}")
        await update.message.reply_text("❌ Error exporting data.")

def main():
    """Main function to start the bot with proper error handling."""
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN not found in environment variables")
        print("❌ Error: BOT_TOKEN not found in environment variables")
        return
    
    if not ADMIN_CHAT_ID:
        logger.warning("ADMIN_CHAT_ID not configured - admin functions disabled")
    
    try:
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Conversation handler for the form with enhanced error handling
        conv_handler = ConversationHandler(
            entry_points=[
                CommandHandler('start', bot.start_conversation),
                MessageHandler(filters.TEXT & ~filters.COMMAND, bot.start_conversation)
            ],
            states={
                'COLLECTING': [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, bot.handle_response),
                    CallbackQueryHandler(bot.handle_button_response, pattern=r'^select_'),
                    CallbackQueryHandler(bot.handle_service_continue, pattern=r'^continue_service$')
                ],
                'CONFIRMING': [
                    CallbackQueryHandler(bot.handle_confirmation)
                ]
            },
            fallbacks=[CommandHandler('cancel', bot.cancel)],
            per_message=False,
            allow_reentry=True,
            per_user=True
        )
        
        application.add_handler(conv_handler)
        application.add_handler(CommandHandler('responses', admin_responses))
        application.add_handler(CommandHandler('export', admin_export))
        
        logger.info("Bot started successfully")
        print("🚀 Zuvomo Auto-Conversational Bot started!")
        print("🤖 Users can send ANY message to automatically start the form")
        print("✨ No need to type /start - conversation begins immediately!")
        print(f"👨‍💼 Admin commands available for user ID: {ADMIN_CHAT_ID}")
        
        application.run_polling(drop_pending_updates=True)
        
    except Exception as e:
        logger.error(f"Critical error starting bot: {e}")
        print(f"❌ Critical error: {e}")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
        print("\n👋 Bot stopped gracefully")
    except Exception as e:
        logger.critical(f"Unhandled exception: {e}")
        print(f"💥 Unhandled exception: {e}")
        raise