import json,struct,numpy as np
import os; R=os.environ["TURTLE_SOURCE"].rstrip("/")+"/"
b=open(os.environ.get('TURTLE_GLB') or R+'model-55f2.glb','rb').read(); l=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+l]); B=b[28+l:]
T={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}; N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; d=np.dtype(T[a['componentType']]); n=N[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride') or d.itemsize*n
    return np.stack([np.frombuffer(B,d,n,o+k*s) for k in range(a['count'])]) if s!=d.itemsize*n else np.frombuffer(B,d,n*a['count'],o).reshape(-1,n)
