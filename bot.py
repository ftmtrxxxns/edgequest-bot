
import logging
import os

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

# Basic logging so we can diagnose problems when the bot runs.
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Welcome the user to EdgeQuest."""
    await update.message.reply_text(
        "Welcome to EdgeQuest!\n\n"
        "Your bot connection is working.\n"
        "We're still setting up the game, so challenges "
        "and progress tracking aren't active yet.\n\n"
        "Use /help to see available commands."
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Show available commands."""
    await update.message.reply_text(
        "EdgeQuest commands:\n\n"
        "/start - Start the bot\n"
        "/help - Show this help message\n"
        "/status - Check the setup status\n\n"
        "More game commands will be added as we build."
    )


async def status(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Show the current setup status."""
    await update.message.reply_text(
        "EdgeQuest setup status\n\n"
        "Telegram connection: Working\n"
        "Challenge system: Not configured yet\n"
        "Progress tracking: Not configured yet\n"
        "Scheduled notifications: Not configured yet\n\n"
        "The game is not running yet."
    )


async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Log unexpected errors."""
    logger.error(
        "An error occurred while processing an update:",
        exc_info=context.error,
    )


def main() -> None:
    """Start the Telegram bot."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        raise RuntimeError(
            "Missing TELEGRAM_BOT_TOKEN environment variable."
        )

    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status))
    application.add_error_handler(error_handler)

    logger.info("EdgeQuest bot is starting...")

    application.run_polling()


if __name__ == "__main__":
    main()
