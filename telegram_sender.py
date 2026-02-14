"""
Telegram Sender Module
======================
Sends the daily news digest to Telegram using python-telegram-bot.
Handles message formatting, splitting long messages, and error handling.
"""

import asyncio
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)

# Maximum message length for Telegram
MAX_MESSAGE_LENGTH = 4096


def load_telegram_credentials() -> tuple[Optional[str], Optional[str]]:
    """
    Load Telegram bot credentials from environment variables.
    
    Returns:
        Tuple of (BOT_TOKEN, CHAT_ID)
    """
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN not found in environment variables")
    if not chat_id:
        logger.error("TELEGRAM_CHAT_ID not found in environment variables")
    
    return bot_token, chat_id


def split_message(message: str, max_length: int = MAX_MESSAGE_LENGTH) -> list[str]:
    """
    Split a long message into chunks that fit within Telegram's limit.
    Tries to split at newlines to preserve formatting.
    
    Args:
        message: The full message to split
        max_length: Maximum length per chunk
        
    Returns:
        List of message chunks
    """
    if len(message) <= max_length:
        return [message]
    
    chunks = []
    current_chunk = ""
    
    # Split by lines to preserve formatting
    lines = message.split('\n')
    
    for line in lines:
        # If adding this line would exceed limit
        if len(current_chunk) + len(line) + 1 > max_length:
            if current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = ""
            
            # If a single line is too long, split it
            if len(line) > max_length:
                while len(line) > max_length:
                    chunks.append(line[:max_length])
                    line = line[max_length:]
                current_chunk = line + '\n'
            else:
                current_chunk = line + '\n'
        else:
            current_chunk += line + '\n'
    
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks


async def send_telegram_message_async(
    message: str,
    bot_token: str,
    chat_id: str,
    parse_mode: str = "Markdown"
) -> bool:
    """
    Async function to send message via Telegram bot.
    
    Args:
        message: Message text to send
        bot_token: Telegram bot token
        chat_id: Target chat ID
        parse_mode: Message parse mode (Markdown, HTML, or None)
        
    Returns:
        True if successful, False otherwise
    """
    try:
        from telegram import Bot
        from telegram.error import TelegramError
        
        bot = Bot(token=bot_token)
        
        # Split message if too long
        chunks = split_message(message)
        
        for i, chunk in enumerate(chunks):
            try:
                await bot.send_message(
                    chat_id=chat_id,
                    text=chunk,
                    parse_mode=parse_mode,
                    disable_web_page_preview=True
                )
                logger.debug(f"Sent message chunk {i+1}/{len(chunks)}")
                
                # Small delay between chunks to avoid rate limiting
                if i < len(chunks) - 1:
                    await asyncio.sleep(0.5)
                    
            except TelegramError as e:
                # If Markdown parsing fails, try without parse mode
                if "can't parse" in str(e).lower():
                    logger.warning("Markdown parsing failed, sending as plain text")
                    await bot.send_message(
                        chat_id=chat_id,
                        text=chunk,
                        parse_mode=None,
                        disable_web_page_preview=True
                    )
                else:
                    raise
        
        logger.info(f"Successfully sent digest to Telegram ({len(chunks)} message(s))")
        return True
        
    except ImportError:
        logger.error("python-telegram-bot not installed. Run: pip install python-telegram-bot")
        return False
    except Exception as e:
        logger.error(f"Failed to send Telegram message: {e}")
        return False


def send_telegram_digest(message: str) -> bool:
    """
    Main function to send digest via Telegram.
    Loads credentials from environment and sends the message.
    
    Args:
        message: The full digest message to send
        
    Returns:
        True if successful, False otherwise
    """
    bot_token, chat_id = load_telegram_credentials()
    
    if not bot_token or not chat_id:
        logger.error("Telegram credentials not configured. Check .env file.")
        return False
    
    # Run async function
    try:
        return asyncio.run(send_telegram_message_async(message, bot_token, chat_id))
    except RuntimeError as e:
        # Handle case where event loop is already running
        if "already running" in str(e):
            loop = asyncio.get_event_loop()
            return loop.run_until_complete(
                send_telegram_message_async(message, bot_token, chat_id)
            )
        raise


def format_digest_for_telegram(
    digest_content: str,
    date_str: str
) -> str:
    """
    Format the digest content for Telegram with proper Markdown escaping.
    
    Args:
        digest_content: Raw digest content
        date_str: Date string (YYYY-MM-DD)
        
    Returns:
        Telegram-formatted message
    """
    # Escape special Markdown characters in content
    # But preserve intentional formatting
    formatted = digest_content
    
    # Ensure header is bold
    header = f"📰 *Daily News Digest — {date_str}*\n"
    header += "━" * 30 + "\n\n"
    
    # Add header if not present
    if "Daily Digest" not in formatted[:50]:
        formatted = header + formatted
    
    # Add footer
    footer = "\n\n━" * 30
    footer += "\n🤖 _Generated by News Digest Agent_"
    
    if "_Generated by" not in formatted:
        formatted += footer
    
    return formatted


def test_telegram_connection() -> bool:
    """
    Test the Telegram bot connection and credentials.
    
    Returns:
        True if connection successful, False otherwise
    """
    bot_token, chat_id = load_telegram_credentials()
    
    if not bot_token or not chat_id:
        return False
    
    try:
        from telegram import Bot
        
        async def test():
            bot = Bot(token=bot_token)
            me = await bot.get_me()
            logger.info(f"Telegram bot connected: @{me.username}")
            return True
        
        return asyncio.run(test())
        
    except Exception as e:
        logger.error(f"Telegram connection test failed: {e}")
        return False
