from pathlib import Path
from functools import lru_cache
import subprocess, tempfile, math
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg
from render_week import STUDIO_BG, OUT_MP4

ff=imageio_ffmpeg.get_ffmpeg_exe()
out=OUT_MP4.with_name('出差助手_本周出差总结与自动填报.mp4')
@lru_cache(None)
def font(size,bold=False):
    return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',size)
ink='#172438'
blue='#5144CA'
green='#08795E'
def ease(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)
def frame(t):
    im=STUDIO_BG.convert('RGB')
    d=ImageDraw.Draw(im)
    def txt(x,y,s,n,color=ink,b=False):
        d.text((x,y),s,font=font(n,b),fill=color,anchor='lt')
    def box(rect,r,fill,outline=None):
        d.rounded_rectangle(rect,r,fill,outline,width=2)
    txt(85,188,'本地 Skill 联动',35,blue,True)
    txt(80,255,'自动填写出差报告',78,ink,True)
    box((74,425,1006,620),36,'white','#D8E0EE')
    box((105,461,225,581),28,'#EEEAFE')
    d.line([(145,490),(122,521),(145,551)],fill=blue,width=7,joint='curve')
    d.line([(185,490),(208,521),(185,551)],fill=blue,width=7,joint='curve')
    d.line((175,487,155,554),fill=blue,width=6)
    txt(258,461,'trip-report',50,ink,True)
    txt(260,538,'正在读取出差记录…' if t<1.25 else '已读取本周出差记录',31,green if t>=1.25 else blue)
    d.line((540,621,540,738),fill='#C9C5EC',width=5)
    for i in range(3):
        y=630+int(((t*.85+i/3)%1)*98)
        if t<6.1:d.ellipse((535,y-5,545,y+5),fill=blue)
    box((74,736,1006,1675),34,'white','#D8E0EE')
    txt(122,790,'出差报告',54,ink,True)
    done=t>=6.4
    box((749,791,953,850),26,'#DBF4EA' if done else '#F0EEFC')
    txt(775,805,'草稿已保存' if done else '草稿编辑中',29,green if done else blue,True)
    d.line((120,896,956,896),fill='#DFE5EF',width=2)
    fields=[('出差周期','11 月 9 日 至 11 月 15 日'),('工作内容','确认现场改造方案，完成首批设备联调。'),('风险与待办','工期紧，需协调增援并排定复测时间。'),('后续商机','评估同类场地推广方案。')]
    for i,(label,value) in enumerate(fields):
        y=941+i*153
        u=max(0,min(1,(t-1.2-i*1.13)/1.02))
        txt(125,y,label,29,'#526177',True)
        box((122,y+43,956,y+120),15,'#F6F7FE' if u else '#F8FAFC',blue if 0<u<1 else '#E4E8F0')
        if u:
            txt(146,y+63,value[:math.ceil(u*len(value))]+('│' if u<1 else ''),35)
        if u==1:
            d.line([(914,y+80),(923,y+89),(940,y+70)],fill=green,width=4)
    txt(125,1582,'已保存到出差报告草稿箱' if done else '按记录匹配报告字段',31,green if done else '#64748B')
    return im

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as td:
        tail=Path(td)/'tail.mp4'
        enc=subprocess.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','fps=60','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(tail)],stdin=subprocess.PIPE)
        for n in range(240):enc.stdin.write(frame(n/30).tobytes())
        enc.stdin.close()
        if enc.wait():raise RuntimeError('Encoding failed')
        playlist=Path(td)/'cuts.txt'
        playlist.write_text(''.join("file '"+p.as_posix()+"'\n" for p in [OUT_MP4,tail]),'utf-8')
        # Map audio separately to continue the original soundtrack through the cut.
        subprocess.run([ff,'-v','error','-y','-f','concat','-safe','0','-i',str(playlist),'-i',str(OUT_MP4),'-map','0:v','-map','1:a','-c:v','copy','-af','apad','-c:a','aac','-b:a','192k','-t','26','-movflags','+faststart',str(out)],check=True)
