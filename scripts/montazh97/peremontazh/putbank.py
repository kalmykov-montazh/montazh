import sys
from PIL import Image
# putbank.py имя файл …  — картинка из просмотра Muse: срезаем скруглённые углы
a=sys.argv[1:]
for n,f in zip(a[::2],a[1::2]):
    im=Image.open(f).convert('RGB'); w,h=im.size; im=im.crop((16,12,w-16,h-12)); im.save(f'bank/{n}.png'); print(n,im.size)
