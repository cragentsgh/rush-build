from asc import *
for a in asc('GET','/v1/apps')['data']:print(a['id'],a['attributes']['name'],a['attributes']['bundleId'])
