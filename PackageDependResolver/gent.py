import random
ver=0
namekey="abcdefghijklmnopqrstuvwxyz"
def getn_(le):
	r=[]
	for i in range(le):
		r.append(random.choice(namekey))
	return ''.join(r)
used=[]
def getn(le=32,used=used):
	run=True
	while run:
		c=getn_(le)
		if c not in used:
			used.append(c)
			run=False
			break
	return c
rootpn=100
dpp=4
limi=80000
rootp=[]
for i in range(rootpn):
	rootp.append(getn())
lst={}
for rotp in rootp:
	lst[rotp]=[]
print(rootp)
while len(lst)<limi:
	dp=random.choice(list(lst.keys()))
	ls=[]
	for i in range(dpp):
		dn=getn()
		lst[dn]=[]
		ls.append(dn)
	lst[dp]=ls

form="%s:%s:%s:%s\n"
f=open("table","w")
ind=-1
for p in lst:
	ind+=1
	ff=form%(p,ver,','.join(lst[p]),ind)
	f.write(ff)
f.close()