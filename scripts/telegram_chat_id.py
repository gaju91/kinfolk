# Finds your Telegram chat id, once, after you have messaged your bot.

# Config: settings
from kinfolk.config.env import env

# Lib: tools that know nothing about the pipeline
from kinfolk.lib.telegram import Telegram


def main() -> None:
    if not env.telegram_token:
        print("Set KINFOLK_TELEGRAM_TOKEN in .env first (from @BotFather).")
        return

    chats = Telegram(env.telegram_token).chat_ids()

    if not chats:
        print("No messages yet. Send your bot any message in Telegram, then run this again.")
        return

    for chat_id, name in chats.items():
        print(f"{chat_id}  {name}")

    print("\nPut yours in .env as KINFOLK_TELEGRAM_CHAT_ID=...")


if __name__ == "__main__":
    main()
