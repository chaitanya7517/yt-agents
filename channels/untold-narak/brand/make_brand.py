import subprocess, tempfile, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
R=Path('C:/Users/chaitanya nalawade/yt-agents'); IM=R/'episodes/untold-narak/s027-ghar-lautti-aatma/images'; B=R/'channels/untold-narak/brand'
FONTS=str(R/'assets/fonts').replace('\\','/').replace(':','\\:')
GOLD=(232,190,110)
def bg(w,h):
    im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/h; d.line([(0,y),(w,y)],fill=(int(8+10*t),int(14+8*t),int(32-6*t)))
    # soft glow
    g=Image.new('L',(w,h),0); ImageDraw.Draw(g).ellipse([w*0.2,h*0.2,w*0.8,h*0.8],fill=70)
    g=g.filter(ImageFilter.GaussianBlur(min(w,h)//5))
    im.paste(Image.new('RGB',(w,h),(60,80,130)),(0,0),g); return im
def circle(src,cx,cy,r,size,ring=10):
    s=Image.open(src).convert('RGB').crop((cx-r,cy-r,cx+r,cy+r)).resize((size,size),Image.LANCZOS)
    m=Image.new('L',(size*4,size*4),0); ImageDraw.Draw(m).ellipse([0,0,size*4-1,size*4-1],fill=255); m=m.resize((size,size),Image.LANCZOS)
    out=Image.new('RGBA',(size+2*ring,size+2*ring),(0,0,0,0)); d=ImageDraw.Draw(out)
    d.ellipse([0,0,size+2*ring-1,size+2*ring-1],fill=GOLD+(255,))
    out.paste(s,(ring,ring),m); return out
def text(img,out,lines):
    w,h=img.size; td=tempfile.mkdtemp(); p=os.path.join(td,'b.png'); img.save(p)
    ass=["[Script Info]","ScriptType: v4.00+",f"PlayResX: {w}",f"PlayResY: {h}","","[V4+ Styles]",
     "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     "Style: T,Mukta SemiBold,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,0,3,5,0,0,0,1",
     "Style: L,Mukta Light,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,0,2,5,0,0,0,1",
     "","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for st,x,y,fs,col,an,t in lines:
        ass.append(rf"Dialogue: 0,0:00:00.00,0:00:05.00,{st},,0,0,0,,{{\an{an}\pos({x},{y})\fs{fs}\c{col}}}{t}")
    ap=os.path.join(td,'t.ass'); open(ap,'w',encoding='utf-8').write("\n".join(ass)+"\n")
    esc=lambda s:s.replace('\\','/').replace(':','\\:')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-vf',f"ass='{esc(ap)}':fontsdir='{FONTS}':shaping=complex",'-frames:v','1','-q:v','2',str(out)],check=True)
WHITE='&HFFFFFF&'; GOLDC='&H6EBEE8&'
# highlights 1080x1920; IG shows the centre circle
hl=[('01_marne_ke_baad','S11_OM',378,700,340,'मरने के बाद'),('02_13_din','S08_PIND',378,820,378,'13 दिन'),('03_upay','S10_HAND',420,720,340,'आप क्या करें')]
for fn,src,cx,cy,r,lab in hl:
    im=bg(1080,1920); c=circle(IM/f'{src}.png',cx,cy,r,620); im.paste(c,((1080-c.width)//2,(1920-c.height)//2),c)
    text(im,B/'highlights'/f'{fn}.jpg',[('T',540,1500,96,GOLDC,5,lab),('L',540,1620,52,WHITE,5,'गरुड़ पुराण · @untold.narak')])
# banner 2560x1440, safe area x507-2053 y508-931
im=bg(2560,1440)
c=circle(IM/'S02_WHY.png',378,560,300,330,8); im.paste(c,(560,(1440-c.height)//2),c)
c=circle(IM/'S10_HAND.png',420,720,340,330,8); im.paste(c,(2000-c.width,(1440-c.height)//2),c)
text(im,B/'banner_v1.jpg',[('T',1280,640,120,WHITE,5,'मरने के बाद | गरुड़ पुराण'),('L',1280,770,58,GOLDC,5,'मरने के बाद आपके साथ क्या होता है? · रोज़ एक सच'),('L',1280,860,44,WHITE,5,'हर रात 9 बजे · अध्याय और श्लोक के साथ')])
im=Image.new('RGB',(1080*3//4*3+40,1920*3//4))
for i,(fn,*_) in enumerate(hl): im.paste(Image.open(B/'highlights'/f'{fn}.jpg').resize((810,1440)),(i*830,0))
im.resize((im.width//3,im.height//3)).save(Path(__file__).parent/'hl_sheet.jpg')
Image.open(B/'banner_v1.jpg').resize((1280,720)).save(Path(__file__).parent/'banner_prev.jpg')
print('ok')
