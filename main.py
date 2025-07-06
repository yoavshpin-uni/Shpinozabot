import asyncio
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
import time

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

# Replace with your actual bot token
BOT_TOKEN = "7269901963:AAFSobXflrhA9i52SMhsKLF-IOAdzPYRpTg"
CHAT_ID = 702781188


# Define a few command handlers. These usually take two arguments: update and context.
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    print(f"User chat ID: {chat_id}")  # Prints in your terminal
    await update.message.reply_text(f"Your chat ID is: {chat_id}")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a message when the command /help is issued."""
    await update.message.reply_text("Help!")
async def days_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a message when the command /help is issued."""
    #Todo: understands why it prevents from other process to run while it's active
    #TODO: handle index out of range
    days = ["Dog Day", "Cat Day", "Hamburger Day"]
    i = 0
    while True:
        day = days[i % len(days)]
        await update.message.reply_text(days[i])
        i += 1
        await asyncio.sleep(5)


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Echoes the user message."""
    await update.message.reply_text(update.message.text)


async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Responds to unknown commands."""
    await update.message.reply_text("Sorry, I didn't understand that command.")






def main() -> None:
    """Start the bot."""
    # Create the Application and pass your bot's token.
    application = Application.builder().token(BOT_TOKEN).build()

    # Register handlers
    # Command handlers: for commands like /start, /help
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("days", days_command))

    # Message handlers: for regular text messages
    # filters.TEXT & ~filters.COMMAND means it processes any text that isn't a command
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, echo)
    )

    # Handler for unknown commands
    application.add_handler(MessageHandler(filters.COMMAND, unknown))


    # Run the bot until the user presses Ctrl-C
    logging.info("Bot is starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)
    logging.info("Bot has stopped.")





if __name__ == "__main__":
    main()
    days = ["Dog Day", "Cat Day", "Hamburger Day"]
