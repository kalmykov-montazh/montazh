# karty_vstavit.py — заменить нарисованные скриптом карточки в cfg.py на карточки Мус (nz/karty/<имя>.png)
import runpy,os,sys
K='/home/claude/nz/karty/'
M={'k02':['k02_vo',None,'k02_l'],'k06':[None,'k06_vs','k06_vs2',None],'k07':[None,'k07_g',None,None,'k07_vs'],'k09':[None,None,'k09_vo','k09_vs'],'k10':[None,'k10_b',None],'k11':[None,'k11_vs','k11_vs2',None],'k13':[None,'k13_vs','k13_l'],'k15':[None,'k15_c',None,'k15_c2','k15_vs'],'k17':[None,'k17_l',None],
'l07':[None,None,'l07_l',None,'l07_c'],'l16':['l16_vo','l16_s','l16_vs'],'l17':[None,'l17_s',None,'l17_vs'],'l19':['l19_c','l19_c2','l19_l',None,None],'m08':[None,'m08_c','m08_c2','m08_l',None],'m15':[None,'m15_l',None],'p01':['p01_vo',None,'p01_c',None],'p05':['p05_c','p05_l',None,'p05_c2',None],'p30':['p30_c',None,'p30_l'],'p31':[None,'p31_vo','p31_l'],
'p33':['p33_c','p33_c2',None,'p33_vs','p33_c3'],'p37':['p37_l',None,'p37_c','p37_l2'],'p38':['p38_vs',None,'p38_l'],'p40':[None,'p40_vs','p40_b'],'p42':[None,'p42_vo','p42_vs'],'p57':['p57_c','p57_l','p57_c2','p57_l2',None],'p59':[None,'p59_vo','p59_vs','p59_c'],'p60':[None,'p60_vo','p60_c','p60_l']}
def go(i):
    f=f'/home/claude/kl/{i}/cfg.py'; b=f'/home/claude/kl/{i}/cfg_do_kart.py'; s=open(f).read()
    if not os.path.exists(b): open(b,'w').write(s)
    C=runpy.run_path(b); out=[]; assert len(C['cards'])==len(M[i]),(i,len(C['cards']))
    for c,m in zip(C['cards'],M[i]):
        if m is None: out.append(c)
        elif m.endswith('_vo'): out.append(c[:2]+('vopros','png:'+K+m[:-1]+'.png','png:'+K+m[:-2]+'o.png',c[-1]))
        else: out.append(c[:2]+('png',K+m+'.png'))
        if m:
            for q in ([m[:-1],m[:-2]+'o'] if m.endswith('_vo') else [m]): assert os.path.exists(K+q+'.png'),q
    L=[('cards='+repr(out)) if l.startswith('cards=') else l for l in s.split('\n')]; open(f,'w').write('\n'.join(L)); print(i,'ok')
if __name__=='__main__':
    for i in sys.argv[1:] or M: go(i)
