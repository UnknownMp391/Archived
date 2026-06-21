from nonebot import on_notice, on_message, on_command
from nonebot.adapters.onebot.v11 import Bot, Message, GroupMessageEvent, MessageSegment, Message
from nonebot.params import CommandArg
from nonebot.log import logger
from nonebot import get_bot

import aioredis
import time

import bot_config
from bot_common import rule
import library.daily_sentence

# Redis 配置
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0
REDIS_NICK = "bot-a-cache-nickname"
REDIS_COUNT = "bot-a-auto-message-count"
REDIS_TIME = "bot-a-auto-message-time"

# 初始化 Redis 客户端
redis = None
bot = None

async def init_bot():
    try:
        global bot
        # 获取当前的 Bot 实例
        bot = get_bot()
        return bot
    except ValueError:
        # 如果没有可用的 Bot 实例
        return None

async def init_redis():
    global redis
    redis = await aioredis.from_url(f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}", encoding="utf-8")

async def get_nickname(qq_id):
    try:
        # 检查 Redis 缓存
        nickname = await redis.hget(REDIS_NICK,qq_id)
        if not nickname:
            user_info = await bot.call_api("get_stranger_info", user_id=qq_id)
            nickname = user_info.get("nickname", "未知昵称")
            await redis.hset(REDIS_NICK,qq_id,nickname)
        print(nickname)
        return nickname.decode("utf-8")
    except Exception as e:
        return "未知昵称"
    
auto_message_count = on_message(rule=rule)

@auto_message_count.handle()
async def handle_auto_message_count(bot: Bot, event: GroupMessageEvent):
    tim = time.time()
    if not redis:
        await init_redis()
    qq_id = event.user_id
    await redis.hincrby(REDIS_COUNT,qq_id)
    await redis.hset(REDIS_TIME,qq_id,tim)
    #count = int(await redis.hget(REDIS_COUNT,qq_id))
    #await auto_message_count.finish(f"{qq_id}: {count}")

whois=on_command("whois", aliases={}, rule=rule)

@whois.handle()
async def handle_whois(event: GroupMessageEvent, args: Message = CommandArg()):
    text = args.extract_plain_text().strip()
    qq_id = int(event.user_id)
    if not redis:
        await init_redis()
    await whois.finish("你的昵称:%s\n自机器人纪事以来消息条数: %s"%(await get_nickname(qq_id),int(await redis.hget(REDIS_COUNT,qq_id))))
