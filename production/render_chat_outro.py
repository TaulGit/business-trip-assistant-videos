from pathlib import Path
from math import sin,cos,pi,exp
from PIL import Image,ImageDraw,ImageFilter
import subprocess, tempfile, wave
import numpy as np
import imageio_ffmpeg
from render_video2 import STUDIO_BG,GLOW_BLUE,GLOW_PURP,paste_centered

root=Path(__file__).parent
out=Path(__file__).resolve().parents[1] / '出差助手_等你来聊_片尾.mp4'
fps=60
duration=4.5
def ease(t,a,b):
    u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)
def pop(t,a,b):
    u=max(0,min(1,(t-a)/(b-a)))-1
    return 1+2.4*u**3+1.4*u*u
def bubble(w,h,fill,tail_right):
    im=Image.new('RGBA',(w+100,h+120))
    d=ImageDraw.Draw(im)
    x,y=50,30
    tip=[(x+w-90,y+h-24),(x+w-26,y+h+21),(x+w-35,y+h-34)] if tail_right else [(x+23,y+h+24),(x+103,y+h-24),(x+40,y+h-44)]
    d.polygon(tip,fill=fill)
    d.rounded_rectangle((x,y,x+w,y+h),radius=min(77,h//2),fill=fill)
    a=im.getchannel('A').point(lambda v:int(v*.17)).filter(ImageFilter.GaussianBlur(17))
    shadow=Image.new('RGBA',im.size,'#233b60');shadow.putalpha(a)
    layer=Image.new('RGBA',im.size);layer.alpha_composite(shadow,(0,12));layer.alpha_composite(im)
    return layer
main=bubble(434,354,'white',False)
reply=bubble(240,132,'#a9d0f5',True)
logo=Image.open(root/'assets/assistant_avatar.png').convert('RGBA').crop((6,32,114,138))
logo=logo.resize((252,247),Image.Resampling.LANCZOS)
base=STUDIO_BG.copy()
paste_centered(base,GLOW_BLUE,435,930,1.25,.92)
paste_centered(base,GLOW_PURP,720,1150,.85,.58)
colors=['#447bd3','#6671d6','#8467cb']
def frame(t):
    im=base.copy()
    appear=pop(t,.23,1.03)
    x=503; y=930+(1-appear)*58+4*sin((t-1)*2)
    if appear>0:
        tile=main.copy()
        lift=12*exp(-3*max(0,t-.61))*sin(max(0,t-.61)*11)
        paste_centered(tile,logo,267,205-lift,1,1)
        paste_centered(im,tile,x,y,.42+.58*appear,ease(t,.23,.63))
    u=pop(t,1.04,1.66)
    if u>0:
        tile=reply.copy();d=ImageDraw.Draw(tile)
        for j,c in enumerate(colors):
            phase=(t-1.37-j*.14)%1.54
            arc=sin(pi*phase/.55)**2 if phase<.55 else 0
            cy=96-13*arc*(1-ease(t,3.4,4.04))
            cx=122+48*j
            d.ellipse((cx-11,cy-11,cx+11,cy+11),fill=c)
        paste_centered(im,tile,706+(1-u)*60,1102+(1-u)*35,.6+.4*u,ease(t,1.04,1.39))
    d=ImageDraw.Draw(im)
    for i,(sx,sy,size,delay) in enumerate([(741,757,17,.70),(783,797,9,.82),(304,1045,10,1.16)]):
        v=ease(t,delay,delay+.29)*(1-ease(t,delay+.32,delay+.9))
        r=size*v
        if r>1:
            d.polygon([(sx,sy-r),(sx+r*.29,sy-r*.29),(sx+r,sy),(sx+r*.29,sy+r*.29),(sx,sy+r),(sx-r*.29,sy+r*.29),(sx-r,sy),(sx-r*.29,sy-r*.29)],fill='#829cdb')
    return im.convert('RGB')
def main_render():
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'chime.wav'
        sr=44100
        audio=np.zeros(round(sr*duration))
        for t,hz,gain,decay in [(.31,523.25,.10,6.5),(.55,659.25,.065,6),(1.12,783.99,.09,5),(2.94,987.77,.047,4),(3.10,1046.5,.06,3.8)]:
            tt=np.arange(sr)/sr
            tone=gain*np.sin(2*pi*hz*tt)*np.exp(-decay*tt)*np.minimum(1,tt/.012)*np.minimum(1,(1-tt)/.08)
            n=round(t*sr);audio[n:n+sr]+=tone
        with wave.open(str(path),'wb') as a:
            a.setparams((1,2,sr,0,'NONE',''));a.writeframes((audio*32767).astype('<i2').tobytes())
        cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','60','-i','-','-i',str(path),'-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(out)]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(round(duration*fps)):p.stdin.write(frame(i/fps).tobytes())
        p.stdin.close()
        if p.wait():raise RuntimeError('Encode failed')
if __name__=='__main__':main_render()
