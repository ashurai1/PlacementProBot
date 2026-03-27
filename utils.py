import logging
from functools import wraps
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)

CHANNEL_USERNAME = "@CareerCrack_Official"
CHANNEL_LINK = "https://t.me/CareerCrack_Official"

def require_subscription(func):
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user_id = update.effective_user.id
        try:
            member = await context.bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
            if member.status in ['member', 'administrator', 'creator']:
                return await func(update, context, *args, **kwargs)
        except Exception as e:
            logger.error(f"Subscription check error: {e}")
            
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 Join Channel", url=CHANNEL_LINK)],
            [InlineKeyboardButton("✅ I have Joined", callback_data="check_sub")]
        ])
        msg = "🛑 <b>Access Restricted!</b>\n\nPlease join our official channel to use PlacementProBot."
        
        if update.callback_query:
            try:
                if update.callback_query.data != "check_sub":
                    await update.callback_query.edit_message_text(msg, parse_mode="HTML", reply_markup=markup)
            except Exception:
                pass
        elif update.message:
            await update.message.reply_text(msg, parse_mode="HTML", reply_markup=markup)
            
    return wrapper

async def check_sub_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = update.effective_user.id
    
    try:
        member = await context.bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        if member.status in ['member', 'administrator', 'creator']:
            await query.answer("✅ Verified!", show_alert=False)
            await query.edit_message_text("🎉 <b>Thank you for joining!</b>\n\nYou can now use the bot. Send /start or choose an option from the menu.", parse_mode="HTML")
            return
    except Exception as e:
        logger.error(f"Callback Sub check error: {e}")
        
    await query.answer("❌ You haven't joined yet! Please join the channel first.", show_alert=True)
