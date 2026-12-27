"""Горы Гарби 27.12.2026: 2 ролика без голоса и 6 сторис, всё без звука (музыку Евгений ставит в соцсети сам).
Куски: (файл, начало, длина). Видео с очков 3:4 режутся до 9:16 по центру и чуть ярче, HDR приводится к обычному цвету."""
import subprocess,os,sys
from PIL import Image,ImageDraw,ImageFont,ImageOps
D=os.path.dirname(os.path.abspath(__file__)); FT=D+"/../../../fonts/montserrat-800.ttf"; W,H=1080,1920
def run(*a): subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*map(str,a)],check=True)
def tr(f): return subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=color_transfer","-of","csv=p=0",f],capture_output=True,text=True).stdout
def kus(f,s,d,out):
    src="v/"+f+".mp4"; ochki=f.count("_")>1
    vf="crop='min(iw,ih*9/16)':ih,scale=1080:1920:flags=lanczos,setsar=1"
    if any(x in tr(src) for x in("arib-std-b67","smpte2084")):
        vf="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,"+vf; print("HDR",f)
    if ochki: vf+=",eq=contrast=1.14:saturation=1.3:gamma=0.94"
    run("-ss",s,"-t",d,"-i",src,"-an","-vf",vf+",fps=30,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf",12,out)
def png(name,lines,y,size,kind="b"):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); f=ImageFont.truetype(FT,size); lh=int(size*1.62)
    for l in lines:
        w=d.textlength(l,font=f); px=int(size*.46); x=(W-w)/2; assert w+2*px<W-60,l
        d.rectangle([x-px,y,x+w+px,y+lh],fill=(255,212,0,255) if kind=="y" else (15,15,18,225))
        d.text((W/2,y+lh/2),l,font=f,anchor="mm",fill=(15,15,18) if kind=="y" else (255,255,255)); y+=lh
    im.save(name)
def sbor(kuski,nadp,out,cover=None,y=1230):
    """nadp: [(строки, с, по, цвет)] cover: (кусок, секунда в нём, строки)"""
    b=out[:-4]; inp=[]; n=0
    for i,(f,s,d) in enumerate(kuski): kus(f,s,d,f"_{i}.mp4")
    off=0
    if cover:
        run("-ss",cover[1],"-i",f"_{cover[0]}.mp4","-frames:v",1,"_c.png"); png("_ct.png",cover[2],1180 if y>900 else 290,92,"y")
        Image.alpha_composite(Image.open("_c.png").convert("RGBA"),Image.open("_ct.png")).convert("RGB").save(b+".jpg",quality=93)
        inp+=["-loop",1,"-framerate",30,"-t",4/30,"-i",b+".jpg"]; n=1; off=4/30
    for i in range(len(kuski)): inp+=["-i",f"_{i}.mp4"]; n+=1
    fc="".join(f"[{i}:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{i}];" for i in range(n))+"".join(f"[v{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0[b0]"
    for j,(l,a,z,k) in enumerate(nadp):
        png(f"_t{j}.png",l,y,58,k); inp+=["-i",f"_t{j}.png"]
        fc+=f";[b{j}][{n+j}:v]overlay=0:0:enable='between(t,{a+off:.3f},{z+off:.3f})'[b{j+1}]"
    T=sum(k[2] for k in kuski)+off; k=n+len(nadp); inp+=["-f","lavfi","-t",T,"-i","anullsrc=r=48000:cl=stereo"]
    run(*inp,"-filter_complex",fc,"-map",f"[b{len(nadp)}]","-map",f"{k}:a","-t",T,"-c:v","libx264","-preset","medium","-crf",18,"-maxrate","12M","-bufsize","18M","-pix_fmt","yuv420p","-c:a","aac","-b:a","96k","-map_metadata",-1,"-movflags","+faststart",out)
O1,O2="20261227_163147_00e83433","20261227_163329_b4041c0a"
KOT,KOT2,LAZ,DAL,DOR,VID="20261227_162415","20261227_162324","20261227_162816","20261227_161258","20261227_160004","20261227_162851"
FILES=[O1,O2,KOT,KOT2,LAZ,DAL,DOR,VID]
if __name__=="__main__":
    sbor([(O2,.2,3.4),(O1,56.0,2.4),(O1,70.5,2.0),(O1,79.6,4.0),(O1,91.8,1.6),(VID,5.0,3.6)],
      [(["Больше меня","с собой не бери"],0,5.8,"y"),(["На месте было","не страшно"],5.8,11.8,"b"),(["Страшно стало,","когда посмотрел видео"],11.8,99,"y")],"rolik1.mp4",(0,2.9,["БОЛЬШЕ МЕНЯ","С СОБОЙ","НЕ БЕРИ"]))
    sbor([(KOT,0,2.4),(KOT2,14.9,4.8),(KOT,15.2,4.5),(KOT,9.6,3.2)],
      [(["Поднялся на гору,","а там живут они"],0,4.6,"y"),(["Высота почти","600 метров"],4.6,9.6,"b"),(["Гора Гарби,","45 минут от Валенсии"],9.6,99,"y")],"rolik2.mp4",(0,.6,["КОТЫ","НА КРАЮ","ОБРЫВА"]),y=320)
    sbor([(DOR,1.0,4.8)],[(["Воскресенье,","45 минут от Валенсии"],0,99,"y")],"Сторис 1 Едем в горы.mp4")
    sbor([(DAL,5.2,8.0)],[(["С горы видно","порт и море"],0,99,"y")],"Сторис 2 Порт и море.mp4")
    sbor([(KOT,15.2,4.5),(KOT,0,2.4)],[(["А на скале","живут коты"],0,99,"y")],"Сторис 3 Коты на скале.mp4",y=320)
    sbor([(LAZ,9.5,8.0)],[(["Видите их?"],0,3.2,"y"),(["Это скалолазы"],3.2,99,"y")],"Сторис 4 Скалолазы.mp4")
    sbor([(O1,79.6,4.0),(O2,.2,3.4)],[(["Больше меня","с собой не бери"],0,99,"y")],"Сторис 5 Не бери меня.mp4")
    im=ImageOps.exif_transpose(Image.open("v/nebo.jpg")).convert("RGB"); im=ImageOps.fit(im,(1620,2880),Image.LANCZOS,centering=(.5,.3)); im.save("_n.jpg",quality=95)
    png("_nt.png",["Домой ехал","под таким небом"],1230,58,"y")
    run("-loop",1,"-framerate",30,"-t",6,"-i","_n.jpg","-i","_nt.png","-f","lavfi","-t",6,"-i","anullsrc=r=48000:cl=stereo","-filter_complex","[0:v]zoompan=z='1+0.0006*on':x='iw/2-iw/zoom/2':y='ih/3-ih/zoom/3':d=1:s=1080x1920:fps=30[a];[a][1:v]overlay=0:0,format=yuv420p[v]","-map","[v]","-map","2:a","-t",6,"-c:v","libx264","-crf",18,"-c:a","aac","-map_metadata",-1,"-movflags","+faststart","Сторис 6 Закат.mp4")
