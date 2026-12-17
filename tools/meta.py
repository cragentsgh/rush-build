import sys,json,os,hashlib,urllib.request,time
from asc import *
app=sys.argv[1]
SITE='https://cragentsgh.github.io/colorrush-site'
def ok(r,label):print(label,'OK' if r is not None else 'FAILED');return r
# app info
info=asc('GET',f'/v1/apps/{app}/appInfos')['data'][0]['id']
ok(asc('PATCH',f'/v1/appInfos/{info}',{'data':{'type':'appInfos','id':info,'relationships':{'primaryCategory':{'data':{'type':'appCategories','id':'GAMES'}},'primarySubcategoryOne':{'data':{'type':'appCategories','id':'GAMES_ACTION'}},'primarySubcategoryTwo':{'data':{'type':'appCategories','id':'GAMES_CASUAL'}}}}}),'categories')
for l in asc('GET',f'/v1/appInfos/{info}/appInfoLocalizations')['data']:
    ok(asc('PATCH',f'/v1/appInfoLocalizations/{l["id"]}',{'data':{'type':'appInfoLocalizations','id':l['id'],'attributes':{'subtitle':'One tap. One color.','privacyPolicyUrl':SITE+'/privacy/'}}}),'infoloc')
# age rating
ar=asc('GET',f'/v1/appInfos/{info}/ageRatingDeclaration')['data']['id']
none={k:'NONE' for k in ['alcoholTobaccoOrDrugUseOrReferences','contests','gamblingSimulated','gunsOrOtherWeapons','medicalOrTreatmentInformation','profanityOrCrudeHumor','sexualContentGraphicAndNudity','sexualContentOrNudity','horrorOrFearThemes','matureOrSuggestiveThemes','violenceCartoonOrFantasy','violenceRealisticProlongedGraphicOrSadistic','violenceRealistic']}
fal={k:False for k in ['advertising','gambling','healthOrWellnessTopics','lootBox','messagingAndChat','parentalControls','ageAssurance','socialMedia','unrestrictedWebAccess','userGeneratedContent']}
ok(asc('PATCH',f'/v1/ageRatingDeclarations/{ar}',{'data':{'type':'ageRatingDeclarations','id':ar,'attributes':{**none,**fal}}}),'agerating')
# version
vs=asc('GET',f'/v1/apps/{app}/appStoreVersions')['data']
v=vs[0];vid=v['id']
ok(asc('PATCH',f'/v1/appStoreVersions/{vid}',{'data':{'type':'appStoreVersions','id':vid,'attributes':{'copyright':'2026 Nikky Amresh','releaseType':'AFTER_APPROVAL'}}}),'version')
desc="""Color Rush is a one-tap arcade game. Tap to bounce your ball upward and pass only through the part of each ring that matches your color. Touch any other color and it is over.

- One-tap controls, easy to learn and hard to put down
- Neon visuals, particle bursts and satisfying haptics
- Works fully offline
- Tracks your best score on your device
- No ads, no accounts, no tracking

How high can you rush?"""
for l in asc('GET',f'/v1/appStoreVersions/{vid}/appStoreVersionLocalizations')['data']:
    ok(asc('PATCH',f'/v1/appStoreVersionLocalizations/{l["id"]}',{'data':{'type':'appStoreVersionLocalizations','id':l['id'],'attributes':{'description':desc,'keywords':'arcade,one tap,reflex,color,ball,neon,casual,offline,endless,rings,skill','supportUrl':SITE+'/support/','marketingUrl':SITE+'/','promotionalText':'Tap, bounce and match your color. Simple to start, tough to master.'}}}),'versionloc')
    lid=l['id']
# review detail
ok(asc('POST','/v1/appStoreReviewDetails',{'data':{'type':'appStoreReviewDetails','attributes':{'contactFirstName':'Nikky','contactLastName':'Amresh','contactPhone':'+918800900692','contactEmail':'nikky@algofunds.in','demoAccountRequired':False,'notes':'Single-player offline arcade game. No login required. Haptic feedback requires a physical device.'},'relationships':{'appStoreVersion':{'data':{'type':'appStoreVersions','id':vid}}}}}),'review')
# screenshots
def shots(setType,prefix):
    s=asc('POST','/v1/appScreenshotSets',{'data':{'type':'appScreenshotSets','attributes':{'screenshotDisplayType':setType},'relationships':{'appStoreVersionLocalization':{'data':{'type':'appStoreVersionLocalizations','id':lid}}}}})
    if not s:return
    sid=s['data']['id']
    for i in range(1,5):
        p=f'../shots/{prefix}-{i}.png';d=open(p,'rb').read()
        r=asc('POST','/v1/appScreenshots',{'data':{'type':'appScreenshots','attributes':{'fileName':os.path.basename(p),'fileSize':len(d)},'relationships':{'appScreenshotSet':{'data':{'type':'appScreenshotSets','id':sid}}}}})
        if not r:return
        for op in r['data']['attributes']['uploadOperations']:
            urllib.request.urlopen(urllib.request.Request(op['url'],data=d[op['offset']:op['offset']+op['length']],method=op['method'],headers={h['name']:h['value'] for h in op['requestHeaders']}))
        ok(asc('PATCH',f'/v1/appScreenshots/{r["data"]["id"]}',{'data':{'type':'appScreenshots','id':r['data']['id'],'attributes':{'uploaded':True,'sourceFileChecksum':hashlib.md5(d).hexdigest()}}}),'shot '+p)
shots('APP_IPHONE_67','iphone')
shots('APP_IPAD_PRO_3GEN_129','ipad')
# price: free
pp=asc('GET',f'/v1/apps/{app}/appPricePoints?filter[territory]=USA&limit=200')
free=[p for p in pp['data'] if p['attributes']['customerPrice']=='0.0'] if pp else []
if free:
    ok(asc('POST','/v1/appPriceSchedules',{'data':{'type':'appPriceSchedules','relationships':{'app':{'data':{'type':'apps','id':app}},'baseTerritory':{'data':{'type':'territories','id':'USA'}},'manualPrices':{'data':[{'type':'appPrices','id':'${p1}'}]}}},'included':[{'type':'appPrices','id':'${p1}','attributes':{'startDate':None},'relationships':{'appPricePoint':{'data':{'type':'appPricePoints','id':free[0]['id']}}}}]}),'price')
print('version',vid)
