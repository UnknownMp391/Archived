from nonebot import on_command

from bot_common import rule
import library.daily_sentence

daily_sentence=on_command("daily_sentence", aliases={"金句","每日一言"}, rule=rule)

@daily_sentence.handle()
async def handle_daily_sentence():
    await daily_sentence.finish(library.daily_sentence.daily_sentence_get())
