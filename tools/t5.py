from asc import *
import json
a='6799928926'
vs=asc('GET',f'/v1/apps/{a}/appStoreVersions')['data']
v=vs[0];print(v['attributes'])
print(asc('GET',f'/v1/appStoreVersions/{v["id"]}/appStoreReviewDetail')['data']['attributes'])
print(asc('GET',f'/v1/appStoreVersions/{v["id"]}/appStoreVersionLocalizations')['data'][0]['id'])
i=asc('GET',f'/v1/apps/{a}/appInfos')['data'][0]
print(i['id'],i['attributes'])
print(json.dumps(asc('GET',f'/v1/appInfos/{i["id"]}/ageRatingDeclaration')['data']['attributes']))
print(asc('GET',f'/v1/appInfos/{i["id"]}?include=primaryCategory,primarySubcategoryOne')['data']['relationships']['primaryCategory'])
