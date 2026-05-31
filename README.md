# FastTrip AI Telegram Bot 🌍

A micro-SaaS AI travel planner that lives in Telegram. It helps users plan 48-hour trips and provides a one-click Google Maps route after a $15 payment.

## Features
- **AI-Powered Itineraries**: Tailored 2-day plans using GPT-4o.
- **One-Click Navigation**: Automatically generates a Google Maps Directions URL using robust regex extraction and `quote_plus` encoding.
- **Real Payments**: Supports Telegram Invoices (Stripe, SBP, etc.).
- **Asynchronous Architecture**: Built with `aiogram 3.x` and `AsyncOpenAI` for high performance and non-blocking operations.

## Setup Instructions

### 1. Requirements
- Python 3.10+
- Telegram Bot Token (from [@BotFather](https://t.me/BotFather))
- OpenAI API Key
- (Optional) Payment Provider Token for real transactions.

### 2. Installation
```bash
pip install -r requirements.txt
```

### 3. Configuration
Copy `.env.example` to `.env` and fill in your credentials:
```bash
cp .env.example .env
```

### 4. Running the Bot
```bash
python3 bot.py
```

## How it works
1. **Input**: User provides City, Traveler Type, and Interests.
2. **Payment**: Bot sends an Invoice for $15.
3. **Generation**: Upon successful payment, the bot calls OpenAI asynchronously.
4. **Delivery**: The bot parses the response, extracts the route using `[ROUTE]` tags, and presents a "Open in Google Maps" button.

## Development
Run tests to verify the planner logic:
```bash
python3 test_planner_mock.py
```
