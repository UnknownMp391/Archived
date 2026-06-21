fs=[{'bin': [{'authlogin': [r'''print("Login to System!")
passwd=api.file.readall("/etc/passwd")
shadow=api.file.readall("/etc/shadow")
if passwd[0] and shadow[0]:
	passwd=passwd[1].split("\n")
	shadow=shadow[1].split("\n")
	while True:
		user=input("Username:")
		passd=input("Passwd:")
		ret=114514
		for l in range(len(passwd)):
			ll=passwd[l].split(":")
			ps=shadow[l]
			if user==ll[2] and passd==ps and not ps==" ":
				print("OK")
				ret=api.run(ll[5],pwd=ll[4],env={"user":ll[2],"group":ll[3],"path":"/bin"})
				break
		if ret==114514:
			print("Wrong")
else:
	print("Fatal error",passwd[1],shadow[1])

''',
						0,
						'root',
						'root',
						True,
						True,
						True,
						True,
						False,
						True,
						True,
						False,
						True],
		   'shell': [r'''print("Welcome to System,%s"%api.env["user"])
run=True
while run:
	try:
		rcmd=input(api.file.pwd+" $ ")
		cmd=rcmd.split(" ",1)
		if len(cmd)==1:
			cmd,argv=cmd[0],''
		else:
			cmd,argv=cmd
		if not cmd:pass
		elif cmd=="exit":
			run=False
		elif cmd=="export":
			args=argv.split(" ",1)
			if len(args)!=2:
				print("No enough arg")
			else:
				if args[0]=='':
					print("Name cannot ba none")
				else:
					api.env[args[0]]=args[1]
		else:
			ok=False
			for prefix in api.getenv("path").split(":"):
				ret=api.run(prefix+"/"+cmd,argv)
				ok=ret[0]
				if not ok:
					if ret[1]==0:
						errst=0
					if ret[1]==2:
						errst=1
						break
				else:
					break
			if not ok:
				if not errst:
					print("Command not found")
				else:
					print("Perm deiend")
	except KeyboardInterrupt:
		print()
''',
					 0,
					 'root',
					 'root',
					 True,
					 True,
					 False,
					 True,
					 False,
					 False,
					 True,
					 False,
					 False],"cat":["""ret=api.file.readall(api.argv)
if ret[0]:
	print(ret[1])
else:
	if ret[1]==0:
		print("File not found")
	else:
		print("Perm deiend")
""",0,'root','root',True,True,True,True,False,True,True,False,True],
"ls":["""ret=api.file.listdir(api.argv)
if ret[0]:
	for i in ret[1]:
		print(i)
else:
	if ret[1]==0:
		print("Dir not found")
	elif ret[1]==1:
		print("Perm deiend")
	else:
		print("It is not a dir")
""",0,'root','root',True,True,True,True,False,True,True,False,True]},
		  1,
		  'root',
		  'root',
		  True,
		  True,
		  True,
		  True,
		  False,
		  True,
		  True,
		  False,
		  True],
  'boot': [{'init': ['api.run("/bin/authlogin",{"user":"login","group":"login"})',
					 0,
					 'boot',
					 'boot',
					 True,
					 True,
					 True,
					 False,
					 False,
					 False,
					 False,
					 False,
					 False]
            ,"kernel":[r'''''',
					 0,
					 'boot',
					 'boot',
					 True,
					 True,
					 True,
					 False,
					 False,
					 False,
					 False,
					 False,
					 False]},
		   1,
		   'root',
		   'root',
		   True,
		   True,
		   True,
		   True,
		   False,
		   True,
		   True,
		   False,
		   True],
  'etc': [{'passwd': ['0:0:root:root:/root:/bin/shell\n'
					  '1:1:login:login:/var/login:/bin/authlogin\n'
					  '1000:1000:default:default:/home/default:/bin/shell',
					  0,
					  'login',
					  'login',
					  True,
					  True,
					  False,
					  True,
					  False,
					  False,
					  True,
					  False,
					  False],
		   'shadow': ['root\n \nDefault\n',
					  0,
					  'login',
					  'login',
					  True,
					  True,
					  False,
					  True,
					  False,
					  False,
					  True,
					  False,
					  False]},
		  1,
		  'root',
		  'root',
		  True,
		  True,
		  True,
		  True,
		  False,
		  True,
		  True,
		  False,
		  True],
  'home': [{'default': [{"helloworold":['Hello World',0,"default","default",True,True,False
										,True,True,False,True,True,False]},
						1,
						'default',
						'default',
						True,
						True,
						True,
						True,
						False,
						True,
						True,
						False,
						True]},
		   1,
		   'root',
		   'root',
		   True,
		   True,
		   True,
		   True,
		   False,
		   True,
		   True,
		   False,
		   True],
  'lib': [{},
		  1,
		  'root',
		  'root',
		  True,
		  True,
		  True,
		  True,
		  False,
		  True,
		  True,
		  False,
		  True],
  'root': [{},
		   1,
		   'root',
		   'root',
		   True,
		   True,
		   True,
		   True,
		   False,
		   True,
		   True,
		   False,
		   True],
  'var': [{'login': [{},
					 1,
					 'login',
					 'login',
					 True,
					 True,
					 False,
					 True,
					 False,
					 False,
					 True,
					 False,
					 False]},
		  1,
		  'root',
		  'root',
		  True,
		  True,
		  True,
		  True,
		  False,
		  True,
		  True,
		  False,
		  True]},
 1,
 'root',
 'root',
 True,
 True,
 True,
 True,
 False,
 True,
 True,
 False,
 True]
