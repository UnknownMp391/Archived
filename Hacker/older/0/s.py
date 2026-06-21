import socket,base64,threading,os,tkinter,sys
def _msg(msg,title):
	tk=tkinter.Tk()
	tk.title(title)
	label=tkinter.Label(text=msg,anchor=tkinter.NW)
	label.pack(fill=tkinter.BOTH,expand=True)
	tk.mainloop()
def msg(msg,title='Message'):
	threading.Thread(target=_msg,args=(msg,title)).start()
print('Start main')
run=True
try:
	s=socket.socket()
	arpt=("",1306)
	#msg(str(arpt),'Debug')
	s.bind(arpt)
	s.listen()
	print("Start Listening "+str(arpt))
	while run:
		tcs=s.accept()
		addr=tcs[1]
		cs=tcs[0]
		print('Get a connect:'+str(addr))
		srun=True
		cmd=''
		buf=b''
		tbuf=b''
		target=''
		try:
			while srun:
				tbuf=cs.recv(1)
				try:
					while tbuf:
						print("Read:"+tbuf.decode('utf-8'))
						buf+=tbuf
						cs.settimeout(0.5)
						tbuf=cs.recv(1)
						cs.settimeout(None)
				except socket.timeout:cs.settimeout(None)
				except ConnectionResetError:break
				if buf:
					print('Byte is:'+buf.decode('utf-8'))
					try:
						cmd=base64.b64decode(buf).decode('utf-8')
					except:
						print('Error')
					print('Command is:'+cmd)
					if cmd=='close':
						cs.send(b'ok')
						cs.close()
						s.close()
						sys.exit()
					elif cmd=='exit':
						cs.close()
						break
					elif cmd.startswith('system$'):
						target=cmd.split('$',1)[1]
						os.system(target)
					elif cmd.startswith('system1$'):
						target=cmd.split('$',1)[1]
						os.system(target)
					elif cmd.startswith('msg$'):
						target=cmd.split('$',1)[1]
						msg(target)
					elif cmd.startswith('file'):
						cs.send(b'ok$'+os.getcwd().encode("utf-8"))
						buf=b''
						tbuf=b''
						target=''
						while True:
							tbuf=cs.recv(1)
							try:
								while tbuf:
									print("Read:"+tbuf.decode('utf-8'))
									buf+=tbuf
									cs.settimeout(0.5)
									tbuf=cs.recv(1)
									cs.settimeout(None)
							except socket.timeout:cs.settimeout(None)
							except ConnectionResetError:break
							if buf:
								print('Byte is:'+buf.decode('utf-8'))
								try:
									cmd=base64.b64decode(buf).decode('utf-8')
								except:
									print('Error')
								print('Command is:'+cmd)
								if cmd:
									if cmd=='exit':
										break
									elif cmd=="pwd":
										cs.sendall(b"ok$"+os.getcwd().encode("utf-8"))
									elif cmd.startswith("chdir$"):
										cmd=cmd.split("$",1)
										try:os.chdir(cmd[1])
										except Exception as e:
											cs.sendall(b"fail$")
											print(str(e))
										else:
											cs.sendall(b"ok$"+os.getcwd().encode("utf-8"))
									elif cmd=='list':
										cs.sendall(b"ok$"+os.listdir())
									elif cmd.startswith("list$"):
										cs.sendall(b"ok$"+os.listdir(cmd.split("$",1)[1]))
									elif cmd.startswith("remove$"):
										cs.sendall(b"ok")
					cs.send(b'ok')
					buf=b''
					tbuf=b''
					target=''
		except:raise
		finally:
			cs.close()
except:raise
finally:
	s.close()
