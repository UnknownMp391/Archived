from nonebot import on_command
from nonebot.params import CommandArg
from nonebot.adapters import Message

from bot_common import rule
import library.daily_sentence

help_cmd=on_command("help", rule=rule)

@help_cmd.handle()
async def handle_help(args: Message = CommandArg()):
    text = args.extract_plain_text().strip()
    if text:
        pass
    else:
        await help_cmd.finish("""机器人功能:
/help:显示帮助内容
/fetch [关键字]:查找文件
/每日一言:每日一言(原"金句",旧的 /金句 指令仍然可以使用)
/hsdm:查询画扇多久没更新了
/fszf:查询粉丝造反合集数据
/tagjc [关键字]:查询关键字tag热度
/tagsug [关键字]:查询与关键字相关tag
%s"""%library.daily_sentence.daily_sentence_get())

"""机器人功能:
/help:显示帮助内容
/fetch [关键字]:查找文件
/金句:金句一句
/hsdm:查询画扇多久没更新了
/fszf:查询粉丝造反合集数据
/cgcb 或者 /cgc:使用歌词猜歌名(V2算法)
/cgca:使用歌词猜歌名(V1算法)
/rulea [关键字]:使用生成模板一生成文字
/tagjc [关键字]:查询关键字tag热度
/tagsug [关键字]:查询与关键字相关tag
没了....更多功能请@UnknownMp
Power by LiteLoaderQQNT LLOneBot and NoneBot
Run on Python and Debian GNU/systemd/Linux
%s"""
