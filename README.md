# Telegram RAG Bot with LangChain

This project is a Retrieval-Augmented Generation (RAG) Telegram bot built with Python, [LangChain](https://github.com/hwchase17/langchain), and [aiogram](https://github.com/aiogram/aiogram). The bot indexes some sample text and answers user questions using OpenAI's GPT models.

## Features
- Indexes sample text using LangChain and FAISS
- Answers user questions via Telegram using OpenAI GPT
- Easy to extend with your own documents

## Setup

1. **Clone the repository**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   Create a `.env` file in the project root and set:
   - `TELEGRAM_TOKEN` — your bot token from BotFather.
   - `OPENAI_API_KEY` — your OpenAI API key.
   - `ADMIN_CHAT_ID` — Telegram user ID of the admin who should receive support requests.

4. **Run the bot**
   ```bash
   python bot.py
   ```

## Customizing Documents

By default, the bot can use JSON documents from `data/documents.json` loaded via `content_loader.py`.
You can edit `data/documents.json` to add your own texts (for example, product details, FAQs, etc.).

## License
MIT 