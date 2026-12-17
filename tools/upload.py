import sys,os,hashlib,urllib.request
from asc import *
app,ipa,ver,bld=sys.argv[1:5]
bu=asc('POST','/v1/buildUploads',{'data':{'type':'buildUploads','attributes':{'cfBundleShortVersionString':ver,'cfBundleVersion':bld,'platform':'IOS'},'relationships':{'app':{'data':{'type':'apps','id':app}}}}})
bid=bu['data']['id']
data=open(ipa,'rb').read()
f=asc('POST','/v1/buildUploadFiles',{'data':{'type':'buildUploadFiles','attributes':{'fileName':os.path.basename(ipa),'fileSize':len(data),'uti':'com.apple.ipa','assetType':'ASSET'},'relationships':{'buildUpload':{'data':{'type':'buildUploads','id':bid}}}}})
fid=f['data']['id']
for op in f['data']['attributes']['uploadOperations']:
    chunk=data[op['offset']:op['offset']+op['length']]
    req=urllib.request.Request(op['url'],data=chunk,method=op['method'],headers={h['name']:h['value'] for h in op['requestHeaders']})
    print(op['offset'],urllib.request.urlopen(req).status)
r=asc('PATCH',f'/v1/buildUploadFiles/{fid}',{'data':{'type':'buildUploadFiles','id':fid,'attributes':{'uploaded':True}}})
print(r and r['data']['attributes'].get('assetDeliveryState'))
print('upload',bid)
