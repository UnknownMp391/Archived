import os,sys
configp="local/"
pj=os.path.join
repof=open(pj(configp,"repo"))
repor=repof.read().split("\n")
repof.close()
repop=repor[0]
#print(repor)
del repor[0]
table={}
for repo in repor:
	if repo:
		cta={}
		srpcf=open(pj(repop,repo,"table"))
		srpcr=srpcf.read()
		srpcf.close()
		#print(srpcr)
		for l in srpcr.split("\n"):
			l=l.strip()
			if l:
				lr=l.split(":")
				#print(lr)
				cs=[lr[1],[],lr[3]]
				deps=lr[2].split(",")
				if len(deps)!=0:
					if deps[0]:
						cs[1]=deps
				cta[lr[0]]=cs
		table[repo]=cta
def checkpkg(name,ta=table):
	for rtn in ta:
		rt=ta[rtn]
		if name in rt:
			return True
	return False
def getinf(name,ta):
	for rtn in ta:
		rt=ta[rtn]
		if name in rt:
			return True,rt[name]
	return False
print("Checking depends...")
for ertn in table:
	ert=table[ertn]
	for pkg in ert:
		if ert[pkg][1]:
			for dep in ert[pkg][1]:
				ret=True
				cr=checkpkg(dep)
				ret=ret and cr
				if not ret:
					print("Package %s has depend problems"%pkg)
print("Done")
def installreslove(name,ta=table):
	ret=checkpkg(name)
	if ret:
		nadep=[name]
		nipkg=[name]
		while nadep:
			cadep=nadep[0]
			del nadep[0]
			ret,inf=getinf(cadep,ta)
			if ret:
				cddeps=inf[1]
				for cddep in cddeps:
					nadep.append(cddep)
					nipkg.append(cddep)
			else:
				print("Fetch %s failed"%cadep)
				return False,[]
		return True,nipkg
	else:
		print("Cannot find %s"%name)
		return False,[]
r=installreslove("wqnohnbwylijhxmagrhayafpwhflimzw")
print(r,len(r[1]))