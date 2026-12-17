import os,time,json,base64,sys,re,urllib.request,urllib.error
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec,utils
API='https://api.appstoreconnect.apple.com'
def b(x):return base64.urlsafe_b64encode(x).rstrip(b'=').decode()
def token():
    k=re.sub(r'-----[^-]+-----|\s','',os.environ['ASC_PRIVATE_KEY'])
    pem=('-----BEGIN PRIVATE KEY-----\n'+'\n'.join(k[i:i+64] for i in range(0,len(k),64))+'\n-----END PRIVATE KEY-----\n').encode()
    key=serialization.load_pem_private_key(pem,None)
    h=b(json.dumps({'alg':'ES256','kid':os.environ['ASC_KEY_ID'],'typ':'JWT'}).encode())
    n=int(time.time());p=b(json.dumps({'iss':os.environ['ASC_ISSUER_ID'],'iat':n,'exp':n+900,'aud':'appstoreconnect-v1'}).encode())
    r,s=utils.decode_dss_signature(key.sign(f'{h}.{p}'.encode(),ec.ECDSA(hashes.SHA256())))
    return f'{h}.{p}.'+b(r.to_bytes(32,'big')+s.to_bytes(32,'big'))
def asc(m,route,body=None,raw=False):
    url=route if route.startswith('http') else API+route
    req=urllib.request.Request(url,method=m,data=json.dumps(body).encode() if body else None,headers={'Authorization':'Bearer '+token(),**({'Content-Type':'application/json'} if body else {})})
    try:
        r=urllib.request.urlopen(req);d=r.read()
        return d if raw else (json.loads(d) if d else {})
    except urllib.error.HTTPError as e:
        print('ERR',m,route,e.code,e.read().decode()[:1500]);return None
