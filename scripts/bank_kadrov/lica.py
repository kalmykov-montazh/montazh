# Проверка банка на чужие лица и номера (29.12.2026): ищет лицо в каждом куске, складывает кадры в «Опись/_ревизия…/lica» для просмотра глазами. Обязательна перед показом новой пачки. Много ложных (кот, статуя, руль), поэтому решает глаз
import cv2,subprocess,glob,os,json,urllib.request
sh=lambda *a:subprocess.run(a,capture_output=True,text=True)
sh('rclone','copy','montazh:Брокер/Вставки/Живые кадры','b','--include','*.mp4','--transfers','8')
urllib.request.urlretrieve('https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx','y.onnx')
print('модель',os.path.getsize('y.onnx'))
det=cv2.FaceDetectorYN.create('y.onnx','',(1080,1920),0.6,0.3,5000)
F=sorted(glob.glob('b/*/*.mp4'));R=[];os.makedirs('o/lica',exist_ok=True);os.makedirs('o/avto',exist_ok=True)
CARS=('Круизный лайнер','Лужи и листья','Техосмотр','Забитая парковка','Эвакуатор грузит','Подъёмник','Мебель грузят','Улицы испанского','Башни Серранос','Шоссе с моста','Харьков из машины','Машина в снегу','Машина на заправке','Жёлтая наклейка','Встреч','За рулём','Туристический паровозик','Салют в конце','Чашка кофе','Дворец с лепным')
for i,f in enumerate(F):
    c=cv2.VideoCapture(f);n=int(c.get(7));best=(0,None,0);k=0
    while True:
        ok,im=c.read()
        if not ok:break
        if k%6==0:
            _,r=det.detect(im)
            if r is not None:
                m=max(r,key=lambda z:z[3])
                if m[3]>best[0]:best=(float(m[3]),im.copy(),k/30);bx=[int(v) for v in m[:4]]
        k+=1
    R.append(dict(i=i,f=f[2:],h=round(best[0]),t=round(best[2],1)))
    if best[0]>=45:
        im=best[1];x,y,w,h=bx;cv2.rectangle(im,(x,y),(x+w,y+h),(0,0,255),3);cv2.imwrite(f'o/lica/{i:03d}.jpg',cv2.resize(im,(540,960)),[1,85])
    if any(os.path.basename(f).startswith(p) for p in CARS):
        L=[]
        for q in (.1,.5,.9):
            c=cv2.VideoCapture(f);c.set(1,int(n*q));ok,im=c.read()
            if ok:L.append(im)
        cv2.imwrite(f'o/avto/{i:03d}.jpg',cv2.hconcat(L)[500:1700],[1,82])
json.dump(R,open('o/r.json','w'),ensure_ascii=False)
sh('rclone','copy','o','montazh:Брокер/работа/Опись/_ревизия 28.12/lica')
print('кусков',len(R),'лицо от 45 точек',sum(x['h']>=45 for x in R),'от 90',sum(x['h']>=90 for x in R),'машины',len(glob.glob('o/avto/*')))
print([(x['i'],x['h']) for x in R if x['h']>=45])
