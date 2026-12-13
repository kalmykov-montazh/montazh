import json
SK='/home/claude/sk'
E=json.load(open(f'{SK}/v2/prep/edl.json'))
SP=E['speed'];OFF=E['off']
def words():
    WO=[]
    for i,(k,s,e) in enumerate(E['edl']):
        for a,b,w in json.load(open(f'{SK}/golosa/{k}.fw.json')):
            if a>=s-0.05 and b<=e+0.05:
                WO.append([OFF[i]+(a-s)/SP,OFF[i]+(b-s)/SP,w,k,a,i])
    return WO
