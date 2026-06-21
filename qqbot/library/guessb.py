import os,jieba
from . import config

data_dir=config.LYRICS_DATA
split_char="""\r(=|)"';:<>~`{}[]!@#$%^&*-_+,.。，\\/？0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ\n\n"""
split_target=" "
data={}

def split_data(string):
    string=string.strip()
    for i in split_char:
        string=string.replace(i,split_target)
    stpl=[]
    for i in string.split(split_target):
        j=i.strip()
        if j:
            if j not in stpl:
                #print("  ",repr(j))
                stpl.append(j)
    stp="".join(stpl)
    lst=jieba.lcut_for_search(stp)
    return lst

for file in os.listdir(data_dir):
    #print("Read",file)
    with open(os.path.join(data_dir,file)) as f:
        content=f.read()
        lst=split_data(content)
        if lst:
            #print("Add",len(lst))
            data[file]=lst
#print("Final",len(data))

def check(string,data=data):
    lst=split_data(string)
    counts={}
    for i in data:
        #print("Check",i)
        counts[i]=0
        for line in lst:
            if line in data[i]:
                counts[i]+=1
    mx=0
    res=[]
    for i in counts:
        cnt=counts[i]
        if cnt==mx:
            res.append(i)
        elif cnt>mx:
            res=[i]
            mx=cnt
    if mx:
        return res,mx,len(lst),counts
    else:
        return [],0,0,{}

if __name__ == "__main__":
    while True:
        print(check(input()))
