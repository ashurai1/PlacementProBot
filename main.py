import os
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, 
    CommandHandler, 
    MessageHandler, 
    CallbackQueryHandler,
    filters, 
    ConversationHandler,
    ContextTypes
)
from database.db import init_db
from utils import check_sub_callback
from handlers.start import start_command
from handlers.daily import daily_command, mcq_callback
from handlers.job import job_command, job_callback
from threading import Thread
from http.server import HTTPServer, BaseHTTPRequestHandler

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def global_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Exception while handling an update: {context.error}")

def run_dummy_server():
    port = int(os.environ.get("PORT", 10000))
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Bot is running!")
        def log_message(self, format, *args):
            pass # Disable HTTP server logs to keep console clean
            
    server = HTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()

def main():
    # Start dummy web server for Render health checks
    Thread(target=run_dummy_server, daemon=True).start()

    init_db()

    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        logger.error("BOT_TOKEN environment variable is not set!")
        return

    app = ApplicationBuilder().token(bot_token).build()

    app.add_handler(CommandHandler("start", start_command))
    
    app.add_handler(CommandHandler("daily", daily_command))
    app.add_handler(MessageHandler(filters.Regex("^🎯 Daily Question$"), daily_command))
    app.add_handler(CallbackQueryHandler(mcq_callback, pattern="^mcq_"))
    
    app.add_handler(CommandHandler("job", job_command))
    app.add_handler(MessageHandler(filters.Regex("^💼 Latest Jobs$"), job_command))
    app.add_handler(CallbackQueryHandler(job_callback, pattern="^job_page_"))
    
    app.add_handler(CallbackQueryHandler(check_sub_callback, pattern="^check_sub$"))

    app.add_error_handler(global_error_handler)

    logger.info("Bot is starting polling...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
