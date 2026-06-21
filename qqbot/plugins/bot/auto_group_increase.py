from nonebot import on_notice
from nonebot.adapters.onebot.v11 import Bot, Message, GroupMessageEvent, GroupDecreaseNoticeEvent, GroupIncreaseNoticeEvent, MessageSegment, Message, GroupMessageEvent

import bot_config
from bot_common import rule
import library.daily_sentence

auto_group_increase_text = """
欢迎来到群聊!我是群机器人小购尸
囚禁系列全部都在群精华里面
可以通过发送"/help"召唤我
群里人都很好相处的(点头)
最后送上一句金句: %s
"""
auto_group_increase_text = " " + auto_group_increase_text.strip()

auto_group_increase = on_notice(rule=rule)

@auto_group_increase.handle()
async def handle_auto_group_increase(bot: Bot, event: GroupIncreaseNoticeEvent):
    await auto_group_increase.finish(MessageSegment.at(event.user_id) + 
                                     MessageSegment.text(auto_group_increase_text%(library.daily_sentence.daily_sentence_get())))
