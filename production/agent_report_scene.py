import math, subprocess, tempfile
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg, numpy as np, soundfile as sf

OUT=Path(__file__).resolve().parents[1] / '出差助手_Agent自动填报与OA流程.mp4'
FF=imageio_ffmpeg.get_ffmpeg_exe()
N=16
prompt='读取本周出差记录，生成报告并创建 OA 流程。'
@lru_cache(None)
def font(n,b):
    return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n)
def sat(u):return max(0,min(1,u))
def reveal(s,t,d):return s[:math.ceil(len(s)*sat(t/d))]
def frame(t):
    im=Image.new('RGB',(1080,1920),'#F6F7FB')
    d=ImageDraw.Draw(im)
    ink='#1A2134';mute='#56637A';purple='#5945D3';green='#10785E'
    def txt(x,y,s,n,c=ink,b=False):d.text((x,y),s,font=font(n,b),anchor='lt',fill=c)
    def rect(x,y,r,b,fill,rad=20,stroke=None):d.rounded_rectangle((x,y,r,b),rad,fill,stroke,width=2)
    def spark(x,y,size,c):
        d.polygon([(x,y-size),(x+size*.27,y-size*.27),(x+size,y),(x+size*.27,y+size*.27),(x,y+size),(x-size*.27,y+size*.27),(x-size,y),(x-size*.27,y-size*.27)],fill=c)
    d.rectangle((0,0,1080,222),fill='#202438')
    rect(54,100,137,183,'#6654DC',24);spark(95,141,25,'white')
    txt(163,97,'我的 Agent',50,'white',True);txt(166,164,'个人工作区',27,'#C9CBDA')
    d.ellipse((845,141,860,156),fill='#7ADBBC');txt(879,133,'本地运行',28,'#D7DCE8')
    txt(58,274,'出差报告',67,ink,True)
    hint='PC端Agent本地运行'
    hint_width=round(d.textlength(hint,font=font(36,False)))
    rect(354,277,396+hint_width,335,'#EBE8FA',18)
    txt(375,288,hint,36,'#50428A')
    txt(60,364,'今天  10:24',26,mute)
    if t>=2.45:
        y=433+round(22*(1-sat((t-2.45)/.22))**2)
        rect(206,y,1024,y+209,'#EAE6FF',28)
        txt(244,y+28,'/trip-report',34,purple,True)
        txt(244,y+88,'读取本周出差记录，生成报告',40)
        txt(244,y+144,'并创建 OA 流程。',40)
    if t>=2.85:
        rect(57,705,120,768,purple,19);spark(89,737,20,'white')
        txt(144,709,'Agent',40,ink,True)
        txt(145,776,reveal('我来整理本周记录，并创建出差报告流程。',t-2.85,.8),35)
    for i,(start,end,label) in enumerate([(3.6,5.15,'调用本地 Skill  ·  trip-report'),(5.15,7.15,'读取出差助手的本周记录'),(7.15,10.2,'生成出差报告')]):
        if t<start:continue
        y=870+i*85
        if i:d.line((83,y-52,83,y),fill='#D4DAD9',width=3)
        if t>=end:
            d.ellipse((61,y,105,y+44),fill='#DCEFE8')
            d.line([(72,y+22),(80,y+30),(94,y+13)],fill=green,width=4)
        else:
            a=int(t*260)%360;d.arc((64,y+3,102,y+41),a,a+260,fill=purple,width=4)
        txt(131,y+2,label,36)
    if t>=7.55:
        rect(127,1122,1018,1365,'white',23,'#D9DDE9')
        txt(161,1158,'本周出差报告',42,ink,True)
        txt(163,1234,reveal('现场进展　完成方案确认和首批设备联调。',t-7.8,1.0),33)
        txt(163,1293,reveal('后续待办　协调增援，排定复测时间。',t-8.9,1.0),33)
    if t>=10.35:
        txt(131,1416,'正在创建 OA 流程…' if t<12.35 else '已创建 OA 流程',38,purple if t<12.35 else green,True)
        if t<12.35:
            rect(130,1480,1016,1490,'#E4E1F3',5)
            rect(130,1480,140+int(876*sat((t-10.35)/1.95)),1490,purple,5)
        else:
            rect(128,1494,1017,1626,'#E5F4EF',20)
            txt(160,1522,'出差报告流程',38,ink,True)
            txt(161,1577,'报告已填入，草稿待确认',29,green)
    rect(47,1694,1033,1860,'white',34,'#C9CEDF')
    if t<2.45:
        txt(83,1721,reveal('/trip-report',t,.55),32,purple,True)
        txt(83,1780,reveal(prompt,t-.52,1.52),35)
    else:txt(84,1758,'给 Agent 发送消息…',34,'#788398')
    rect(931,1737,998,1804,purple if 1.9<t<2.5 else '#E9EAF2',21)
    col='white' if 1.9<t<2.5 else '#727D91'
    d.line([(949,1770),(965,1754),(981,1770)],fill=col,width=4);d.line((965,1754,965,1789),fill=col,width=4)
    return im
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as td:
        wav=Path(td)/'ui.wav'
        sr=44100;audio=np.zeros(sr*N)
        for t,hz,vol in [(2.45,540,.10),(3.6,680,.055),(5.15,760,.055),(7.15,850,.055),(10.2,940,.065),(12.35,660,.085),(12.51,988,.085)]:
            z=np.arange(int(.42*sr))/sr
            audio[int(t*sr):int(t*sr)+len(z)]+=vol*np.sin(2*np.pi*hz*z)*np.minimum(1,z/.012)*np.exp(-z*11)
        sf.write(wav,audio,sr)
        enc=subprocess.Popen([FF,'-loglevel','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-i',str(wav),'-vf','fps=60','-pix_fmt','yuv420p','-c:v','libx264','-crf','16','-preset','veryfast','-c:a','aac','-movflags','+faststart',str(OUT)],stdin=subprocess.PIPE)
        for n in range(N*30):enc.stdin.write(frame(n/30).tobytes())
        enc.stdin.close()
        if enc.wait():raise RuntimeError('Encoding failed')
