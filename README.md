# 🤖 LifeMate Telegram Bot

LifeMate is a Telegram productivity bot built with Python and MySQL. It helps users manage goals, daily plans, reminders, habits, and personal progress through Telegram.

## ✨ Features

* 🎯 Goal management
* 📅 Daily planning
* ⏰ Reminders
* 🔥 Habit tracking
* ⭐ User scoring system
* 💬 Motivational messages
* 🌐 Multi-language support

## 🛠️ Technologies

* Python
* pyTelegramBotAPI (Telebot)
* MySQL

## 📁 Project Structure

```text
├── main.py
├── DDL.py
├── DML.py
├── DQL.py
├── translate.py
├── Requirements.txt
└── README.md
```

* `main.py` - Main Telegram bot logic
* `DDL.py` - Database structure and table creation
* `DML.py` - Database insert, update, and delete operations
* `DQL.py` - Database queries
* `translate.py` - Translation-related functions
* `Requirements.txt` - Python dependencies

## ⚙️ Installation & Usage

### 1. Clone the repository

```bash
git clone https://github.com/pouyakhalili81/lifemate_bot_final.git
cd lifemate_bot_final
```

### 2. Install dependencies

```bash
pip install -r Requirements.txt
```

### 3. Configure the bot

Set your Telegram Bot Token and MySQL database credentials in the project configuration.

### 4. Run the bot

```bash
python main.py
```

## 🗄️ Database

LifeMate uses MySQL for storing user data, goals, tasks, habits, and related information.

Make sure MySQL is running and the required database is configured before starting the bot.

## 👨‍💻 Author

**Pouya Khalili**

GitHub: https://github.com/pouyakhalili81
