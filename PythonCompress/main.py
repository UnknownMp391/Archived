import zlib,gzip,bz2,lzma,base64
sep=256
f=open("input.py")
raw=f.read().encode("utf-8")
f.close()
zl=zlib.compress(raw)
gz=gzip.compress(raw)
bz2=bz2.compress(raw)
lz=lzma.compress(raw)
def prct(a,b):
    pr=a/b
    pr*=100
    o="%s%%"%round(pr,4)
    return o
rawl=len(raw)
zll=len(zl)
gzl=len(gz)
bz2l=len(bz2)
lzl=len(lz)
print("Raw length",rawl)
print("Zlib length",zll,prct(zll,rawl))
print("Gzip length",gzl,prct(gzl,rawl))
print("Bzip length",bz2l,prct(bz2l,rawl))
print("Lzma length",lzl,prct(lzl,rawl))
minl=min(rawl,zll,gzl,bz2l,lzl)
print("Min length",minl)
if minl==rawl:
    print("Raw best")
    comp=raw
    mask="exec(__import__(\"base64\").b85decode(b\"\"\"%s\"\"\".decode(\"utf-8\").replace(\"\\n\",\"\"))"
elif minl==zll:
    print("Zlib best")
    comp=zl
    mask="exec(__import__(\"zlib\").decompress(__import__(\"base64\").b85decode(b\"\"\"%s\"\"\".decode(\"utf-8\").replace(\"\\n\",\"\"))))"
elif minl==gzl:
    print("Gzip best")
    comp=gz
    mask="exec(__import__(\"gzip\").decompress(__import__(\"base64\").b85decode(b\"\"\"%s\"\"\".decode(\"utf-8\").replace(\"\\n\",\"\"))))"
elif minl==bz2l:
    print("Bzip best")
    comp=bz2
    mask="exec(__import__(\"bz2\").decompress(__import__(\"base64\").b85decode(b\"\"\"%s\"\"\".decode(\"utf-8\").replace(\"\\n\",\"\"))))"
elif minl==lzl:
    print("Lzma best")
    comp=lz
    mask="exec(__import__(\"lzma\").decompress(__import__(\"base64\").b85decode(rb\"\"\"%s\"\"\".decode(\"utf-8\").replace(\"\\n\",\"\"))))"
else:
    print("None best using raw")
    comp=raw
    mask="exec(__import__(\"base64\").b85decode(b\"\"\"%s\"\"\".decode(\"utf-8\").replace(\"\\n\",\"\"))"
b85=base64.b85encode(comp).decode("utf-8")
b85l=len(b85)
print("Base85 length",b85l,prct(b85l,minl),prct(b85l,rawl))
sepl=[]
if sep==0:sep=b85l
print("Sep length",sep)
for i in range(0,b85l,sep):sepl.append(b85[i:i+sep])
print("Split length",len(sepl))
sepd="\n".join(sepl)
sepdl=len(sepd)
output=mask%sepd
outputl=len(output)
bll=outputl-sepdl
print("Bootloader length",bll,prct(bll,sepdl))
print("Total length",outputl,prct(outputl,rawl))
f=open("output.py","w")
f.write(output)
f.close()
