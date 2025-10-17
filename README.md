# Job Alerts Project

This project helps you automate the process of finding relevant job offers based on your CV. It uses AI to analyze job descriptions from your emails, compares them to your CV, and sends you alerts for the most relevant opportunities.

## How it Works

1. **Email Fetching**: The script connects to your Gmail account and fetches unread emails that may contain job offers.
2. **Content Analysis**: It uses AI to parse the content of these emails, extracting relevant information about job descriptions, roles, and requirements.
3. **CV Matching**: The extracted job information is then compared against the content of your `cv.txt` file to find the most relevant job matches.
4. **Alerting**: Finally, the script sends a notification with the job details to your Telegram account via a Telegram Bot.

## Getting Started

### Prerequisites

* Python 3.x
* A Gmail account
* A Telegram account and a Telegram Bot token.
* A Groq API key.

### Setup & Configuration

1. **Clone the repository:**

    ```bash
    git clone <repository-url>
    cd job_alerts
    ```

2. **Install dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

3. **Create your CV file:**
    Create a file named `cv.txt` in the root of the project and paste your CV content into it. This file will be used to analyze your skills and experience to find suitable job offers.

4. **Configure Environment Variables:**
    Create a `.env` file in the root of the project and add the following variables:

    ```
    TELEGRAM_BOT_TOKEN=your_telegram_bot_token
    TELEGRAM_CHAT_ID=your_telegram_chat_id
    GROQ_API_KEY=your_groq_api_key
    DATABASE_URL="sqlite:///data/processed_jobs.db"
    ```

5. **Google API Credentials:**
    * Follow the instructions in the [Google API documentation](https://developers.google.com/gmail/api/quickstart/python) to enable the Gmail API and download your `credentials.json` file.
    * Run the `gmail_fetcher.py` script once to authorize the application. This will create a `token.json` file.

    ```bash
    python gmail_fetcher.py
    ```

### Running the application

To run the project as a Python script, execute the `main.py` file:

```bash
python main.py
```

The script will then start fetching and analyzing your emails for job alerts.
