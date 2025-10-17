# Feature Upgrade: Adding Company and Role

Congratulations on getting the full agent working! This is a huge milestone.

Adding the company name and role to the notification is an excellent idea that will make the alerts much more useful. This is a simple upgrade that requires changes in only two files.

---

### Step 1: Update the Analyzer (`analyzer.py`)

First, we need to tell the AI to extract this new information. We only need to change our Pydantic model (`JobAnalysis`). The prompt and parser will automatically adapt to this change because they are linked to it.

**In `analyzer.py`, update your `JobAnalysis` class to look like this:**

```python
class JobAnalysis(BaseModel):
    is_match: bool = Field(description="True if the job is a good match for the CV, False otherwise.")
    score: int = Field(description="A score from 0 to 100 indicating the match quality.")
    reason: str = Field(description="A detailed, concise explanation of why the job is or is not a good match, citing specific skills and experiences from the CV.")
    # ADD THESE TWO NEW FIELDS
    company: str = Field(description="The name of the company hiring for the role.")
    role: str = Field(description="The title of the job role, e.g., 'Senior Software Engineer'.")
```

That's the only change needed in `analyzer.py`. The LLM will now automatically try to fill in these new fields.

---

### Step 2: Update the Telegram Notifier (`telegram_bot.py`)

Next, we need to add the new information to the message we send. 

**In `telegram_bot.py`, update the `send_notification` function to look like this:**

```python
import asyncio
from telegram import Bot
from config import config

def send_notification(job_url: str, analysis_result: dict):
    try:
        bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
        
        # Get all the data from the analysis result
        # Using .get() with a default value is safer in case the LLM fails to provide a field
        score = analysis_result.get("score", "N/A")
        reason = analysis_result.get("reason", "No reason provided.")
        company = analysis_result.get("company", "Unknown Company")
        role = analysis_result.get("role", "Unknown Role")
        
        # Add the new fields to the message format
        message = f"""
*New Potential Job Match Found!*

*Company:* {company}
*Role:* {role}
*Score:* {score}/100
*URL:* {job_url}

*Reason:*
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
```

---

### Final Test

1.  Make these changes to `analyzer.py` and `telegram_bot.py`.
2.  Delete your `processed_jobs.db` file.
3.  Run `python main.py`.

You should now receive Telegram notifications that include the Company and Role!