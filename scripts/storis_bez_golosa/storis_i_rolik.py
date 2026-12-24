from mk import *
def join(clips,out,ov,audio=None,cover=None):
    """ov: [(png,с,по)]"""
    inp=[];n=0
    if cover: inp+=["-loop",1,"-framerate",30,"-t",4/30,"-i",cover];n+=1
    for c,s,d in clips: inp+=["-ss",s,"-t",d,"-i",c+".mp4"];n+=1
    fc="".join(f"[{i}:v]fps=30,scale=1080:1920,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{i}];" for i in range(n))+"".join(f"[v{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0[b0];"
    off=4/30 if cover else 0
    for j,(p,a,b) in enumerate(ov):
        inp+=["-i",p]; fc+=f"[b{j}][{n+j}:v]overlay=0:0:enable='between(t,{a+off:.3f},{b+off:.3f})'[b{j+1}];"
    fc=fc.rstrip(";");m=["-map",f"[b{len(ov)}]"]
    T=sum(c[2] for c in clips)+off
    if audio:
        k=n+len(ov); inp+=["-ss",audio[1],"-t",T,"-i",audio[0]]
        fc+=f";[{k}:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,afade=t=in:d=0.3,afade=t=out:st={T-1.5:.2f}:d=1.5[a]";m+=["-map","[a]","-c:a","aac","-b:a","192k"]
    run(*inp,"-filter_complex",fc,*m,"-t",T,"-c:v","libx264","-preset","medium","-crf",18,"-maxrate","10M","-bufsize","15M","-pix_fmt","yuv420p","-map_metadata",-1,"-movflags","+faststart",out)
Y,B="y","b"
png("s1.png",[(["Валенсия,","площадь мэрии"],1200,54,Y),(["Угадайте, это статуя","или живой человек"],1410,50,B)])
png("s2.png",[(["Мужчина бросил","ему монетку"],1200,54,Y),(["А статуя взяла","и пожала ему руку"],1410,50,B)])
png("s2a.png",[(["Мужчина бросил","ему монетку"],1200,54,Y)])
png("s3.png",[(["У него в руках","молоток и зубило"],1200,54,Y),(["Павлин давно готов,","а он всё работает"],1410,50,B)])
png("s4.png",[(["Будете гулять","у ёлки на площади"],1200,54,Y),(["Найдите его,","монетку не жалейте"],1410,50,B)])
join([("a",0,4.9)],"Сторис 1 Статуя или человек.mp4",[("s1.png",0,9)])
join([("b",0,2.0),("c",0,4.6)],"Сторис 2 Пожал руку.mp4",[("s2a.png",0,3.0),("s2.png",3.0,9)])
join([("d",0,5.6)],"Сторис 3 Павлин.mp4",[("s3.png",0,9)])
join([("e",0,2.3),("f",0,4.6)],"Сторис 4 Найдите его.mp4",[("s4.png",0,9)])
png("r1.png",[(["Что будет, если бросить","монетку этой статуе?"],1330,56,Y)])
png("r2.png",[(["Статуя наклонится","и пожмёт вам руку"],1330,56,Y)])
png("r3.png",[(["Это живой человек","в костюме скульптора"],1330,56,B)])
png("r4.png",[(["Он сидит на площади мэрии","в Валенсии, прямо у ёлки"],1330,52,B)])
png("r5.png",[(["Встретите его,","не жалейте монетку"],1330,56,Y)])
run("-ss",1.25,"-i","c.mp4","-frames:v",1,"cv0.png")
png("cvt.png",[(["СТАТУЯ","ПОЖАЛА РУКУ"],1160,96,Y),(["Валенсия, площадь мэрии"],1490,54,B)])
Image.alpha_composite(Image.open("cv0.png").convert("RGBA"),Image.open("cvt.png")).convert("RGB").save("обложка.jpg",quality=93)
R=[("b",0,2.0),("c",0,4.6),("d",0,4.2),("e",0,2.3),("f",0,4.6)]
OV=[("r1.png",0,2.9),("r2.png",2.9,6.6),("r3.png",6.6,10.8),("r4.png",10.8,14.3),("r5.png",14.3,30)]
M="/mnt/user-data/uploads/Монтаж!/Брокер/Вставки/Музыка FreePD/"
import sys
join(R,"!!! ВАЛЕНСИЯ Статуя пожала руку.mp4",OV,(M+"upbeat - Be Chillin.mp3",float(sys.argv[1])),"обложка.jpg")
join(R,"вариант 2 с другой музыкой.mp4",OV,(M+"romantic - Pina Colada.mp3",float(sys.argv[2])),"обложка.jpg")
