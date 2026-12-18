from art import Pixel,star,INK,S,B,L,W,I,P

def running(i):
    p=Pixel(64,64)
    hop=i==4
    dy=[0,2,1,1,0][i]
    # Brush sweeping behind the runner.
    t=[1,5,7,4,-3][i]
    p.poly(INK,26,36+dy,16,31+t,10,27+t,3,21+t,2,30+t,6,38+t,12,42+t,26,43+dy)
    p.poly(S,24,37+dy,16,33+t,9,29+t,5,26+t,4,31+t,8,38+t,13,40+t,26,42+dy)
    p.poly(B,22,37+dy,16,33+t,10,30+t,6,27+t,5,31+t,9,36+t,15,38+t)
    p.poly(W,5,26+t,4,32+t,8,37+t,12,39+t,10,35+t,14,34+t,10,30+t)
    # Alternating near and far legs.
    def paw(x,dx,foot,c):
        a=(x,41+dy);b=(x+dx,foot)
        p.line(a,b,INK,6);p.rect(x+dx,foot,8,6,INK)
        p.line((x+1,42+dy),(x+dx+1,foot+1),c,4)
        p.rect(x+dx+1,foot+1,6,4,I if c!=S else B)
    legs=[ [(-9,46),(6,46),(-4,47),(9,47)], [(6,46),(-6,46),(0,49),(2,49)],
           [(1,49),(1,49),(5,46),(-5,46)], [(-5,48),(6,48),(-6,48),(1,48)],
           [(-8,45),(9,39),(-11,44),(5,42)] ][i]
    for a,x in enumerate((22,37)):paw(x,*legs[a],S)
    p.oval(31,39+dy,15,9,INK);p.oval(31,39+dy,13,7,B)
    p.oval(29,38+dy,11,5,L);p.oval(34,42+dy,10,4,W)
    for a,x in enumerate((20,37)):paw(x,*legs[a+2],L)
    head=Pixel(64,64)
    head.poly(INK,33,28,29,12,38,16,42,20,48,11,53,10,53,26,57,31,62,31,60,36,54,40,42,41,34,38,29,32)
    head.poly(B,35,28,31,15,38,19,43,22,49,13,51,13,51,26,54,31,58,34,53,38,41,39,34,36,31,33)
    head.poly(I,39,24,45,20,50,14,49,24,54,31,54,36,39,35,35,31)
    head.poly(P,45,22,49,16,49,22)
    head.poly(P,33,17,38,21,40,27,35,25)
    head.poly(W,33,32,42,33,46,30,51,32,55,31,59,33,56,36,52,38,45,39,37,36)
    head.oval(48,28,3,4,INK);head.rect(48,26,2,2,W);head.rect(47,30,3,1,B)
    head.rect(40,32,5,2,P)
    head.rect(58,31,4,3,INK);head.dot(55,35,INK);head.dot(54,35,INK)
    p.paste(head,0,dy)
    p.save("Run"+str(i),2)
def ribbon(n):
    c,b=[("ef545a","ffb580"),("f5af43","fff794"),("9b51db","f5c9ff")][n-1]
    p=Pixel(64,64)
    p.poly(INK,35,32,23,27,12,26,16,30,12,33,24,33,35,38,39,42,42,40)
    p.poly(c,34,33,23,29,16,28,18,30,15,32,24,31,36,37,39,41,40,40)
    p.rect(31,32,5,5,c);p.rect(32,32,3,2,b)
    p.save("Ribbon"+str(n),2)
def gem():
    p=Pixel(32,32)
    p.poly(INK,1,30,1,26,5,24,4,13,10,17,13,6,18,0,22,9,22,17,29,11,28,26,31,29,31,31,2,31)
    p.poly("8529a1",4,28,6,25,6,17,11,20,15,6,18,3,20,10,21,21,27,15,26,26,29,29)
    p.poly("fc6cc9",14,12,18,3,20,11,19,21,16,25)
    p.poly("ffc2e0",18,3,17,12,19,18,20,11)
    p.poly("e4529d",6,17,11,21,14,26,8,24)
    p.poly("f984d9",21,21,27,15,24,23,20,26)
    p.rect(9,28,14,1,"4f3c88");p.dot(18,8,W)
    p.save("Crystal",2)
def pal(i):
    p=Pixel(32,32)
    a=6 if i else 0
    p.poly(INK,13,20,7,19,2,14+a,1,6+a,7,7+a,13,12+a,15,18)
    p.poly("f48444",12,19,6,16+a,3,9+a,7,10+a,13,15+a)
    p.poly("ffdb60",4,10+a,8,12+a,11,16+a,6,14+a)
    p.oval(9,22,5,4,INK);p.oval(9,22,3,2,"ffc259");p.dot(8,22,W)
    p.line((15,13),(10,7),INK,2)
    p.rect(9,6,3,3,"ffda67")
    p.mirror();p.oval(16,19,7,7,INK);p.oval(16,19,6,5,"ffe667")
    p.rect(11,17,2,4,INK);p.rect(19,17,2,4,INK)
    p.rect(14,21,3,1,INK);p.dot(17,17,W)
    star(p,16,11,3,W)
    p.save("Wing"+str(i),2)
def floors():
    import random
    for j,(light,base,deep) in enumerate([("8bd89f","396976","213451"),("cdf7ff","629ecc","323e7b"),("ffe078","bb683e","65344b")]):
        r=random.Random(54);p=Pixel(64,16,deep)
        p.rect(0,0,64,7,base);p.rect(0,0,64,2,light)
        for i in range(38):
            x=r.randrange(64)
            p.rect(x,r.randrange(3,16),r.randrange(2,6),1,base if i%4 else deep)
        for x in [2,19,36,42,54]:p.rect(x,2,2,2,light)
        p.save("Trail"+str(j+1),2)
for i in range(5):running(i)
for n in range(1,4):ribbon(n)
for n in range(2):pal(n)
gem();floors()
