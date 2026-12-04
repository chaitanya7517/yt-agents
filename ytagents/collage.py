"""Collage thumbnail: one big moment on the left with the title, and 4-7 small labelled tiles on the right
(every ritual/section of the video), so a viewer sees many little moments at a glance. Owner liked this best (Ep2)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import re
from .config import FONTS
DEV=str(FONTS / 'NotoSansDevanagari-Bold.ttf'); LAT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(p,s): return ImageFont.truetype(p,s,layout_engine=ImageFont.Layout.RAQM)
def text(d,xy,s,size,fill,stroke=8,anchor_right=False):
    # split ascii digits/latin vs devanagari
    parts=re.findall(r'[0-9A-Za-z?!.,:]+|[^0-9A-Za-z?!.,:]+',s)
    fonts=[F(LAT,int(size*0.92)) if re.match(r'[0-9A-Za-z?!.,:]',p) else F(DEV,size) for p in parts]
    w=sum(d.textlength(p,font=f) for p,f in zip(parts,fonts))
    x,y=xy
    if anchor_right: x-=w
    for p,f in zip(parts,fonts):
        dy = int(size*0.12) if f.path==LAT else 0
        d.text((x,y+dy),p,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0))
        x+=d.textlength(p,font=f)
    return w
def make(img_dir,main,mfocus,tiles,line1,line2,out,badge='सन 1850'):
    I=str(img_dir)+'/'
    W,H=1280,720
    c=Image.new('RGB',(W,H),(30,20,12))
    m=ImageOps.fit(Image.open(I+main+'.png').convert('RGB'),(760,H),centering=mfocus); c.paste(m,(0,0))
    # gradient on top-left for text
    g=Image.new('L',(760,H),0); gd=ImageDraw.Draw(g)
    for y in range(300): gd.line((0,y,760,y),fill=int(200*(1-y/300)))
    c.paste(Image.new('RGB',(760,H),(0,0,0)),(0,0),g)
    d=ImageDraw.Draw(c)
    # right grid 2x2
    gx,gy,tw,th,gap=770,10,250,170,10
    for k,(img,lab,foc) in enumerate(tiles):
        x=gx+(k%2)*(tw+gap); y=gy+(k//2)*(th+gap+8)
        if k>=4: break
        t=ImageOps.fit(Image.open(I+img+'.png').convert('RGB'),(tw,th),centering=foc)
        d.rectangle((x-4,y-4,x+tw+4,y+th+4),fill=(255,214,60)); c.paste(t,(x,y))
        lf=F(DEV,34); lw=d.textlength(lab,font=lf)
        d.rounded_rectangle((x+tw/2-lw/2-12,y+th-46,x+tw/2+lw/2+12,y+th-4),radius=10,fill=(170,20,20))
        d.text((x+tw/2,y+th-25),lab,font=lf,fill=(255,255,255),anchor='mm')
    # bottom right strip: 3 small more
    extra=tiles[4:]
    if extra:
        sw=(W-770-10-(len(extra)-1)*8)//len(extra); sy=gy+2*(th+gap+8)+4; sh=H-sy-12
        for k,(img,lab,foc) in enumerate(extra):
            x=770+k*(sw+8)
            t=ImageOps.fit(Image.open(I+img+'.png').convert('RGB'),(sw,sh),centering=foc)
            d.rectangle((x-3,sy-3,x+sw+3,sy+sh+3),fill=(255,214,60)); c.paste(t,(x,sy))
            lf=F(DEV,26); d.text((x+sw/2,sy+sh-20),lab,font=lf,fill=(255,255,255),anchor='mm',stroke_width=4,stroke_fill=(0,0,0))
    d.rectangle((762,0,768,H),fill=(255,214,60))
    # badge
    bf=F(DEV,34); text_w=0
    d.rounded_rectangle((24,22,214,78),radius=10,fill=(200,20,20)); text(d,(40,22),badge,34,(255,255,255),stroke=0)
    text(d,(26,92),line1,92,(255,224,64))
    text(d,(26,200),line2,74,(255,255,255))
    c.save(out,quality=92)
