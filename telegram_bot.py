from config import config
from telegram import Bot
import asyncio

def send_notification(job_url: str, analysis_result: dict):
    try:
        bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
        
        score = analysis_result.get("score", "N/A")
        reason = analysis_result.get("reason", "No reason provided.")
        company = analysis_result.get("company", "Unknown Company")
        role = analysis_result.get("role", "Unknown Role")
        message = f"""
*🐦‍🔥 New Potential Job Match Found!*

*Company:* {company}
*Role:* {role}
*Score:* {score}/100 ☁️
*URL:* {job_url}

*Reason for the match 💭:* 

{reason}
"""
        asyncio.run(bot.send_message(
            chat_id=config.TELEGRAM_CHAT_ID,
            text=message,
            parse_mode="Markdown"
        ))
        print("Successfully sent notification to Telegram.")
    except Exception as e:
        print(f"Failed to send Telegram notification: {e}")

    
