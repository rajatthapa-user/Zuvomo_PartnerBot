import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from config import WELCOME_MESSAGE, QUESTIONS, SERVICE_OPTIONS
from utils import validate_email, save_response, format_response_summary

# Configure logging
logger = logging.getLogger(__name__)

def generate_contextual_response(question_key, user_input=None, question_type=None):
    """Generate unique contextual responses based on question type and input."""
    import time
    import hashlib
    
    # Create a seed based on current time and input for uniqueness
    seed = int(time.time() * 1000) % 1000
    if user_input:
        seed += sum(ord(c) for c in str(user_input)[:10]) % 100
    
    responses = {
        'name': [
            f"Nice to meet you!", "Hello there!", "Welcome!", 
            "Great to have you here!", "Thanks for introducing yourself!",
            "Lovely name!", "Perfect, got it!", "Wonderful!"
        ],
        'service': [
            "Interesting choice!", "That's a popular service!", "Good selection!",
            "Perfect fit!", "Excellent choice!", "Smart pick!", 
            "Great options!", "Sounds perfect!", "Nice selections!"
        ],
        'email': [
            "Got your contact info!", "Perfect, I have your email!", 
            "Thanks for sharing!", "Noted your details!", "Email saved!",
            "Contact info received!", "Great, I can reach you now!"
        ],
        'telegram': [
            "Your Telegram handle is noted!", "Got your TG info!",
            "Perfect, I have your handle!", "Telegram details saved!",
            "Great way to stay connected!", "Thanks for the handle!"
        ],
        'default': [
            "Understood!", "That's helpful!", "Thanks for the info!",
            "Got it!", "Noted!", "Perfect!", "Great info!",
            "Thanks for sharing!", "Helpful details!", "Excellent!"
        ]
    }
    
    # Select appropriate response pool
    if question_key in responses:
        pool = responses[question_key]
    else:
        pool = responses['default']
    
    # Use seed to pick a response
    return pool[seed % len(pool)]

class ConversationalBot:
    def __init__(self):
        self.questions = QUESTIONS
    
    async def start_conversation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            # Check if user is already in a conversation
            if context.user_data.get('in_conversation'):
                current_q = context.user_data.get('current_question', 0)
                if current_q < len(self.questions):
                    # Continue with their current question
                    return await self.handle_response(update, context)
                else:
                    # Reset if conversation was completed but not cleaned up
                    context.user_data.clear()
            
            # Start new conversation with proper initialization
            context.user_data.clear()
            context.user_data['current_question'] = 0
            context.user_data['responses'] = {}
            context.user_data['in_conversation'] = True
            context.user_data['user_id'] = update.effective_user.id
        
        except Exception as e:
            logger.error(f"Error in start_conversation: {e}")
            # Initialize with defaults if error occurs
            context.user_data.clear()
            context.user_data['current_question'] = 0
            context.user_data['responses'] = {}
            context.user_data['in_conversation'] = True
            context.user_data['user_id'] = update.effective_user.id
        
        # If user typed /start, acknowledge it, otherwise start naturally
        if update.message.text == '/start':
            await update.message.reply_text(WELCOME_MESSAGE, parse_mode='Markdown')
        else:
            # Natural greeting based on first message
            welcome = f"Hi! 👋\n\n{WELCOME_MESSAGE}"
            await update.message.reply_text(welcome, parse_mode='Markdown')
        
        await self.ask_current_question(update, context)
        return 'COLLECTING'
    
    async def ask_current_question(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        current_q = context.user_data['current_question']
        
        if current_q >= len(self.questions):
            return await self.finish_form(update, context)
        
        question = self.questions[current_q]
        
        # Get the correct chat object (works for both messages and callback queries)
        if update.message:
            chat = update.message.chat
        else:
            chat = update.effective_chat
        
        if question['type'] == 'multiple_choice':
            keyboard = []
            for option in question['options']:
                keyboard.append([InlineKeyboardButton(option, callback_data=f"select_{option}")])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await context.bot.send_message(
                chat_id=chat.id,
                text=question['question'], 
                reply_markup=reply_markup
            )
        else:
            await context.bot.send_message(
                chat_id=chat.id,
                text=question['question']
            )
    
    async def handle_response(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        current_q = context.user_data['current_question']
        question = self.questions[current_q]
        user_input = update.message.text.strip()
        
        # Handle skip for optional fields
        if not question['required'] and user_input.lower() == 'skip':
            user_input = ''
        
        # Validate email
        if question['type'] == 'email' and user_input:
            if not validate_email(user_input):
                await update.message.reply_text("❌ Please enter a valid email address:")
                return 'COLLECTING'
        
        # Validate required fields
        if question['required'] and not user_input:
            await update.message.reply_text(f"❌ This field is required. {question['question']}")
            return 'COLLECTING'
        
        # Save response
        context.user_data['responses'][question['key']] = user_input
        
        # Move to next question
        context.user_data['current_question'] += 1
        
        # Generate contextual acknowledgment
        acknowledgment = generate_contextual_response(question['key'], user_input, question.get('type'))
        
        await update.message.reply_text(acknowledgment)
        next_state = await self.ask_current_question(update, context)
        return next_state if next_state else 'COLLECTING'
    
    async def handle_button_response(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        if not query:
            logger.warning("Received button response without callback query")
            return 'COLLECTING'
            
        # Prevent duplicate processing using context
        query_id = f"query_{query.id}"
        if context.user_data.get(query_id):
            await query.answer("Already processed")
            return 'COLLECTING'
        context.user_data[query_id] = True
            
        await query.answer()
        
        current_q = context.user_data['current_question']
        question = self.questions[current_q]
        
        selected_option = query.data.replace('select_', '')
        
        # For service selection, allow multiple choices
        if question['key'] == 'service':
            if 'service_selections' not in context.user_data:
                context.user_data['service_selections'] = []
            
            if selected_option in context.user_data['service_selections']:
                context.user_data['service_selections'].remove(selected_option)
            else:
                context.user_data['service_selections'].append(selected_option)
            
            # Update keyboard to show selections
            keyboard = []
            for option in question['options']:
                text = f"✅ {option}" if option in context.user_data['service_selections'] else option
                keyboard.append([InlineKeyboardButton(text, callback_data=f"select_{option}")])
            
            keyboard.append([InlineKeyboardButton("Continue ➡️", callback_data="continue_service")])
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            selected_text = ', '.join(context.user_data['service_selections']) if context.user_data['service_selections'] else 'None'
            await query.edit_message_text(
                f"{question['question']}\n\nSelected: {selected_text}",
                reply_markup=reply_markup
            )
            return 'COLLECTING'
        
        # For other single-choice questions
        context.user_data['responses'][question['key']] = selected_option
        context.user_data['current_question'] += 1
        
        acknowledgment = generate_contextual_response(question['key'], selected_option, question.get('type'))
        await query.edit_message_text(acknowledgment)
        
        next_state = await self.ask_current_question(update, context)
        return next_state if next_state else 'COLLECTING'
    
    async def handle_service_continue(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        
        if not context.user_data.get('service_selections'):
            await query.edit_message_text("❌ Please select at least one service.")
            return 'COLLECTING'
        
        # Save service selections
        context.user_data['responses']['service'] = context.user_data['service_selections']
        context.user_data['current_question'] += 1
        
        selected_services = ', '.join(context.user_data['service_selections'])
        acknowledgment = generate_contextual_response('service', selected_services, 'multiple_choice')
        await query.edit_message_text(acknowledgment)
        
        next_state = await self.ask_current_question(update, context)
        return next_state if next_state else 'COLLECTING'
    
    async def finish_form(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        logger.info(f"Form completion for user {update.effective_user.id}")
        responses = context.user_data['responses']
        user = update.effective_user
        
        # Show completion confirmation with buttons
        keyboard = [
            [InlineKeyboardButton("✅ Submit", callback_data="confirm_submit")],
            [InlineKeyboardButton("📋 Review Answers", callback_data="review_answers")],
            [InlineKeyboardButton("❌ Start Over", callback_data="start_over")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Get the correct chat object
        if update.message:
            chat = update.message.chat
        else:
            chat = update.effective_chat
        
        await context.bot.send_message(
            chat_id=chat.id,
            text="🎉 **All done!** That's all the questions.\n\nWhat would you like to do?",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        return 'CONFIRMING'
    
    async def handle_confirmation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        if not query:
            return 'CONFIRMING'
            
        await query.answer()
        
        logger.info(f"Confirmation action: {query.data}")
        
        if query.data == "confirm_submit":
            # Submit the form
            logger.info(f"Starting form submission for user {update.effective_user.id}")
            responses = context.user_data.get('responses', {})
            user = update.effective_user
            
            if not responses:
                logger.error(f"No responses found for user {user.id}")
                await query.edit_message_text(
                    "❌ **Error!** No form data found. Please start over.",
                    parse_mode='Markdown'
                )
                return 'CONFIRMING'
            
            try:
                # Save response with error handling
                await self._safe_save_response(user.id, user.username or user.first_name, responses)
                logger.info(f"Response saved successfully for user {user.id}")
                
                await query.edit_message_text(
                    "✅ **Submission Complete!**\n\nThank you! We've received your request and will get back to you soon! 🚀",
                    parse_mode='Markdown'
                )
                
                # Send notification to admin (non-blocking)
                asyncio.create_task(self.send_admin_notification(context, user, responses))
                
                # Clean up user data
                context.user_data.clear()
                logger.info(f"Conversation ended for user {user.id}")
                return ConversationHandler.END
                
            except Exception as e:
                logger.error(f"Error in submission for user {user.id}: {e}")
                await query.edit_message_text(
                    "❌ **Error!** Something went wrong. Please try again.",
                    parse_mode='Markdown'
                )
                return 'CONFIRMING'
            
        elif query.data == "review_answers":
            # Show summary of answers
            responses = context.user_data['responses']
            summary = format_response_summary(responses)
            
            keyboard = [
                [InlineKeyboardButton("✅ Submit", callback_data="confirm_submit")],
                [InlineKeyboardButton("❌ Start Over", callback_data="start_over")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                f"📋 **Your Answers:**\n\n{summary}\n\nReady to submit?",
                reply_markup=reply_markup,
                parse_mode='Markdown'
            )
            return 'CONFIRMING'
            
        elif query.data == "start_over":
            # Restart the form
            await query.edit_message_text("🔄 Starting over...")
            context.user_data.clear()
            context.user_data['current_question'] = 0
            context.user_data['responses'] = {}
            context.user_data['in_conversation'] = True
            
            # Small delay for better UX
            await asyncio.sleep(1)
            
            # Ask the first question
            await self.ask_current_question(update, context)
            return 'COLLECTING'
        
        return 'CONFIRMING'
    
    async def _safe_save_response(self, user_id: int, username: str, responses: dict):
        """Safely save response with proper error handling."""
        try:
            save_response(user_id, username, responses)
        except Exception as e:
            logger.error(f"Failed to save response for user {user_id}: {e}")
            raise
    
    async def send_admin_notification(self, context: ContextTypes.DEFAULT_TYPE, user, responses):
        from config import ADMIN_CHAT_ID
        
        if ADMIN_CHAT_ID:
            admin_message = f"🔔 **New Service Request**\n\n"
            admin_message += f"**From:** {user.first_name}"
            if user.username:
                admin_message += f" (@{user.username})"
            admin_message += f"\n**User ID:** {user.id}\n\n"
            admin_message += format_response_summary(responses)
            
            try:
                await context.bot.send_message(
                    chat_id=ADMIN_CHAT_ID,
                    text=admin_message,
                    parse_mode='Markdown'
                )
                logger.info("Admin notification sent successfully")
            except Exception as e:
                logger.error(f"Failed to send admin notification: {e}")
        else:
            logger.warning("No admin chat ID configured")
    
    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        context.user_data.clear()
        await update.message.reply_text("❌ Form cancelled. Send any message to start again.")
        from telegram.ext import ConversationHandler
        return ConversationHandler.END

# Create bot instance
bot = ConversationalBot()