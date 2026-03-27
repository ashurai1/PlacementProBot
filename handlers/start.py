from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ContextTypes
from database.db import track_usage

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track_usage(update.effective_user.id)
    
    keyboard = [
        [KeyboardButton("🎯 Daily Question"), KeyboardButton("💼 Latest Jobs")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)
    
    welcome_text = (
        "👋 Welcome to <b>PlacementProBot</b>! Your ultimate placement preparation assistant 🚀\n\n"
        "Choose an option below or use commands:\n"
        "🔹 /start - Show this menu\n"
        "🔹 /daily - Get a random tech MCQ\n"
        "🔹 /job - Fetch latest remote job openings"
    )
    await update.message.reply_text(welcome_text, parse_mode="HTML", reply_markup=reply_markup)
