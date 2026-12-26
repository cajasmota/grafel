"""Libraries only. No name of any project."""
import json
HTTP_MODULES={'axios':'axios','requests':'requests','httpx':'requests','net/http':'gohttp','node-fetch':'fetch','isomorphic-fetch':'fetch','cross-fetch':'fetch'}
VERBS=('get','post','put','patch','delete','head','options')
# declared type -> (kind, what an import must contain)
TYPED={'HttpClient':('angular','@angular/common/http'),'RestTemplate':('resttemplate','RestTemplate'),'WebClient':('webclient','WebClient'),'http.Client':('gohttpclient','net/http'),'Client:http':('gohttpclient','net/http')}
NEW={'RestTemplate':'resttemplate','TestRestTemplate':'resttemplate'}
REST={'getForObject':'GET','getForEntity':'GET','headForHeaders':'HEAD','postForObject':'POST','postForEntity':'POST','postForLocation':'POST','put':'PUT','delete':'DELETE','patchForObject':'PATCH','exchange':None,'execute':None,'optionsForAllow':'OPTIONS'}
STRING_KEEP={'replace','replaceAll','replaceFirst','trim','strip','rstrip','lstrip','toString','toLowerCase','lower','toLocaleLowerCase','valueOf','intern','stripTrailing','String','StringValue','requireNonNull','Must','str','URI','create_uri','toURL','toUri','build_url_never','normalize','href','Sprint','toUriString'}
STRING_ARG={'String','valueOf','str','requireNonNull','StringValue','Must'}
ENV_CALLS={'getenv','Getenv','getProperty','getRequiredProperty','GetString','LookupEnv'}
ENCODE={'encodeURIComponent','encodeURI','quote','quote_plus','PathEscape','QueryEscape','encode','urlencode','format_url_param'}
def aws(path):
    t=json.load(open(path))
    ops={o['op'].lower():o for o in t['operations']}
    return t,ops
