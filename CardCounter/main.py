with open("important.txt") as file:
    content=file.readlines()

card_dat=[]
serial_dat={}
#((a,b,c),(at,bt,ct),level,name)
cur_a=0
cur_b=0
cur_c=0

for raw_line in content:
    line=raw_line.strip("\n\r")
    if line:
        if line.startswith("\t\t\t"):
            t,level,name=line[3:].split(" ",2)
            print("Card",t,level,name)
            card_dat.append(((cur_a,cur_b,cur_c),
                             tuple(t.split("-",2)),
                             level,
                             name))
        elif line.startswith("\t\t#"):
            c,sa,rsb,rsc=line[3:].split(" ")
            cur_c=int(c)
            sb=int(rsb)
            sc=int(rsc)
            print("Switch c to",cur_c,"with",sa,sb,sc)
            serial_dat[(cur_a,cur_b,cur_c)]=(sa,sb,sc)
        elif line.startswith("\t#"):
            cur_b=int(line[2:])
            print("Switch b to",cur_b)     
        elif line.startswith("#"):
            cur_a=int(line[1:])
            print("Switch a to",cur_a)

def count_multi():
    print("Multi card:")
    count={}
    for card in card_dat:
        cpos,ctype,clevel,cname=card
        if ctype in count:
            count[ctype][0]+=1
        else:
            count[ctype]=[1,card]
    for key,value in count.items():
        count,card=value
        cpos,ctype,clevel,cname=card
        if count>1:
            print(count,"-".join(ctype),clevel,cname,"%i.%i.%i"%cpos)

def count_level(ta):
    print("Card level count for",ta)
    count={}
    total=0
    for card in card_dat:
        cpos,ctype,clevel,cname=card
        if ctype[0]==ta:
            total+=1
            if clevel in count:
                count[clevel]+=1
            else:
                count[clevel]=1
    print(total)
    for key,value in count.items():
        print("%s:%i %.4f%%"%(key,value,100*(value/total)))

count_level("MD")
count_level("TG")
