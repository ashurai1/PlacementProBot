import requests
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db import track_usage
from utils import require_subscription

logger = logging.getLogger(__name__)

import time

async def fetch_india_jobs(context: ContextTypes.DEFAULT_TYPE):
    now = time.time()
    # Cache for 1 hour to optimize API calls
    if 'india_jobs' in context.bot_data and 'india_jobs_time' in context.bot_data:
        if now - context.bot_data['india_jobs_time'] < 3600:
            return context.bot_data['india_jobs']

    response = requests.get("https://remotive.com/api/remote-jobs", timeout=20)
    response.raise_for_status()
    data = response.json()
    
    india_jobs = []
    for j in data.get("jobs", []):
        loc = str(j.get("candidate_required_location", "")).lower()
        if "india" in loc or "anywhere" in loc or "worldwide" in loc:
            india_jobs.append(j)

    context.bot_data['india_jobs'] = india_jobs
    context.bot_data['india_jobs_time'] = now
    return india_jobs

async def get_jobs_text_and_keyboard(page: int, context: ContextTypes.DEFAULT_TYPE):
    try:
        all_jobs = await fetch_india_jobs(context)
        
        start_idx = page * 5
        end_idx = start_idx + 5
        jobs = all_jobs[start_idx:end_idx]
        
        if not jobs:
            return "🚫 <b>No more jobs found!</b>", None
            
        msg = f"💼 <b>Top Remote Jobs in India (Page {page+1})</b> 🇮🇳🚀\n"
        keyboard = []
        for job in jobs:
            title = job.get("title", "Unknown Role")
            company = job.get("company_name", "Unknown Company")
            url = job.get("url", "")
            loc = job.get("candidate_required_location", "")
            
            msg += f"\n🏢 <b>{company}</b>\n👨‍💻 <i>{title}</i>\n📍 <i>{loc}</i>\n"
            if url:
                keyboard.append([InlineKeyboardButton(f"🚀 Apply: {company}", url=url)])

        nav_buttons = []
        if page > 0:
            nav_buttons.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"job_page_{page-1}"))
        if end_idx < len(all_jobs):
            nav_buttons.append(InlineKeyboardButton("Next ➡️", callback_data=f"job_page_{page+1}"))
            
        if nav_buttons:
            keyboard.append(nav_buttons)

        return msg, InlineKeyboardMarkup(keyboard) if keyboard else None
    except Exception as e:
        logger.error(f"Job API fetch error: {e}")
        return "⚠️ <b>Could not fetch jobs right now.</b>", None

@require_subscription
async def job_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track_usage(update.effective_user.id)
    msg, markup = await get_jobs_text_and_keyboard(0, context)
    await update.message.reply_text(msg, parse_mode="HTML", reply_markup=markup, disable_web_page_preview=True)

@require_subscription
async def job_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    track_usage(update.effective_user.id)
    
    try:
        page = int(query.data.split("_")[2])
        msg, markup = await get_jobs_text_and_keyboard(page, context)
        await query.edit_message_text(msg, parse_mode="HTML", reply_markup=markup, disable_web_page_preview=True)
    except Exception as e:
        logger.error(f"Job callback error: {e}")
