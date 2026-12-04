import json, secrets, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'nrm-id-' + secrets.token_hex(4)
PASSWORD = secrets.token_urlsafe(24)
PG = 'postgres:18.7@sha256:64c8b0d31e4ab6ea665e8426ea406a94bf52de3c05b3a4a8bf713704eefa9328'

def docker(*args, check=True):
    r = subprocess.run(['docker',*args],text=True,capture_output=True)
    if check and r.returncode: raise RuntimeError(r.stderr)
    return r

CLIENT = r'''
import base64,json,os,urllib.request,urllib.parse,urllib.error
base=os.environ['ID_URL'];password=os.environ['TEST_PASSWORD']
def request(path,data=None,token=None,method=None,form=False,expected=200):
 headers={}
 if token:headers['Authorization']='Bearer '+token
 if data is not None:
  headers['Content-Type']='application/x-www-form-urlencoded' if form else 'application/json'
  data=(urllib.parse.urlencode(data) if form else json.dumps(data)).encode()
 req=urllib.request.Request(base+path,data=data,headers=headers,method=method)
 try:
  with urllib.request.urlopen(req,timeout=15) as r:status,body=r.status,r.read()
 except urllib.error.HTTPError as e:status,body=e.code,e.read()
 assert status==expected,(path,status,expected)
 if not body:return None
 try:return json.loads(body)
 except ValueError:return body.decode()
realm='/realms/nextid-pilot';admin='/admin/realms/nextid-pilot'
discovery=request(realm+'/.well-known/openid-configuration')
assert discovery['issuer']==base+realm
assert request(realm+'/protocol/openid-connect/certs')['keys']
token=request('/realms/master/protocol/openid-connect/token',{'grant_type':'password','client_id':'admin-cli','username':'synthetic-admin','password':password},form=True)['access_token']
request(admin+'/clients',{'clientId':'java25-smoke','publicClient':True,'directAccessGrantsEnabled':True,'standardFlowEnabled':True,'redirectUris':['http://example.invalid/*']},token=token,expected=201)
request(admin+'/users',{'username':'java25-synthetic','enabled':True,'emailVerified':True,'email':'synthetic@example.invalid','firstName':'Synthetic','lastName':'Test','credentials':[{'type':'password','value':password,'temporary':False}]},token=token,expected=201)
request(admin+'/users',expected=401)
login=request(realm+'/protocol/openid-connect/auth?'+urllib.parse.urlencode({'client_id':'java25-smoke','redirect_uri':'http://example.invalid/','response_type':'code','scope':'openid'}))
assert '<html' in login.lower()
session=request(realm+'/protocol/openid-connect/token',{'grant_type':'password','client_id':'java25-smoke','username':'java25-synthetic','password':password,'scope':'openid'},form=True)
payload=json.loads(base64.urlsafe_b64decode(session['access_token'].split('.')[1]+'==='))
assert payload['iss']==base+realm and payload['preferred_username']=='java25-synthetic'
refresh=request(realm+'/protocol/openid-connect/token',{'grant_type':'refresh_token','client_id':'java25-smoke','refresh_token':session['refresh_token']},form=True)
request(realm+'/protocol/openid-connect/logout',{'client_id':'java25-smoke','refresh_token':refresh['refresh_token']},form=True,expected=204)
request(realm+'/protocol/openid-connect/token',{'grant_type':'refresh_token','client_id':'java25-smoke','refresh_token':refresh['refresh_token']},form=True,expected=400)
print(json.dumps({'discovery':'passed','jwks':'passed','synthetic_password_login':'passed','login_html':'passed','unauthenticated_admin_denial':'passed','refresh':'passed','logout_revocation':'passed'}))
'''

try:
    docker('network','create','--internal',PREFIX)
    docker('run','-d','--name',PREFIX+'-db','--network',PREFIX,'--tmpfs','/var/lib/postgresql',
           '-e','POSTGRES_DB=nextid','-e','POSTGRES_USER=test','-e','POSTGRES_PASSWORD='+PASSWORD,PG)
    for _ in range(60):
        if docker('exec',PREFIX+'-db','pg_isready','-U','test',check=False).returncode==0:break
        time.sleep(1)
    else:raise RuntimeError('Synthetic database failed readiness')
    args=['create','--name',PREFIX+'-id','--network',PREFIX]
    env={'KC_DB':'postgres','KC_DB_URL':f'jdbc:postgresql://{PREFIX}-db:5432/nextid','KC_DB_USERNAME':'test','KC_DB_PASSWORD':PASSWORD,
         'KC_HOSTNAME':f'http://{PREFIX}-id:8080','KC_HTTP_ENABLED':'true',
         'KC_BOOTSTRAP_ADMIN_USERNAME':'synthetic-admin','KC_BOOTSTRAP_ADMIN_PASSWORD':PASSWORD}
    for key,value in env.items():args+=['-e',key+'='+value]
    args+=['nextroadmap-check/nextid:java25','start','--optimized','--import-realm']
    docker(*args)
    docker('cp',str(ROOT/'realm-config/nextid-pilot-realm.json'),PREFIX+'-id:/opt/keycloak/data/import/nextid-pilot-realm.json')
    docker('start',PREFIX+'-id')
    for _ in range(120):
        r=docker('run','--rm','--network',PREFIX,'--entrypoint','python3','python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e','-c',
                 'import urllib.request; print(urllib.request.urlopen('+repr(f'http://{PREFIX}-id:9000/health/ready')+',timeout=3).read().decode())',check=False)
        if r.returncode==0 and json.loads(r.stdout).get('status')=='UP':break
        if docker('inspect','--format','{{.State.Running}}',PREFIX+'-id').stdout.strip()!='true':raise RuntimeError('NextID stopped')
        time.sleep(1)
    else:raise RuntimeError('NextID failed readiness')
    result=docker('run','--rm','--network',PREFIX,'-e','ID_URL='+f'http://{PREFIX}-id:8080','-e','TEST_PASSWORD='+PASSWORD,
                  '--entrypoint','python3','python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e','-c',CLIENT)
    data=json.loads(result.stdout)
    data.update({'health':'UP','java':docker('exec',PREFIX+'-id','java','-version').stderr.splitlines()[0],'postgres':'18.7','keycloak':'26.8.2'})
    (ROOT/'nextid-smoke-results.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data,indent=2))
except Exception:
    r=docker('logs','--tail','150',PREFIX+'-id',check=False)
    (ROOT/'nextid-smoke-failure.log').write_text(r.stdout+r.stderr)
    raise
finally:
    docker('rm','-f',PREFIX+'-id',check=False)
    docker('rm','-f',PREFIX+'-db',check=False)
    docker('network','rm',PREFIX,check=False)
