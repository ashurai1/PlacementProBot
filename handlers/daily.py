import random
import requests
import html
import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import track_usage
from utils import require_subscription

logger = logging.getLogger(__name__)

async def get_mcq_session_token(context: ContextTypes.DEFAULT_TYPE) -> str:
    token = context.bot_data.get('opentdb_token')
    if not token:
        try:
            res = requests.get("https://opentdb.com/api_token.php?command=request", timeout=10)
            data = res.json()
            if data["response_code"] == 0:
                token = data["token"]
                context.bot_data['opentdb_token'] = token
        except Exception as e:
            logger.error(f"Error getting token: {e}")
    return token

async def fetch_question(context: ContextTypes.DEFAULT_TYPE):
    token = await get_mcq_session_token(context)
    url = "https://opentdb.com/api.php?amount=1&category=18&type=multiple"
    if token:
        url += f"&token={token}"
        
    res = requests.get(url, timeout=10)
    data = res.json()
    
    if data["response_code"] == 4 and token:
        requests.get(f"https://opentdb.com/api_token.php?command=reset&token={token}")
        res = requests.get(url, timeout=10)
        data = res.json()

    if not data.get("results"):
        raise ValueError("No results from API")
        
    q_data = data["results"][0]
    question = html.unescape(q_data["question"])
    correct = html.unescape(q_data["correct_answer"])
    incorrects = [html.unescape(ans) for ans in q_data["incorrect_answers"]]
    
    options = incorrects + [correct]
    random.shuffle(options)
    
    correct_idx = options.index(correct)
    return question, options, correct_idx

async def send_new_mcq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        question, options, correct_idx = await fetch_question(context)
        
        msg = f"🧠 <b>Daily Tech MCQ</b> ✨\n\n<b>Q: {question}</b>\n"
        
        keyboard = []
        for i, opt in enumerate(options):
            cb_data = f"mcq_{correct_idx}_{i}"
            keyboard.append([InlineKeyboardButton(f"{chr(65+i)}) {opt}", callback_data=cb_data)])
            
        markup = InlineKeyboardMarkup(keyboard)
        context.user_data['last_mcq_options'] = options
        
        if update.message:
            await update.message.reply_text(msg, parse_mode="HTML", reply_markup=markup)
        else: 
            await update.callback_query.message.reply_text(msg, parse_mode="HTML", reply_markup=markup)
            
    except Exception as e:
        logger.error(f"Daily MCQ error: {e}")
        error_msg = "⚠️ <b>Oops!</b> Could not fetch a question right now."
        if update.message:
            await update.message.reply_text(error_msg, parse_mode="HTML")
        else:
            await update.callback_query.message.reply_text(error_msg, parse_mode="HTML")

@require_subscription
async def daily_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track_usage(update.effective_user.id)
    await send_new_mcq(update, context)

@require_subscription
async def mcq_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    track_usage(update.effective_user.id)
    
    data = query.data.split("_")
    correct_idx = int(data[1])
    chosen_idx = int(data[2])
    
    options = context.user_data.get('last_mcq_options', [])
    correct_text = options[correct_idx] if len(options) > correct_idx else f"Option {chr(65+correct_idx)}"
    
    if correct_idx == chosen_idx:
        feedback = "🎉 <b>Correct Answer!</b> Awesome!\n"
    else:
        feedback = f"❌ <b>Wrong Answer!</b> Correct was: <b>{correct_text}</b>\n"
        
    old_msg = query.message.text_html
    await query.edit_message_text(
        text=f"{old_msg}\n\n{feedback}\n⏳ <i>Loading next question...</i>",
        parse_mode="HTML"
    )
    
    await asyncio.sleep(1.5)
    await send_new_mcq(update, context)
