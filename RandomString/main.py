import random

tlen = 32
plen = 1

clen = tlen - plen

vchar = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
vnum = "0123456789"
vstr = vchar + vnum
vstr += "!@#$%^&*()'\"=_`:;?~|+-\\/[]{}<>"

ostr = ""

for i in range(plen):
	ostr += random.choice(vchar)

for i in range(clen):
	ostr += random.choice(vstr)

print(ostr)
