from nonebot import on_command
from nonebot.params import CommandArg
from nonebot.adapters import Message

from bot_common import rule,config

not_implement = on_command("__internal_no_impl" ,aliases=set(config.NO_IMPLEMENT) , rule=rule)

@not_implement.handle()
async def handle_not_implement():
    await not_implement.finish("该功能还未实现哦")
    
rule2 = on_command("rule2")

@rule2.handle()
async def handle_rule2(args: Message = CommandArg()):
    keyword = args.extract_plain_text().strip()
    await rule2.send("不论对方贫穷还是富贵，先进还是落后，%s你都不会违背誓言"%keyword)
