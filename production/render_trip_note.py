from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from pathlib import Path
import imageio_ffmpeg,subprocess,math
from textwrap import wrap
root=Path(__file__).parent
out=Path(__file__).resolve().parents[1] / '出差助手_出差中随时记.mp4'
voice='今天到海桐市，拜访一家制造企业。试点进展顺利。生产预测模型是这个月的重点，需要技术支持。他们还想建个设备监测平台。'
notes=['今日走访海桐市一家制造企业。','1. 试点项目进展顺利。','2. 本月重点是生产预测模型，','   需要技术支持。','3. 客户计划搭建设备监测平台。']
reply=['已保存本次出差记录。','走访地点　海桐市','客户类型　制造企业','项目进展　试点正常推进','本月重点　生产预测模型','待办事项','协调模型项目的技术支持，','跟进设备监测平台建设需求。','有新的进展，可以继续告诉我。']
ink='#202838'; accent='#5851cf'; mute='#626b80'
@lru_cache(None)
def font(n,b):return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n)
def txt(p,s,n=25,c=ink,b=False):d.text(p,s,font=font(n,b),fill=c,anchor='lt')
def box(r,col,rad=16):d.rounded_rectangle(r,rad,fill=col)
avatar=Image.open(root/'assets/assistant_avatar.png').convert('RGBA').resize((47,47))
def bot(y):
    im.paste(avatar,(64,y),avatar)
def render(t):
    global im,d
    im=Image.new('RGB',(720,1280),'#f3f5fb');d=ImageDraw.Draw(im)
    title='随口记下走访进展' if t<9.4 else '口述内容自动整理' if t<12.4 else '出差进展已记入聊天'
    txt((46,113),'出差中  /  随时记',23,accent,True);txt((44,153),title,42,ink,True)
    box((34,231,686,1255),'#171c28',48);box((43,240,677,1246),'#eef0f4',40)
    txt((77,265),'14:32',18,ink,True);box((304,250,416,273),'#171c28');txt((574,265),'5G  ▰',17)
    txt((66,315),'‹',36);txt((300,316),'出差助手',29,ink,True)
    d.line((52,369,667,369),fill='#dadde6')
    if t<12.4:
        bot(412);box((120,411,556,501),'white');txt((140,430),'今天的走访有什么进展？');txt((140,463),'可以直接说给我听。')
        box((61,620,659,936),'white',21)
        state='正在听写' if t<9.4 else '正在优化识别结果' if t<10.6 else '已整理为 3 条要点'
        txt((84,646),state,22,accent,True)
        if t<9.4:
            draft=voice[:int(len(voice)*min(1,max(0,(t-.16)/9.0)))].replace('监测','检测')
            lines=wrap(draft,19)
        else:
            k=min(5,int((t-9.4)*4.6)+1)
            lines=notes[:k]
        for i,l in enumerate(lines):txt((84,699+i*39),l,27)
        box((549,878,637,922),'#a22d49' if 12.2<t else '#dc495b',10);txt((569,889),'发送',22,'white',True)
        if t<9.4:
            for i in range(39):
                h=5+abs(math.sin(t*12+i*.6)*math.cos(i*.23+t))*35
                box((203+i*8,1030-h,207+i*8,1030+h),accent,2)
            txt((288,1112),'语音输入中',26,mute)
        else:
            for row,keys in enumerate(['QWERTYUIOP','ASDFGHJKL','ZXCVBNM']):
                start=360-len(keys)*29
                for j,k in enumerate(keys):
                    x=start+58*j;y=966+row*62;box((x,y,x+51,y+51),'white',7);txt((x+16,y+14),k,20)
        if 12.12<t<12.4:d.ellipse((569,875,622,928),outline=accent,width=3)
    else:
        box((190,403,653,606),'#dce5ff')
        for i,l in enumerate(notes):txt((207,420+35*i),l,23)
        bot(634)
        if t<13.45:
            box((122,632,378,700),'white');txt((142,653),'正在思考'+'·'*(1+int(t*5)%3),23,mute)
        else:
            count=int((t-13.45)*24)
            shown=[]
            for line in reply:
                if count<=0:break
                shown.append(line[:count]);count-=len(line)
            box((120,632,643,697+len(shown)*42),'white')
            for i,l in enumerate(shown):txt((140,655+i*42),l,24,accent if i in (0,5) else ink,i in (0,5))
        box((67,1150,650,1213),'white');txt((91,1171),'说点什么…',23,mute)
    box((286,1227,434,1232),'#282e39',3)
    return im
exe=imageio_ffmpeg.get_ffmpeg_exe()
p=subprocess.Popen([exe,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-i',str(root/'trip_dictation.wav'),'-af','atempo=1.25,adelay=160,apad','-t','20','-vf','scale=1080:1920:flags=lanczos,fps=60','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for i in range(600):p.stdin.write(render(i/30).tobytes())
p.stdin.close()
assert p.wait()==0
