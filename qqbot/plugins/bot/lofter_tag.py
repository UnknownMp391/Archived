import json,urllib
from datetime import datetime

from nonebot import on_command
from nonebot.params import CommandArg
from nonebot.adapters import Message

from bot_common import rule

import library.lofterapi

with open("./lofterapi.json") as f:
    lft=library.lofterapi.LOFTERAPI(json.load(f)["account"])

def get_gap_str(a,now=None):# 假设a是一个时间戳，例如a = 1625567890
    # 将时间戳转换为datetime对象
    time_a = datetime.fromtimestamp(a)
    # 获取当前时间
    if not now:
        now = datetime.now()
    # 计算时间差
    time_difference = now - time_a
    # 格式化时间差为天、小时、分钟和秒
    days = time_difference.days
    hours, remainder = divmod(time_difference.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{days} 天, {hours} 小时, {minutes} 分钟, {seconds} 秒"

def get_tag_join(tag):
    lsp=lft.api_get("https://api.lofter.com/newsearch/tag.json?key=%s&offset=0&product=lofter-android-7.9.10"%urllib.parse.quote(tag))
    if lsp["data"]:
        dat=lsp["data"]
        if dat["hasResult"]:
            mjc=dat["tagRank"]["joinCount"]
            tgs=[]
            for stg in dat["tags"]:
                tgs.append((stg["tagName"],stg["joinCount"]))
            return mjc,tgs
        return 0,[]
    return 0,[]

def get_tag_sug(tag):
    lsp=lft.api_post("https://api.lofter.com/newsearch/sug.json?key=%s&product=lofter-android-7.9.10"%urllib.parse.quote(tag))
    if lsp["data"]:
        dat=lsp["data"]
        ts=[]
        ss=[]
        bs=[]
        for item in dat["items"]:
            match item["type"]:
                case 0:
                    ts.append([item["tagInfo"]["tagName"],item["tagInfo"]["joinCount"],item["recomReason"]])
                case 1:
                    ss.append([item["tagInfo"]["tagName"],item["recomReason"]])
                case 2:
                    pass#TODO blog
        return ts,ss,bs
    return [],[],[]

def lft_get_last_post(bid,bdm):
    lsp=lft.api_post("https://api.lofter.com/v2.0/blogHomePage.api?product=lofter-android-7.9.10",
                     "targetblogid=%i&supportposttypes=1,2,3,4,5,6&blogdomain=%s.lofter.com&offset=0&method=getPostLists&postdigestnew=1&returnData=1&limit=2&openFansVipPlan=0&checkpwd=1&needgetpoststat=1"%(bid,bdm))
    if lsp["response"]:
        post=lsp["response"]["posts"][0]
        rlst=post["post"]["modifyTime"]#time=value/1000
        lst=rlst/1000
        return lst
    return 0

def lft_get_coll_data(cid,bid,bdm):
    lsp=lft.api_post("https://api.lofter.com/v1.1/postCollection.api?product=lofter-android-7.9.10",
                     "blogdomain=%s.lofter.com&method=getCollectionSimple&offset=0&limit=2&collectionid=%i&blogid=%i&order=1"%(bdm,cid,bid))
    if lsp["response"]:
        col=lsp["response"]["collection"]
        return (
            col["createTime"]/1000,
            col["postCount"],
            col["lastPublishTime"]/1000,
            col["viewCount"],
            col["postCollectionHot"],
            col["subscribedCount"]
            )
    return 0,0,0,0,0,0
    #ctime,mtime,viewcount,hot,sub

def get_hsdm_gap_str():
    return get_gap_str(lft_get_last_post(0x31e1b653,"qiulinglian"))

def get_fszf_str():
    resp="""粉丝造反合集数据:
已造反时间:%s
文章数量:%i
距离上次更新:%s
合集预览量:%i
热度:%i
订阅数:%i"""
    now = datetime.now()
    ct,pc,mt,vc,hc,sc=lft_get_coll_data(21344511,1990353195,"unknownmp")
    cts=get_gap_str(ct,now)
    mts=get_gap_str(mt,now)
    return resp%(cts,pc,mts,vc,hc,sc)

hsdm_cmd=on_command("hsdm", rule=rule)

@hsdm_cmd.handle()
async def handle_hsdm(args: Message = CommandArg()):
    #await hsdm_cmd.finish("我都说了,不允许催更画扇了!")
    text = args.extract_plain_text().strip()
    if text and False:
        await hsdm_cmd.finish("%s"%get_hsdm_gap_str())
    else:
        await hsdm_cmd.finish("虽然我说过不允许催更画扇了,但是我想说你们亲爱的画扇已经 %s 没有更新了"%get_hsdm_gap_str())
   
tagjc_cmd=on_command("tagjc")

@tagjc_cmd.handle()
async def handle_tagjc(args: Message = CommandArg()):
    text = args.extract_plain_text().strip()
    if text:
        mjc,tgs=get_tag_join(text)
        resp=f"{text} tag目前有{mjc}人参加\n相关tag:"
        count=1
        for stn,sjc in tgs:
            resp+=f"\n{count}.{stn} {sjc}"
            count+=1
        if count==1:
            resp+="无相关tag"
        await tagjc_cmd.finish(resp)
    else:
        await tagjc_cmd.finish(f"请输入关键词!")

tagsug_cmd=on_command("tagsug")

@tagsug_cmd.handle()
async def handle_tagsug(args: Message = CommandArg()):
    text = args.extract_plain_text().strip()
    if text:
        tts,tss,tbs=get_tag_sug(text)
        resp="相关tag:"
        count=0
        for tn,tjc,rcr in tts:
            count+=1
            if rcr:
                rcs=rcr
            else:
                rcs=""
            resp+=f"\n{count}.{tn} {tjc} ({rcs})"
        resp+="\n相关搜索:"
        count=0
        for sn,rcr in tss:
            count+=1
            if rcr:
                rcs=rcr
            else:
                rcs=""
            resp+=f"\n{count}.{sn} ({rcs})"
        await tagsug_cmd.finish(resp)
    else:
        await tagsug_cmd.finish(f"请输入关键词!")

fszf_cmd=on_command("fszf", rule=rule)

@fszf_cmd.handle()
async def handle_fszf(args: Message = CommandArg()):
    await tagsug_cmd.finish("该指令已被管理员禁止");return
    text = args.extract_plain_text().strip()
    await fszf_cmd.finish(get_fszf_str())


