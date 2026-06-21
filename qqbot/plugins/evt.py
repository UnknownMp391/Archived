from nonebot import get_driver
from nonebot.adapters.onebot.v11 import Bot
from fastapi import FastAPI, Request
from nonebot.log import logger

# 设置默认群号
DEFAULT_GROUP_ID = 603183391  # 替换为你的群号

# 获取 Nonebot2 内置 FastAPI 实例
app: FastAPI = get_driver().server_app

@app.post("/api/send_message")
async def send_message(request: Request):
    data = await request.json()
    message = data.get("message", "测试消息")
    group_id = data.get("group_id", DEFAULT_GROUP_ID)  # 使用默认群号

    # 获取 Bot 实例
    bot = list(get_driver().bots.values())[0]  # 取第一个 bot 实例
    if bot:
        await bot.send_group_msg(group_id=int(group_id), message=message)
        logger.info(f"发送消息到群 {group_id}: {message}")
        return {"status": "success", "message": f"消息已发送到群 {group_id}"}
    
    return {"status": "error", "message": "机器人未连接"}

