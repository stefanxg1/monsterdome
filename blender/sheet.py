import bpy, numpy as np, os, sys
H=os.path.dirname(os.path.abspath(__file__)); N=os.environ['SHEET'].split(','); k=600; C=min(int(os.environ.get('COLS', 4)),len(N)); R=-(-len(N)//C); out=np.ones((R*2*k,C*k,4),np.float32); out[...,:3]=(.74,.82,.95)
for i,n in enumerate(N):
    for v in (0,1):
        im=bpy.data.images.load(f'{H}/out/{n}_{v}.png'); a=np.array(im.pixels[:],np.float32).reshape(k,k,4)[::-1]; y,x=(i//C*2+v)*k,i%C*k; t=a[...,3:]; out[y:y+k,x:x+k,:3]=a[...,:3]*t+out[y:y+k,x:x+k,:3]*(1-t)
o=bpy.data.images.new('s',C*k,R*2*k); o.pixels.foreach_set(np.ascontiguousarray(out[::-1]).ravel()); o.file_format='JPEG'; o.save(filepath=H+'/out/sheet.jpg',quality=85); print('PROBE sheet')
