import numpy as np,cv2,os
from PIL import Image
fmp="10fps.mp4"
nmp=fmp.split('.')[0]
os.makedirs(nmp,exist_ok=True)
inpv=cv2.VideoCapture(fmp)

amp=1.15

index=0
while inpv.isOpened():
    ret,frame=inpv.read()
    if ret:
        frm=cv2.cvtColor(frame,cv2.COLOR_RGB2GRAY)
        total=0
        y=-1
        while y<63:
            y+=1
            x=-1
            while x<127:
                x+=1
                total+=int(frm[y][x])
        avg=round(int(total)/(128*64)*amp)
        img=Image.new('1',(128,64))
        y=-1
        while y<63:
            y+=1
            x=-1
            while x<127:
                x+=1
                if frm[y][x]>avg:
                    img.putpixel((x,y),1)
                else:
                    img.putpixel((x,y),0)
        img.save(nmp+"/%i.png"%index)
        index+=1
        print(index)
    else:
        break

inpv.release()
