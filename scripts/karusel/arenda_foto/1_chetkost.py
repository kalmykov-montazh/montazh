import zipfile,pickle,numpy as np,onnx,onnxruntime as ort,cv2,sys,glob,os,time
from onnx import helper as h,numpy_helper as nh,TensorProto as T
def load(p):
    z=zipfile.ZipFile(p);pk=[n for n in z.namelist() if n.endswith('data.pkl')][0];root=pk[:-8]
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if n=='_rebuild_tensor_v2':
                def f(st,off,size,stride,*a):
                    a=np.frombuffer(z.read(root+'data/'+st),dtype=np.float32);k=int(np.prod(size));return a[off:off+k].reshape(size).copy()
                return f
            if n=='OrderedDict':
                import collections;return collections.OrderedDict
            if n.endswith('Storage'):return n
            raise pickle.UnpicklingError(m+n)
        def persistent_load(s,pid):return pid[2]
    return U(z.open(pk)).load()
d=load('g.pth');d=d.get('params',d)
ks=sorted({int(k.split('.')[1]) for k in d});I=[];N=[];x='x'
for k in ks:
    w=d[f'body.{k}.weight'];o=f'o{k}'
    if w.ndim==4:
        I+=[nh.from_array(w,f'w{k}'),nh.from_array(d[f'body.{k}.bias'],f'b{k}')]
        N.append(h.make_node('Conv',[x,f'w{k}',f'b{k}'],[o],kernel_shape=[3,3],pads=[1]*4))
    else:
        I.append(nh.from_array(w.reshape(-1,1,1),f'w{k}'));N.append(h.make_node('PRelu',[x,f'w{k}'],[o]))
    x=o
N.append(h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'))
I.append(nh.from_array(np.array([1,1,4,4],np.float32),'sc'))
N.append(h.make_node('Resize',['x','','sc'],['up'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'))
N.append(h.make_node('Add',['ps','up'],['y']))
g=h.make_graph(N,'g',[h.make_tensor_value_info('x',T.FLOAT,[1,3,None,None])],[h.make_tensor_value_info('y',T.FLOAT,None)],I)
m=h.make_model(g,opset_imports=[h.make_opsetid('',17)]);m.ir_version=9
s=ort.InferenceSession(m.SerializeToString())
os.makedirs('/home/claude/ba090/up',exist_ok=True)
for f in sorted(glob.glob('/home/claude/ba090/src/*.jpg')):
    t=time.time();a=cv2.imread(f)[:,:,::-1].astype(np.float32)/255
    y=s.run(None,{'x':a.transpose(2,0,1)[None].copy()})[0][0].transpose(1,2,0)
    y=(y.clip(0,1)*255).round().astype(np.uint8)[:,:,::-1]
    base=cv2.resize(cv2.imread(f),(y.shape[1],y.shape[0]),interpolation=cv2.INTER_CUBIC)
    y=cv2.addWeighted(y,.85,base,.15,0)
    cv2.imwrite('/home/claude/ba090/up/'+os.path.basename(f),y,[1,95]);print(f,y.shape,round(time.time()-t,1))
