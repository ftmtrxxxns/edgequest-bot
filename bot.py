
import logging
import os

import asyncpg
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def post_init(application: Application) -> None:
    """Connect to PostgreSQL and create the player table."""
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("Missing DATABASE_URL environment variable.")

    # Support Railway connection URLs.
    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://", "postgresql://", 1
        )

    pool = await asyncpg.create_pool(
        dsn=database_url,
        min_size=1,
        max_size=5,
    )

    application.bot_data["db_pool"] = pool

    async with pool.acquire() as connection:
        await connection.execute("""
            CREATE TABLE IF NOT EXISTS players (
                telegram_user_id BIGINT PRIMARY KEY,
                username TEXT,
                xp INTEGER NOT NULL DEFAULT 0,
                pleasure_tokens INTEGER NOT NULL DEFAULT 0,
                level INTEGER NOT NULL DEFAULT 1,
                completed_challenges INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)

    logger.info("PostgreSQL connected and player table is ready.")


async def post_shutdown(application: Application) -> None:
    """Close the database connection pool cleanly."""
    pool = application.bot_data.get("db_pool")

    if pool:
        await pool.close()


async def get_or_create_player(update: Update, context):
    """Retrieve a player, creating their profile if needed."""
    user = update.effective_user
    pool = context.application.bot_data["db_pool"]

    async with pool.acquire() as connection:
        await connection.execute(
            """
            INSERT INTO players (
                telegram_user_id,
                username,
                xp,
                pleasure_tokens,
                level,
                completed_challenges
            )
            VALUES ($1, $2, 15, 0, 1, 2)
            ON CONFLICT (telegram_user_id)
            DO UPDATE SET
                username = EXCLUDED.username,
                updated_at = NOW()
            """,
            user.id,
            user.username,
        )

        player = await connection.fetchrow(
            """
            SELECT xp, pleasure_tokens, level, completed_challenges
            FROM players
            WHERE telegram_user_id = $1
            """,
            user.id,
        )

    return player


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    """Create or retrieve the player's profile."""
    player = await get_or_create_player(update, context)

    await update.message.reply_text(
        "Welcome to EdgeQuest!\n\n"
        "Your player profile is ready, and your progress is saved.\n\n"
        f"XP: {player['xp']}\n"
        f"Pleasure Tokens: {player['pleasure_tokens']}\n"
        f"Level: {player['level']}\n"
        f"Completed challenges: {player['completed_challenges']}\n\n"
        "Use /status to check your progress."
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    await update.message.reply_text(
        "EdgeQuest commands:\n\n"
        "/start - Open your player profile\n"
        "/help - Show available commands\n"
        "/status - Check your saved progress\n\n"
        "More game features are coming soon."
    )


async def status(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    player = await get_or_create_player(update, context)

    await update.message.reply_text(
        "Your EdgeQuest status\n\n"
        f"Level: {player['level']}\n"
        f"XP: {player['xp']}\n"
        f"Pleasure Tokens: {player['pleasure_tokens']}\n"
        f"Completed challenges: {player['completed_challenges']}\n\n"
        "Your profile is saved in the database."
    )


async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    logger.error(
        "An error occurred while processing an update:",
        exc_info=context.error,
    )


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")

    if not token:
        raise RuntimeError(
            "Missing TELEGRAM_BOT_TOKEN environment variable."
        )

    application = (
        Application.builder()
        .token(token)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("status", status))
    application.add_error_handler(error_handler)

    logger.info("EdgeQuest bot is starting...")
    application.run_polling()


if __name__ == "__main__":
    main()
