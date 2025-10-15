# Project Plan: Personal AI Job Alert Agent

## 1. Project Goal

To create an autonomous AI agent that monitors a Gmail account for new job opportunities (specifically from LinkedIn), analyzes their relevance against a personal CV, and forwards only the most suitable matches to a Telegram account. The agent must be efficient, avoid duplicate notifications, and be deployable on Railway.

## 2. Core Technologies

- **Language:** Python 3.10+
- **AI Orchestration:** LangChain
- **LLM for Analysis:** Groq API (for speed and performance)
- **Input:** Gmail API
- **Output:** Telegram Bot API
- **CV Relevance Search:** Vector Embeddings (via a Sentence Transformer model)
- **Vector Database:** ChromaDB (local, file-based)
- **Duplicate Tracking:** SQLite (local, file-based)
- **Deployment:** Railway

## 3. Architecture Overview

The agent operates on a data flow designed for efficiency and robustness. It separates static knowledge (the CV) from transactional records (processed jobs).

```
                               +-----------------------------+
                               | Railway Persistent Volume   |
                               | (e.g., mounted at /data)    |
                               |                             |
                               |  [CV Vector Store]          |
                               |  [Processed Jobs DB]        |
                               +-----------------------------+
                                     ^               ^
                                     |               |
[Gmail] --> New Job --> [Agent] -------+               +-----> 1. Is this job URL in the DB?
                               |                             |
                               +-----> YES: Skip (Duplicate) |
                               |                             |
                               +-----> NO: New Job           |
                                       |                     |
                                       v                     |
                                       2. Analyze relevance using CV Vector Store
                                       |
                                       v
                                       3. If relevant, send to [Telegram]
                                       |
                                       v
                                       4. Add job URL to Processed Jobs DB
```

## 4. Data Persistence Strategy

To function correctly in a cloud environment like Railway, the agent's state must be persisted outside of the ephemeral container filesystem.

-   **CV Vector Store:**
    -   **Method:** The CV will be parsed, chunked, and converted into vector embeddings. These embeddings will be stored in a ChromaDB database.
    -   **Persistence:** The ChromaDB files will be saved to a dedicated directory (e.g., `/data/cv_store`). This directory will be mounted as a **Railway Volume** to ensure it persists across deployments and restarts.

-   **Processed Jobs Database:**
    -   **Method:** A SQLite database will be used to log a unique identifier (the job URL) for every job that is successfully processed.
    -   **Persistence:** The SQLite database file (e.g., `processed_jobs.db`) will also be stored in the main data directory (`/data/processed_jobs.db`), which is part of the same **Railway Volume**.

## 5. Component Breakdown (Python Modules)

-   **`main.py`**: The main entry point and orchestrator. It will initialize all services and run the main processing loop.

-   **`config.py`**: Centralized configuration. Will load API keys (Gmail, Groq, Telegram), Telegram Chat ID, and other settings from environment variables (`.env` file) to keep secrets out of the code.

-   **`gmail_fetcher.py`**:
    -   Handles connection and authentication with the Gmail API (OAuth2).
    -   Searches for unread emails matching specific criteria (e.g., from `linkedin.com`, subject "New job alert").
    -   Parses the email content to extract the core job description and the unique job URL.

-   **`database.py`**:
    -   Manages the SQLite database for tracking processed jobs.
    -   Provides functions: `add_job(job_url)` and `job_exists(job_url)`.

-   **`cv_processor.py`**:
    -   Responsible for creating and managing the CV vector store.
    -   Contains a one-time "indexing" function to read the CV (`cv.txt`), chunk it, create embeddings, and save them to ChromaDB.
    -   Provides a `find_relevant_cv_chunks(job_description)` function that takes a job description, embeds it, and returns the most similar sections from the CV.

-   **`analyzer.py`**:
    -   The core "brain" of the agent.
    -   Takes a job description and relevant CV chunks (from `cv_processor`).
    -   Constructs a detailed prompt for the Groq model to assess relevance, skills match, and experience fit.
    -   Parses the model's response to decide if the job is a good match and to generate a summary for the Telegram message.

-   **`telegram_bot.py`**:
    -   A simple client for the Telegram Bot API.
    -   Contains a function `send_notification(message)` to format and send the final job alert to the specified user/chat ID.

## 6. Development Steps

1.  **Setup & Dependencies:**
    -   Initialize project structure.
    -   Create `requirements.txt` with all necessary libraries (`google-api-python-client`, `langchain`, `groq`, `python-telegram-bot`, `chromadb`, `sentence-transformers`, etc.).
    -   Set up `.env` for API keys.

2.  **CV Processing:**
    -   Create `cv.txt`.
    -   Implement `cv_processor.py` to index the CV into a local ChromaDB store.

3.  **Duplicate Tracking:**
    -   Implement `database.py` to manage the SQLite database.

4.  **Core Logic:**
    -   Implement the `analyzer.py` to call the Groq API with a sample prompt.
    -   Implement `telegram_bot.py` and test sending a message.

5.  **Input & Orchestration:**
    -   Set up Gmail API credentials (this is often the most complex part).
    -   Implement `gmail_fetcher.py`.
    -   Tie everything together in `main.py`.

6.  **Testing & Refinement:**
    -   Run the agent locally.
    -   Refine prompts and analysis logic based on results.

7.  **Deployment:**
    -   Create a `Dockerfile` or configure Railway to use a Python buildpack.
    -   Set up a persistent Volume on Railway.
    -   Configure environment variables for the API keys in the Railway dashboard.
    -   Deploy the application.
