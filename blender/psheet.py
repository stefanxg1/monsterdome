import bpy, numpy as np, os
H=os.path.dirname(os.path.abspath(__file__)); W=['chomp','yeti','goo']; k=500; out=np.ones((2*k,3*k,4),np.float32)
for i,(n,bg) in enumerate(zip(W,((1,.75,.1),(1,.35,.72),(.15,.65,1)))):
    for v,c in enumerate('ab'):
        im=bpy.data.images.load(f'{H}/out/poster_{n}_{c}.webp'); w=im.size[0]; a=np.array(im.pixels[:],np.float32).reshape(w,w,4)[::-1]; ix=np.arange(k)*w//k; a=a[ix][:,ix]; t=a[...,3:]; out[v*k:v*k+k,i*k:i*k+k,:3]=a[...,:3]*t+np.array(bg)*(1-t)
o=bpy.data.images.new('s',3*k,2*k); o.pixels.foreach_set(np.ascontiguousarray(out[::-1]).ravel()); o.file_format='JPEG'; o.save(filepath=H+'/out/psheet.jpg',quality=85); print('PROBE sheet')
