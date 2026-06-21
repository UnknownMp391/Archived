while True:
	f=input()
	e=f.encode("gb2312")
	g=repr(e)
	d=g[2:-1]
	print("\"",d,"\"",sep="")
