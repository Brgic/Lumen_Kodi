"""Zeichnet alle Lumen-Texturen (Farben und Formen wie in Lumen TV)."""
import cairocffi as c, os, math, sys
from PIL import Image
import numpy as np
M=sys.argv[1]+'/media/'; EX=sys.argv[1]+'/extras/backgrounds/'
SURF=(0x2a,0x2e,0x36);FOC=(0x3b,0x40,0x4a);AMB=(0xf2,0xa9,0x3b);DARK=(0x15,0x17,0x1b)
def rr(x,l,t,w,h,r,bot=True):
    r=min(r,w/2,h/2);x.new_sub_path();x.arc(l+w-r,t+r,r,-math.pi/2,0)
    if bot: x.arc(l+w-r,t+h-r,r,0,math.pi/2);x.arc(l+r,t+h-r,r,math.pi/2,math.pi)
    else: x.line_to(l+w,t+h);x.line_to(l,t+h)
    x.arc(l+r,t+r,r,math.pi,1.5*math.pi);x.close_path()
def new(w,h): s=c.ImageSurface(c.FORMAT_ARGB32,w,h);return s,c.Context(s)
def col(x,k,a=1): x.set_source_rgba(k[0]/255,k[1]/255,k[2]/255,a)
def save(s,p):
    os.makedirs(os.path.dirname(M+p),exist_ok=True);s.write_to_png(M+p)
def box(p,w,h,r,fill=None,a=1,ring=0,inset=0,ringa=.95):
    s,x=new(w,h);i=inset
    if fill: rr(x,i,i,w-2*i,h-2*i,r);col(x,fill,a);x.fill()
    if ring: rr(x,i+ring/2,i+ring/2,w-2*i-ring,h-2*i-ring,r-ring/2);x.set_source_rgba(1,1,1,ringa);x.set_line_width(ring);x.stroke()
    save(s,p)
W=(255,255,255)
box('lumen/tile.png',48,48,14,SURF,.88); box('lumen/tile-focus.png',48,48,14,FOC,1,4)
box('lumen/pill.png',72,72,36,SURF,.88); box('lumen/pill-focus.png',72,72,36,FOC,1,3.5)
box('lumen/dialog.png',64,64,24,W); box('lumen/bar.png',12,6,3,AMB)
s,x=new(64,48);rr(x,7.5,2.5,49,43,13);col(x,FOC);x.fill_preserve();x.set_source_rgba(1,1,1,.95);x.set_line_width(3);x.stroke();save(s,'lists/focus.png')
box('lists/panel.png',40,40,0.01,DARK,.86)
box('dialogs/dialog-bg-nobo.png',48,48,14,SURF,.88)
box('buttons/thumbnail_focused.png',48,48,14,None,1,5)
box('buttons/button-fo.png',80,80,13,FOC,1,3,20); box('buttons/dialogbutton-fo.png',80,80,13,FOC,1,3,20)
box('buttons/button-nofo.png',80,80,13,SURF,.75,0,20); box('buttons/dialogbutton-nofo.png',80,80,13,SURF,.8,0,20)
box('buttons/button-alt-nofo.png',80,80,13,W,.12,0,20)
box('buttons/roundbutton-fo.png',120,120,40,FOC,1,3,20)
box('osd/fullscreen/buttons/button-fo.png',128,128,64,FOC,1,5,2)
box('lumen/mask-poster.png',250,375,12,W); 
for n,w,h in(('mask-square',276,276),('mask-thumb',276,178)):
    s,x=new(w,h);rr(x,0,0,w,h,12,False);col(x,W);x.fill();save(s,f'lumen/{n}.png')
s,x=new(250,100);rr(x,0,-40,250,140,12);x.clip();g=c.LinearGradient(0,0,0,100);g.add_color_stop_rgba(0,0,0,0,0);g.add_color_stop_rgba(1,0,0,0,.85);x.set_source(g);x.paint();save(s,'lumen/posterfade.png')
# Schalter
for n,on in(('on',1),('off',0)):
    s,x=new(120,75);rr(x,28,21,62,33,16.5);col(x,AMB if on else W,1 if on else .22);x.fill()
    x.arc(73.5 if on else 44.5,37.5,12.5,0,7);col(x,W,1 if on else .8);x.fill();save(s,f'buttons/radio-button-{n}.png')
s,x=new(28,28);x.arc(14,14,9,0,7);col(x,W);x.fill();save(s,'buttons/slider-nib.png')
s,x=new(150,28);rr(x,0,11,150,6,3);col(x,W,.25);x.fill();save(s,'buttons/slider-back.png')
# weiche Schatten (Kachelinneres bleibt frei)
def shadow(p,fill):
    from PIL import ImageFilter,ImageDraw
    k=4;a=Image.new('L',(80*k,80*k));ImageDraw.Draw(a).rounded_rectangle((20*k,23*k,60*k,63*k),13*k,fill=120)
    a=a.filter(ImageFilter.GaussianBlur(5*k));h=Image.new('L',a.size);ImageDraw.Draw(h).rounded_rectangle((20*k,20*k,60*k-1,60*k-1),13*k,fill=255)
    a=a.resize((80,80),1);h=h.resize((80,80),1);aa=np.asarray(a)*(1-np.asarray(h)/255.)
    o=np.zeros((80,80,4));o[...,3]=aa
    if fill: hh=np.asarray(h)/255.*.96;o[...,:3]=np.array(DARK)*np.asarray(h)[...,None]/255.;o[...,3]=aa+hh*255
    Image.fromarray(o.clip(0,255).astype('uint8'),'RGBA').save(M+p)
shadow('overlays/shadow.png',False);shadow('dialogs/dialog-bg.png',True)
i=Image.open(M+'lists/panel-mediamenu.png').convert('RGBA');a=np.array(i).astype(float);l=a[...,0:1]
a[...,:3]=np.where(l<40,np.array(DARK),l);i=Image.fromarray(a.astype('uint8'),'RGBA');i.save(M+'lists/panel-mediamenu.png')
# Hintergründe: Farben und Lichtflecke aus Wallpaper.java
P=[((0x0D0E11,0x2B2520,0x15161A),(.80,.12,.75,.15,.30,.60)),((0x04060D,0x1A2A5E,0x35204F),(.15,.05,.85,.95,.95,.75)),((0x02090B,0x0E534F,0x262C70),(.10,.15,.80,.90,.65,.75)),((0x07050F,0x4B3470,0x7A4A3C),(.75,.05,.80,.10,1.,.70)),((0x0B0404,0x6E2410,0x420D28),(.85,.10,.80,.05,.95,.70)),((0x030705,0x1C4528,0x0D2830),(.30,0,.85,.95,.95,.70)),((0x101012,0x2A2A2E,0x17171A),(.5,0,.9,.5,1.1,.8)),((0,0,0),(.5,.5,.1,.5,.5,.1))]
for f in os.listdir(EX): os.remove(EX+f)
rgb=lambda v:np.array([v>>16,v>>8&255,v&255],float)
yy,xx=np.mgrid[0:1080,0:1920];rng=np.random.default_rng(1)
for n,(k,s) in enumerate(P):
    o=np.zeros((1080,1920,3))+rgb(k[0])
    for j in(0,1):
        q=s[j*3:j*3+3];d=np.hypot(xx-q[0]*1920,yy-q[1]*1080)/(q[2]*1920);al=np.clip(1-d,0,1)[...,None]
        o=o*(1-al)+rgb(k[j+1])*al
    o+=rng.random((1080,1920,1))-.5
    Image.fromarray(o.round().clip(0,255).astype('uint8')).save(EX+f'lumen{n}.jpg',quality=95,subsampling=0)
