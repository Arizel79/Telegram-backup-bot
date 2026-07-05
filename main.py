import asyncio
import os
import sys
import argparse
from pathlib import Path

from aiogram import Bot
from aiogram.types import FSInputFile
from aiogram.exceptions import TelegramAPIError

from loguru import logger
from pytimeparse2 import parse as parse_time
from dotenv import load_dotenv
from humanfriendly import format_timespan

load_dotenv()

LOGURU_LEVELS = ["TRACE", "DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL"]
LOGURU_LEVELS_STR = ", ".join(LOGURU_LEVELS)


def setup_logger(level: str):
    level_upper = level.upper()

    if level_upper not in LOGURU_LEVELS:
        print(f"Invalid logging level: {level}. Valid levels: {LOGURU_LEVELS_STR}")
        exit(1)

    logger.remove()

    logger.add(
        sys.stderr,
        format="{time} <level>{level:.1}</level> {message}",
        level=level_upper,
        colorize=True,
    )


async def send_files(
    bot: Bot, chat_id: int, thread_id: int | None, file_paths: list[Path]
) -> bool:
    all_success = True
    for file_path in file_paths:
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            all_success = False
            continue
        try:
            logger.info(f"Sending file {file_path.name}...")
            document = FSInputFile(path=file_path, filename=file_path.name)
            await bot.send_document(
                chat_id=chat_id, document=document, message_thread_id=thread_id
            )
            logger.success(f"File {file_path.name} sent successfully")
        except TelegramAPIError as e:
            logger.error(f"Telegram API error while sending {file_path.name}: {e}")
            all_success = False
        except Exception as e:
            logger.error(f"Unexpected error with {file_path.name}: {e}")
            all_success = False
    return all_success


async def main() -> None:
    parser = argparse.ArgumentParser(
        description="Send files to a Telegram chat, optionally on a schedule. Set environment variable TELEGRAM_BOT_TOKEN to Telegram bot token"
    )
    parser.add_argument(
        "--file",
        "-f",
        action="append",
        required=True,
        help="path to a file, can be used multiple times",
    )
    parser.add_argument(
        "--repeat",
        "-r",
        help="repeat interval (e.g., '1h30m', '2 days', '300s'). If omitted, files are sent only once",
    )
    parser.add_argument("--chat-id", required=True, help="Telegram chat ID")
    parser.add_argument(
        "--chat-thread-id",
        help="Telegram chat thread ID (for supergroups, optional)",
    )
    parser.add_argument(
        "--logging-level",
        "-l",
        default="INFO",
        help=f"logging level, available choices: {LOGURU_LEVELS_STR}",
    )
    args = parser.parse_args()

    setup_logger(args.logging_level)

    if not args.file:
        logger.error("At least one --file must be specified")
        sys.exit(1)

    file_paths = [Path(f) for f in args.file]

    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN environment variable is not set")
        sys.exit(1)

    try:
        chat_id = int(args.chat_id)
    except ValueError:
        logger.error(f"chat-id must be an integer, got '{args.chat_id}'")
        sys.exit(1)

    thread_id = None
    if args.chat_thread_id:
        try:
            thread_id = int(args.chat_thread_id)
        except ValueError:
            logger.error(
                f"chat-thread-id must be an integer, got '{args.chat_thread_id}'"
            )
            sys.exit(1)

    repeat_interval = None
    if args.repeat:
        parsed = parse_time(args.repeat)
        if parsed is None:
            logger.error(f"Unable to parse repeat time: '{args.repeat}'")
            sys.exit(1)
        repeat_interval = float(parsed)
        if repeat_interval <= 0:
            logger.error("Repeat interval must be positive")
            sys.exit(1)

    async with Bot(token=token) as bot:
        if repeat_interval is None:
            logger.debug("Running once")
            success = await send_files(bot, chat_id, thread_id, file_paths)
            if not success:
                sys.exit(1)
        else:
            repeat_interval_printable = (
                f"{format_timespan(repeat_interval)} ({repeat_interval} sec)"
            )
            logger.debug(f"Starting periodic sending every {repeat_interval_printable}")
            while True:
                await send_files(bot, chat_id, thread_id, file_paths)
                logger.info(f"Waiting {repeat_interval_printable} until next send...")
                await asyncio.sleep(repeat_interval)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("KeyboardInterrupt, quit")
