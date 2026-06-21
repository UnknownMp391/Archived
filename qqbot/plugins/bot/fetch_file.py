import os
import urllib.parse

from nonebot import on_command
from nonebot.params import CommandArg, ArgPlainText
from nonebot.adapters import Message
from nonebot.adapters.onebot.v11 import Bot, Event
from nonebot.typing import T_State

from bot_common import rule

search_root = "/home/alist/data/BL/"

def search_files_by_keyword(keyword: str):
    # 搜索逻辑，这里以当前目录为例
    result = []
    for root, dirs, files in os.walk(search_root):
        for file in files:
            if keyword in file:
                result.append((file,os.path.join(root, file)))
    return result

search_file = on_command("fetch", rule=rule)

@search_file.handle()
async def handle_first_receive(bot: Bot, state: T_State, args: Message = CommandArg()):
    keyword = args.extract_plain_text().strip()
    if keyword:
        # 搜索文件
        files = search_files_by_keyword(keyword)
        if not files:
            await search_file.finish(f"未找到包含关键词 '{keyword}' 的文件")
        
        msg = "找到以下文件:"
        for idx, file in enumerate(files):
            msg += f"\n{idx + 1}. {file[0]}"
        await search_file.send(msg)
        state["files"] = files
    else:
        await search_file.finish(f"请输入关键词!")
        
@search_file.got("file_idx", prompt="请输入文件序号(发送其他内容取消):")
async def handle_file_selection(bot: Bot, event: Event, state: T_State, index: str = ArgPlainText("file_idx")):
    files = state["files"]
    try:
        idx = int(index) - 1
        if 0 <= idx < len(files):
            selected_file,selected_path = files[idx]
            await search_file.send(f"你选择的文件是: {selected_file}")
            await bot.call_api("upload_group_file", group_id=event.group_id, file=f"file://{urllib.parse.quote(selected_path)}", name=selected_file)
            await search_file.finish("上传已发起")
        else:
            await search_file.finish("无效的序号，请重新输入:")
    except ValueError:
        await search_file.finish("已放弃")
