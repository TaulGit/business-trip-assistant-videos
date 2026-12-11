from pathlib import Path
import math
import subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

OUT = Path(__file__).resolve().parents[1] / '出差助手_三阶段进度顶栏_加高版.mp4'
W, H, FPS = 1080, 256, 60
LEFT, STEP, WIDTH = 36, 344, 320
STAGES = [('出差前', '发计划'), ('出差中', '随时记'), ('出差后', '生报告')]
S = 3
small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 32*S)
large = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 56*S)
paper = '#f6f8fe'
accent = '#5650d9'

@lru_cache(None)
def card(i, state):
    active = state == 'active'
    done = state == 'done'
    icon = Image.new('RGB', (55*S, 55*S), paper)
    d = ImageDraw.Draw(icon)
    def box(coords):
        return tuple(round((v-(23 if axis%2 else 0))*S) for axis,v in enumerate(coords))
    def line(points, col, width=2.2):
        d.line([box(p) for p in points], fill=col, width=round(width*S), joint='curve')
    color = 'white' if active else (accent if done else '#65738e')
    bg = accent if active else ('#e6e4ff' if done else '#e7ecf6')
    d.rounded_rectangle(box((0,23,54,77)), radius=16*S, fill=bg)
    if done:
        line([(14,50),(23,59),(40,40)],color,3)
    elif i == 0:
        line([(12,49),(41,37),(34,63),(25,54),(20,58),(20,52),(41,37)],color)
    elif i == 1:
        for x,height in zip((15,21,27,33,39),(8,18,28,15,9)):
            d.rounded_rectangle(box((x-1.4,50-height/2,x+1.4,50+height/2)),1*S,fill=color)
    else:
        line([(17,36),(32,36),(38,42),(38,64),(17,64),(17,36)],color)
        line([(31,36),(31,43),(38,43)],color)
        for y in (49,55):
            line([(22,y),(32,y)],color)
    im = Image.new('RGB', (WIDTH*S,182*S), paper)
    im.paste(icon.resize((72*S,72*S),Image.Resampling.LANCZOS), (0,70*S))
    d=ImageDraw.Draw(im)
    d.text((96*S,68*S), STAGES[i][0], font=small, anchor='lm', fill=accent if active else '#53617a')
    d.text((94*S,132*S), STAGES[i][1], font=large, anchor='lm', fill='#30268c' if active else '#42516c')
    return im.resize((WIDTH,182),Image.Resampling.LANCZOS)

def frame(n):
    t = n / FPS
    im = Image.new('RGB',(W,H),paper)
    for i in range(3):
        elapsed = t-20*i
        state = 'future' if elapsed<0 else ('active' if elapsed<20 else 'done')
        phase = elapsed if state=='active' else elapsed-20
        if state!='future' and 0<=phase<0.36 and (i!=0 or state=='done'):
            u=phase/.36
            tile=Image.blend(card(i,'future' if state=='active' else 'active'),card(i,state),u*u*(3-2*u))
        else:
            tile=card(i,state)
        x=LEFT+i*STEP
        im.paste(tile,(x,0))
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((x,202,x+WIDTH-1,214),6,fill='#d6dcec')
        f=min(1,max(0,elapsed/(20-1/FPS)))
        if elapsed>=0:
            end=x+round((WIDTH-1)*f)
            d.rounded_rectangle((x,202,max(x+11,end),214),6,fill=accent)
            if state=='active':
                d.ellipse((end-10,198,end+10,218),fill=accent)
                d.ellipse((end-3,205,end+3,211),fill='white')
    return im

if __name__=='__main__':
    proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT)],stdin=subprocess.PIPE)
    for n in range(60*FPS):
        proc.stdin.write(frame(n).tobytes())
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError('Video encoding failed')
