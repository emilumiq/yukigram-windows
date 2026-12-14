import asyncio
import os

from telegram import Bot
from telegram.constants import ParseMode


async def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        print("Telegram bot token secret not set; skipping channel post")
        return 0

    is_beta = os.environ.get("CHANNEL_TYPE") == "beta"
    chat_id = os.environ.get("TELEGRAM_CHANNEL", "")
    if not chat_id:
        raise SystemExit("TELEGRAM_CHANNEL repository variable not set")

    tag = os.environ.get("TAG", "")
    td_tag = os.environ.get("TD_TAG", "")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    base = f"https://github.com/{repo}/releases/download/{tag}"
    installer_name = os.environ.get("INSTALLER_NAME", "")
    portable_name = os.path.basename(os.environ.get("PORTABLE_PATH", ""))
    envelope_name = os.environ.get("ENVELOPE_NAME", "")

    kind = "beta" if is_beta else "release"
    lines = [
        f"<b>Yukigram {tag}</b>",
        "",
        f"#{kind} {tag} (based on Telegram Desktop {td_tag})",
        "",
        "<b>Downloads</b>",
        f"Installer: <a href='{base}/{installer_name}'>{installer_name}</a>",
        f"Portable: <a href='{base}/{portable_name}'>{portable_name}</a>",
    ]
    if envelope_name:
        lines.append(
            f"Update envelope: <a href='{base}/{envelope_name}'>{envelope_name}</a>"
        )

    bot = Bot(token)
    await bot.send_message(
        chat_id=chat_id,
        text="\n".join(lines),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )
    print(f"Posted to Telegram channel (#{kind} {tag})")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
