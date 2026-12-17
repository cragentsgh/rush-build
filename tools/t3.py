from asc import *
r=asc('POST','/v1/apps',{'data':{'type':'apps','attributes':{'name':'Color Rush','primaryLocale':'en-US','sku':'colorrush','bundleId':'com.nikkyamresh.colorrush'}}})
print(r)
