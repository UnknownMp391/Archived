import musicpy as mpy
basefreq=4
offest=0
bpm=0
#main
basenote=["C","D","E","F","G","A","B"]
basenotel=len(basenote)
getnote_cache={}
def getnote(n,f):
	key=(n,f)
	cache=getnote_cache
	if key in cache:
		return cache[(n,f)]
	else:
		note=mpy.note(n,f)
		cache[key]=note
		return note
def resolvechar(string):
	stringl=len(string)
	if string.startswith("."):
		freq=len(string[:-1])
		char=string[-1]
	elif string.endswith("."):
		freq=len(string[1:])
		char=string[0]
	else:
		freq=0
		char=string[0]
	char=int(char)
	char-=1
	char+=offest
	freq+=char//basenotel
	char%=basenotel
	char=basenote[char]
	freq+=basefreq
	return char,freq
def resolvestring(string,split="\n"):
	global basefreq,offest,bpm
	nresult=[]
	kresult=[]
	wresult=[]
	prew=0
	lw='4'
	for n in string.split(split):
		if not n or n.startswith("#"):pass
		elif n.startswith("/"):
			n=n[1:]
			n=int(n)
			offest=n
		elif n.startswith("@"):
			n=n[1:]
			n=int(n)
			bpm=n
		else:
			n=n.split(" ")
			if len(n)==1 or n[1]=='':
				n=[n[0],lw]
			w=n[1]
			n=n[0]
			lw=w
			ln=n
			if w.endswith("."):
				w=int(w[:-1])
				w=1/w
				w+=w/2
			else:
				w=1/float(w)
			if n=='0':
				wresult[-1]=wresult[-1]+w
			elif n=="-":
				kresult[-1]=kresult[-1]+w
				wresult[-1]=wresult[-1]+w
			else:
				ret=resolvechar(n)
				nresult.append(ret)
				kresult.append(w)
				wresult.append(w)
	return nresult,kresult,wresult

f=open("1.nte",encoding="utf-8")
c="\n".join(f.readlines())
f.close()
notesl=[]
if c:
	n,k,w=resolvestring(c)
	for i in n:
		notesl.append(getnote(*i))
tt=0
ii=1
for nn,kk,ww in zip(n,k,w):
	print(ii,tt,ww,nn,kk)
	tt+=ww
	ii+=1
wl=[1/8]*len(notesl)
target=mpy.chord(notesl,k,w)
mpy.play(target,bpm=bpm)
