from asc import *
import json
print(json.dumps(asc('GET','/v1/apps'),indent=1)[:1500])
print(json.dumps(asc('GET','/v1/bundleIds?filter[identifier]=com.nikkyamresh.colorrush'),indent=1)[:800])
print([ (c['id'],c['attributes']['certificateType']) for c in asc('GET','/v1/certificates')['data']])
