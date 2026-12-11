from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import subprocess, math, imageio_ffmpeg
import numpy as np
from tempfile import TemporaryDirectory
import wave

ROOT=Path(__file__).parent
OUT=Path(__file__).resolve().parents[1] / '出差助手_隔天补记出差情况.mp4'
MSG='昨天针对xx实验室项目，同区域研发、总部研发、客户和总包进行需求交流确认，明确建设内容，梳理报价和功能清单'
INK='#202838'
MUTE='#626b80'
ACCENT='#5851cf'
PANEL='#eef0f4'
rows=[
 ('已保存昨天的出差记录',30,True,INK,18),
 ('2026-11-25（周三）',28,True,ACCENT,20),
 ('记录编号　已隐藏',24,False,MUTE,11),
 ('项目名称　xx实验室项目',26,False,INK,11),
 ('参与方　　区域研发、总部研发、',26,False,INK,7),
 ('　　　　　客户和总包',26,False,INK,11),
 ('出差城市　未提供',26,False,INK,11),
 ('活动类型　需求交流',26,False,INK,19),
 ('工作内容',26,True,INK,11),
 ('与各方确认需求，明确建设内容，',26,False,INK,7),
 ('梳理报价和功能清单。',26,False,INK,19),
 ('风险记录、待办事项、新商机、',23,False,MUTE,7),
 ('工作总结、业务中心均未提供。',23,False,MUTE,4)]
@lru_cache(None)
def font(n,b=False):
    return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n)
def text(d,x,y,s,n,c=INK,b=False):
    d.text((x,y),s,font=font(n,b),fill=c,anchor='lt')
def rect(d,r,c,rad=16):
    d.rounded_rectangle(r,rad,fill=c)
def wrap(s,n,w):
    lines=['']
    for ch in s:
        if font(n).getlength(lines[-1]+ch)>w:lines.append('')
        lines[-1]+=ch
    return lines
def shell(title):
    im=Image.new('RGB',(720,1280),'#f3f5fb')
    d=ImageDraw.Draw(im)
    text(d,46,113,'出差中  /  随时记',23,ACCENT,True)
    text(d,44,153,title,42,INK,True)
    rect(d,(34,231,686,1255),'#171c28',48)
    rect(d,(43,240,677,1246),PANEL,40)
    text(d,77,265,'14:32',18,INK,True)
    rect(d,(304,250,416,273),'#171c28')
    text(d,574,265,'5G  ▰',17)
    text(d,66,315,'‹',36)
    text(d,300,316,'出差助手',29,INK,True)
    d.line((52,369,667,369),fill='#dadde6')
    rect(d,(67,1150,650,1213),'white')
    text(d,91,1171,'说点什么…',23,MUTE)
    rect(d,(286,1227,434,1232),'#282e39',3)
    return im
bases=[shell(s) for s in ['隔天也能补记出差','正在整理昨天的记录','补记已归入昨天']]
avatar=Image.open(ROOT/'assets/assistant_avatar.png').convert('RGBA').resize((47,47),Image.Resampling.LANCZOS)
lines=wrap(MSG,26,458)
user=Image.new('RGB',(626,286),PANEL)
ud=ImageDraw.Draw(user)
text(ud,209,8,'11月26日  14:32',20,MUTE)
rect(ud,(121,55,612,90+40*len(lines)),'#dce5ff')
for j,line in enumerate(lines):text(ud,138,76+j*40,line,26)
glyphs=sum(len(r[0]) for r in rows)
THINK=2.8
STREAM=3.85
END=9.6
DURATION=13
def frame(t):
    im=bases[0 if t<THINK else 1 if t<END else 2].copy()
    chat=Image.new('RGB',(626,763),PANEL)
    d=ImageDraw.Draw(chat)
    count=min(glyphs,int(max(0,t-STREAM)/(END-STREAM)*glyphs))
    visible=[]
    for s,n,b,c,gap in rows:
        if count<=0:break
        visible.append((s[:count],n,b,c,gap))
        count-=len(s)
    h=42+sum(n+gap for _,n,_,_,gap in visible)
    by=290
    shift=max(0,by+h-744)
    chat.paste(user,(0,round(10*max(0,1-t/.18))-shift))
    y=by-shift
    if t>=THINK:
        chat.paste(avatar,(12,y+3),avatar)
        if t<STREAM:
            rect(d,(69,y,329,y+64),'white')
            d.arc((89,y+20,113,y+44),int(t*330)%360,int(t*330)%360+265,fill=ACCENT,width=4)
            text(d,125,y+18,'正在思考中…',25,MUTE)
        else:
            rect(d,(69,y,604,y+h),'white')
            py=y+22
            for s,n,b,c,gap in visible:
                text(d,88,py,s,n,c,b)
                py+=n+gap
    im.paste(chat,(47,375))
    return im

def main():
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    with TemporaryDirectory() as td:
        wav=Path(td)/'cues.wav'
        sr=44100
        samples=np.zeros(DURATION*sr)
        for sec,freq in [(.06,680),(THINK,480),(END,659),(END+.13,784)]:
            tm=np.arange(int(.36*sr))/sr
            tone=.11*np.sin(2*np.pi*freq*tm)*np.exp(-tm*12)*np.minimum(1,tm/.008)
            i=int(sec*sr);samples[i:i+len(tm)]+=tone
        with wave.open(str(wav),'wb') as a:
            a.setparams((1,2,sr,0,'NONE','not compressed'))
            a.writeframes((samples*32767).astype('<i2').tobytes())
        args=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-i',str(wav),'-vf','scale=1080:1920:flags=lanczos,fps=60','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(OUT)]
        p=subprocess.Popen(args,stdin=subprocess.PIPE)
        for i in range(DURATION*30):
            p.stdin.write(frame(i/30).tobytes())
        p.stdin.close()
        if p.wait():raise RuntimeError('Encoding failed')
if __name__=='__main__':main()
