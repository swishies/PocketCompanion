"""Original pixel artwork for Pocket Companion. Coordinates are on the game's art grid."""
from pathlib import Path
import random,math,struct,zlib,binascii
ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/"PocketCompanion/Art"
PROOF=ROOT/"test/graphics"
PROOF.mkdir(exist_ok=True)
def rgb(c):
    if isinstance(c,bytes):return c
    if isinstance(c,str):
        return bytes.fromhex(c)+ (b"\xff" if len(c)==6 else b"")
    return bytes(c) if len(c)==4 else bytes(c)+b"\xff"
def mix(a,b,t):
    return bytes(round(u*(1-t)+v*t) for u,v in zip(rgb(a),rgb(b)))
class Pixel:
    def __init__(self,w,h,base="00000000"):
        self.w,self.h=w,h
        self.data=[[rgb(base)]*w for _ in range(h)]
    def dot(self,x,y,c):
        if 0<=x<self.w and 0<=y<self.h:self.data[y][x]=rgb(c)
    def rect(self,x,y,w,h,c):
        for j in range(y,y+h):
            for i in range(x,x+w):self.dot(i,j,c)
    def line(self,a,b,c,thick=1):
        x,y=a;dx=b[0]-x;dy=b[1]-y;n=max(1,abs(dx),abs(dy))
        for i in range(n+1):self.rect(x+round(dx*i/n),y+round(dy*i/n),thick,thick,c)
    def poly(self,c,*points):
        if isinstance(points[0],int):points=list(zip(points[::2],points[1::2]))
        edges=list(zip(points,points[1:]+points[:1]))
        for y in range(min(p[1] for p in points),max(p[1] for p in points)+1):
            xs=[]
            for (x0,y0),(x1,y1) in edges:
                if min(y0,y1)<=y<max(y0,y1):xs.append(x0+(x1-x0)*(y-y0)/(y1-y0))
            xs.sort()
            for a,b in zip(xs[::2],xs[1::2]):
                for i in range(math.ceil(a),math.floor(b)+1):self.dot(i,y,c)
        for a,b in edges:self.line(a,b,c)
    def oval(self,x,y,rx,ry,c):
        for j in range(-ry,ry+1):
            dx=int(rx*math.sqrt(max(0,1-(j/(ry+.22))**2))+.18)
            self.rect(x-dx,y+j,dx*2+1,1,c)
    def glow(self,x,y,r,c,opacity):
        for i in range(max(0,x-r),min(x+r+1,self.w)):
            for j in range(max(0,y-r),min(y+r+1,self.h)):
                t=math.hypot(x-i,y-j)/r
                if t<1:self.dot(i,j,mix(self.data[j][i],c,opacity*(1-t)**2))
    def mirror(self):
        for row in self.data:
            for i in range(self.w//2):
                if row[i][3]:row[-1-i]=row[i]
    def paste(self,p,x,y,scale=1):
        for j,row in enumerate(p.data):
            for i,v in enumerate(row):
                if v[3]:self.rect(x+i*scale,y+j*scale,scale,scale,v)
    def save(self,name,power=1,asset=True):
        rows=[b"".join(p*power for p in row) for row in self.data for _ in range(power)]
        w,h=self.w*power,self.h*power
        if asset:
            assert w&(w-1)==0 and h&(h-1)==0
            a=b"".join(rows[::-1])
            data=bytearray(a)
            data[0::4]=a[2::4];data[2::4]=a[0::4]
            (ART/(name+".tga")).write_bytes(struct.pack("<BBBHHBHHHHBB",0,0,2,0,0,0,0,0,w,h,32,8)+data)
        def chunk(tag,body):
            return struct.pack(">I",len(body))+tag+body+struct.pack(">I",binascii.crc32(tag+body)&0xffffffff)
        out=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(b"\0"+row for row in rows),9))+chunk(b"IEND",b"")
        (PROOF/(name+".png")).write_bytes(out)

def star(p,x,y,r,light="fff7be",core="fffdf1"):
    p.line((x-r+1,y),(x+r-1,y),light)
    p.line((x,y-r),(x,y+r),light)
    if r>=3:p.rect(x-1,y-1,3,3,light)
    p.dot(x,y,core)

def meadow():
    p=Pixel(256,128); R=random.Random(113)
    stops=[(0,"231849"),(15,"46327d"),(32,"9761b2"),(48,"ed899d"),(58,"ffbd8d"),(78,"5980a6"),(100,"326e77"),(127,"172946")]
    for (y,c),(z,b) in zip(stops,stops[1:]):
        for j in range(y,z+1):
            p.rect(0,j,256,1,mix(c,b,(j-y)/(z-y)))
    p.glow(152,27,43,"ffb5ad",.72)
    for _ in range(118):
        x,y=R.randrange(192),R.randrange(40)
        p.dot(x,y,R.choice(["b587d2","a8b3fc","f9cdde","fff0c2"]))
    for x,y in [(29,20),(52,9),(122,13),(96,29),(175,9),(68,31),(79,16),(16,6)]:
        star(p,x,y,2)
    p.oval(151,24,11,11,"ffe4ac")
    p.oval(151,23,10,10,"fff3cd")
    for x,y,r in [(146,21,2),(152,30,1),(156,20,1),(149,17,1)]:
        p.oval(x,y,r,r,"ffe9bd")
    for x,y,w in [(11,26,28),(38,35,34),(67,39,23),(121,32,27),(159,35,28),(187,25,23),(103,44,26)]:
        for i in range(7):
            d=R.randint(-w,w);h=R.randint(2,6)
            c=mix("e28bcc","ffe4c1",R.uniform(.0,.5))
            p.oval(x+d,y-h//2,R.randint(4,12),h//2,c)
        p.rect(x-w,y,w*2,1,"ffb2b3")
        p.rect(x-w+6,y+2,w,1,"ffafa7")
    for x,y,w in [(-5,35,34),(26,45,24),(54,31,40),(77,47,29),(108,42,25),(130,36,37),(154,48,35),(181,30,32),(202,26,28)]:
        p.poly("685293",x-w,69,x,y,x+w,69)
        p.poly("9b6ea1",x-w,69,x,y,x-4,y+12,x+2,y+8,x-2,y+21,x+6,y+17,x,69)
        p.poly("f5bac0",x-w//3,y+(69-y)//3,x,y,x+w//3,y+(69-y)//3,x+3,y+6,x+2,y+9,x-1,y+5,x-5,y+10,x-5,y+7)
        p.poly("aa88c5",x,y,x+w//3,y+(69-y)//3,x+3,y+6,x+2,y+9,x-1,y+5)
    for i in range(215):
        y=round(58+3*math.sin(i/7)+2*math.cos(i/21))
        p.rect(i,y,1,72-y,"47437d")
        p.rect(i,y-R.randrange(5),1,3,"47437d")
    for i in range(185):
        y=round(65+3*math.sin(i/11)+2*math.cos(i/7))
        p.rect(i,y,1,86-y,"323c6f")
    for j in range(68,84):
        p.rect(20,j,160,1,mix("bd85ae","407298",(j-68)/15))
        for _ in range(8):p.rect(R.randrange(30,166),j,R.randrange(1,8),1,R.choice(["9474ac","ec9fb5","6077ac"]))
        p.rect(150+R.randrange(-10,7),j,R.randrange(2,10),1,"ffd198")
    def fir(x,y,h,col,trim):
        p.rect(x,y-h,1,h,col)
        for i in range(5):
            y0=y-h+round(h*.145*i)
            side=round(h*(.068+.026*i));y1=y0+round(h*(.26+i*.014))
            p.poly(col,x-side,y1,x,y0,x+side,y1,x+1,y1-2)
            p.line((x-side,y1),(x-1,y0+3),trim)
            if i>1:p.line((x+2,y1-5),(x+side,y1),col)
    for x in range(-2,211,4):
        if 53<x<133:continue
        fir(x,78,R.randint(10,29),"2a3867","494476")
    # Lamp-lit hillside cabin and chimney smoke.
    p.rect(31,64,18,11,"5b304f");p.rect(43,57,3,7,"522e50")
    p.poly("34264e",27,65,40,54,44,54,54,65)
    p.poly("cf6899",27,64,39,54,43,54,37,64)
    p.poly("ffabb1",27,64,39,54,43,54,39,55,29,65)
    p.rect(42,67,5,8,"381f3f")
    for x in [33,37,46]:
        p.glow(x,68,8,"ff7d3b",.84);p.rect(x,67,2,3,"ffe795")
    for i in range(8):p.oval(44+i//2,55-i,1,1,"af84b0")
    for x in range(197):
        y=int(83+2*math.cos(x/21)-7*math.cos(x/32))
        p.rect(x,y,1,109-y,"244263")
    for x in [1,8,19,28,56,62,136,161,178,190,196]:
        fir(x,85,R.randrange(24,46),"192a51","395380")
    for x,h in [(4,94),(21,54),(172,51),(188,82),(197,103)]:
        fir(x,89,h,"151e40","264067")
    for j in range(80,109):
        for x in range(200):
            if j < 83-((x-93)/48)**2:continue
            tint=min(1,max(0,1-abs(x-92)/86-.038*abs(j-89)))
            c=mix("142444","4c9190",tint)
            p.dot(x,j,c)
            if R.randrange(13)==0:p.rect(x,j,R.randrange(1,4),1,mix(c,"9ccaa3",R.random()*.39))
    for i in range(340):
        x=R.randrange(193);y=R.randrange(80,113)
        if 58<x<132 and 81<y<98:continue
        p.line((x,y),(x+R.randint(-2,2),y-R.randint(1,4)),R.choice(["24506a","37776e","284e69","1c3554","1b284a"]))
        if R.random()<.13:
            p.rect(x,y-3,2,1,R.choice(["ffbe70","9db7ff","ff85a6","ffe19c","c988ff"]))
    for x,y,s in [(23,96,4),(156,101,5),(167,98,3),(35,99,2)]:
        p.rect(x-1,y-s,3,s+1,"efb591")
        p.oval(x,y-s,s,s//2+1,"ed6373")
        p.rect(x-s,y-s+1,2*s+1,1,"a43f69")
        p.rect(x-1,y-s-2,2,1,"fff7d1")
    for x,y in [(20,55),(60,75),(141,51),(31,83),(46,90),(163,75),(179,91),(118,68),(78,78),(16,74),(53,64)]:
        p.glow(x,y,7,"ffc452",.56);p.dot(x,y,"ffef96")
    p.oval(96,93,34,4,"224354")
    p.oval(96,93,25,3,"1a3649")
    return p

INK="172344";S="39679e";B="74b8e5";L="a8e7fa";W="fafbf4";I="d5f5ff";P="ff92a4"
def fox(stage,pose):
    p=Pixel(64,64)
    swing=pose in (1,3)
    dy=1 if swing else 0
    aqua=("74b8e5","479ec9","866dd1")[stage-1]
    if stage>=2:
        p.poly(INK,37,54,32,33,36,24,45,18,54,15,52,22,48,32,49,49)
        p.poly(aqua,38,51,34,33,37,26,44,21,51,18,49,24,46,32,47,48)
        p.poly(W,38,27,44,21,51,18,48,26,45,24,44,28)
    if stage==3:
        p.poly(INK,21,52,9,54,3,47,1,39,2,30,1,22,10,26,16,33)
        p.poly(aqua,20,50,10,52,5,46,3,39,4,30,3,25,9,28,15,34)
        p.poly(I,3,25,9,28,14,37,9,34,7,38,4,33)
        star(p,5,14,3,"ffe889");star(p,55,12,2,"fff7dc")
    # Brush animated independently from the head.
    tip=2 if swing else 0
    y=23+tip-(stage-1)*2
    p.poly(INK,29,53,38,43,45,40,48,33,50,y+6,60-tip,y,60-tip,y+9,62,39,61,45,56,52,49,56,39,58)
    p.poly(S,34,53,42,44,48,42,50,35,52,y+7,58-tip,y+3,58-tip,y+10,60,40,59,45,54,51,49,54,40,56)
    p.poly(aqua,35,51,42,44,48,41,50,35,52,y+7,58-tip,y+3,58-tip,y+10,60,40,58,43,56,40,54,46,53,44,48,50,43,51)
    p.poly(I,49,38,51,y+8,58-tip,y+3,58-tip,y+10,60,38,56,35,55,39,53,35)
    p.poly(W,51,y+8,58-tip,y+3,57-tip,y+8,55,35,54,32,51,35)
    if stage>1:star(p,53,43,2,"fff194")
    # Haunch and paws.
    p.oval(28,48,17,12,INK);p.oval(28,47,15,11,S);p.oval(28,46,14,9,aqua)
    p.oval(28,46,10,12,I);p.oval(26,45,8,9,W)
    for x in [19,35]:
        p.oval(x,56,6,4,INK);p.oval(x,55,4,3,L);p.oval(x,54,3,2,W)
        p.dot(x-1,57,B)
    # Bilateral cheeks, tufted ears and forehead.
    face=Pixel(56,49)
    face.poly(INK,11,29,9,22,8,12,9,6,13,6,21,11,24,15,27,14,28,14,28,44,20,44,12,41,7,36,10,36,6,31)
    face.poly(S,13,28,11,22,10,12,11,8,14,9,21,14,23,19,27,17,28,17,28,42,20,42,13,40,10,37,12,36,9,32)
    face.poly(L,13,26,11,20,11,9,18,13,23,19,28,17,28,40,18,40,10,33)
    face.poly(W,12,17,11,9,16,12,23,20,15,18)
    face.poly("985689",13,13,17,16,21,21,14,25)
    face.poly("ffa4b5",14,16,18,19,19,21,15,23)
    face.poly(aqua,12,28,17,22,21,19,27,17,28,17,28,40,17,40,10,33,15,33)
    face.poly(L,12,31,17,24,21,21,28,19,28,40,15,38)
    face.poly(I,12,33,17,27,21,23,28,22,28,40,18,39)
    face.poly(W,10,32,15,33,14,30,23,33,27,31,28,31,28,42,21,42,14,39,12,38,15,37)
    face.poly("fffefd",19,24,21,22,24,22,23,24)
    if pose==3:
        face.line((16,30),(19,27),INK,2);face.line((19,27),(22,30),INK,2)
    elif pose==2:
        face.rect(16,30,7,2,INK)
    else:
        face.oval(20,29,3,4,INK)
        face.rect(18,29,5,3,"243a66")
        face.rect(19,31,3,1,"64bfe1")
        face.rect(18,26,2,2,W); face.dot(21,29,"c4f8ff")
    face.rect(14,33,5,2,"ffb4bc")
    face.rect(16,33,2,1,"ffdae1")
    face.poly(aqua,23,20,27,18,28,18,28,27,25,24)
    face.mirror()
    face.poly(INK,21,16,25,11,26,14,33,10,32,15,35,16)
    face.poly(L,22,18,25,14,26,16,31,13,30,16,34,18)
    face.poly(W,23,20,26,17,28,18,31,16,30,19)
    face.poly(INK,26,33,29,33,28,35,27,35)
    face.line((27,35),(25,37),INK);face.line((28,35),(30,37),INK)
    face.dot(24,36,INK);face.dot(31,36,INK)
    if pose==3:
        face.rect(26,36,4,3,INK);face.rect(27,38,2,2,P)
    if stage>=2:
        star(face,27,22,2,"fff6bc")
        face.dot(28,22,W)
    if stage==3:
        face.poly(INK,20,14,18,5,24,9,27,3,31,9,37,5,35,14)
        face.poly("e78e4e",22,13,20,8,25,11,27,6,31,11,35,8,33,13)
        face.rect(21,11,14,2,"ffdf66")
        face.rect(27,10,2,3,"eb6163")
        for x,y0 in [(19,5),(27,3),(36,5)]:face.rect(x,y0,2,2,"fff495")
    p.paste(face,0,dy)
    return p
def scarf(n,dy=0):
    p=Pixel(64,64);a,b,c=[("a42c59","f2575f","ffa379"),("c46738","ffa934","ffef8c"),("562b9e","9b62ed","f0a9ff")][n-1]
    def poly(col,*pts):p.poly(col,*(v+(dy if i%2 else 0) for i,v in enumerate(pts)))
    poly(INK,15,41,25,44,39,42,41,46,34,49,24,49,18,54,15,50,11,50,15,46)
    poly(a,16,43,25,45,38,43,39,46,31,48,23,48,18,52,16,49,13,49,17,46)
    poly(b,16,43,28,45,38,43,38,45,29,47,21,46,17,50,15,48,18,46)
    p.rect(22,45+dy,10,1,c);p.rect(18,46+dy,2,2,c)
    p.oval(32,47+dy,2,2,"e7983b");p.rect(31,46+dy,3,2,"ffdf65");p.dot(31,46+dy,W)
    return p
def make():
    bg=meadow();bg.save("Vale",2)
    for s in range(1,4):
        for i in range(4):fox(s,i).save("Fox%d%d"%(s,i),2)
        for i in range(2):scarf(s,i).save("Scarf%d%d"%(s,i),2)
    p=Pixel(32,32)
    p.poly(INK,16,0,21,10,31,15,21,21,16,31,11,21,0,15,11,10)
    p.poly("ffad3e",16,3,20,11,28,15,20,20,16,28,12,20,3,15,12,11)
    p.poly("ffed74",16,3,20,11,28,15,18,17,16,24,12,18,3,15,12,11)
    p.poly("fffdf2",16,7,17,13,23,15,17,17,16,22,14,17,8,15,14,13)
    p.rect(3,4,3,3,"fffac9");p.rect(25,24,3,3,"fffac9")
    p.save("Star",2)
    p=Pixel(16,16)
    p.oval(7,9,6,6,INK);p.oval(7,9,5,5,"ae3565");p.oval(7,8,5,4,"ff627f")
    p.rect(4,6,3,2,"ffdab5");p.rect(8,10,2,1,"fcb077")
    p.poly(INK,7,4,11,0,15,0,13,4,8,5)
    p.poly("78dfa2",8,4,11,1,14,1,12,3)
    p.save("Berry",2)
    p=Pixel(16,16)
    for y in range(3):
        p.line((2,5+y),(7,12+y),"cf3967",2);p.line((8,12+y),(13,5+y),"cf3967",2)
    p.oval(4,6,3,3,"ff6984");p.oval(11,6,3,3,"ff6984")
    p.poly("ff6984",2,7,13,7,8,13,7,13);p.rect(3,5,2,1,W)
    p.save("Heart",2)
    p=Pixel(64,64,"292043")
    p.paste(fox(1,0),3,0);p.paste(scarf(1),3,0);p.save("Icon")
    demo=Pixel(576,108)
    for i in range(3):
        d=Pixel(192,108);d.paste(bg,0,0)
        d.paste(fox(i+1,3 if i==1 else 0),66,34)
        d.paste(scarf(i+1,i==1),66,34)
        demo.paste(d,192*i,0)
    demo.save("scene",2,False)
if __name__=='__main__':make()
