from asc import *
for a in ['6799928926','6780700182']:
    for v in asc('GET',f'/v1/apps/{a}/appInfos')['data']:
        for l in asc('GET',f'/v1/appInfos/{v["id"]}/appInfoLocalizations')['data']:print(l['attributes'])
    for v in asc('GET',f'/v1/apps/{a}/appStoreVersions')['data']:
        for l in asc('GET',f'/v1/appStoreVersions/{v["id"]}/appStoreVersionLocalizations')['data']:print({k:str(x)[:80] for k,x in l['attributes'].items()})
