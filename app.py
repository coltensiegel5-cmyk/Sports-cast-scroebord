#!/usr/bin/env python3
"""Sportscast Studio local/hosted scoreboard relay, Python standard library only."""
import hmac
import hashlib
import time
from http.cookies import SimpleCookie
import json
import re
import os
import secrets
import threading
import urllib.parse
import webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from html import escape
import stats_backend
import uniforms_backend

HERE = Path(__file__).resolve().parent


# The browser normally reads logo alpha via CORS. A fixed-host, PNG-only
# fallback permits the same size measurement if the provider denies CORS.
CBS_LOGO_CACHE = {}
CBS_LOGO_LOCK = threading.RLock()
CBS_LOGO_SLOTS = threading.BoundedSemaphore(6)
def _cbs_logo_probe(asset):
    import re, urllib.request
    if not re.fullmatch(r'/(?:i/teamlogos/(?:nfl|ncaa)/(?:200|500)/(?:dark/)?[A-Za-z0-9]{1,12}|guid/[A-Fa-f0-9-]{12,40}/logos/default)\.png', asset):
        raise ValueError("Unsupported logo asset")
    now = time.monotonic()
    with CBS_LOGO_LOCK:
        hit = CBS_LOGO_CACHE.get(asset)
        if hit and now-hit[0] < 86400: return hit[1]
    if not CBS_LOGO_SLOTS.acquire(blocking=False):
        raise RuntimeError("Logo sizing is busy")
    try:
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                return None
        opener = urllib.request.build_opener(NoRedirect())
        req = urllib.request.Request('https://a.espncdn.com'+asset, headers={'User-Agent':'SportscastStudio/2.0','Accept':'image/png'})
        with opener.open(req, timeout=4) as res:
            data = res.read(1024*1024+1)
        if len(data)>1024*1024 or not data.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError("Invalid logo image")
        with CBS_LOGO_LOCK:
            if len(CBS_LOGO_CACHE)>=48:
                CBS_LOGO_CACHE.pop(next(iter(CBS_LOGO_CACHE)),None)
            CBS_LOGO_CACHE[asset] = (now,data)
        return data
    finally:
        CBS_LOGO_SLOTS.release()

# ESPN currently exposes Division I college-football team catalogs and game records.
# Cache to prevent slow repeated requests and gracefully retain the list if ESPN is unavailable.
COLLEGE_CACHE = {'teams': [], 'time': 0}
COLLEGE_LOCK = threading.RLock()
# FBS fallback names (records intentionally unavailable rather than invented).
CFB_FALLBACK_NAMES = """Air Force|Akron|Alabama|Appalachian State|Arizona|Arizona State|Arkansas|Arkansas State|Army|Auburn|Ball State|Baylor|Boise State|Boston College|Bowling Green|Buffalo|BYU|California|Central Michigan|Charlotte|Cincinnati|Clemson|Coastal Carolina|Colorado|Colorado State|Connecticut|Duke|East Carolina|Eastern Michigan|FIU|Florida|Florida Atlantic|Florida State|Fresno State|Georgia|Georgia Southern|Georgia State|Georgia Tech|Hawaii|Houston|Illinois|Indiana|Iowa|Iowa State|Jacksonville State|James Madison|Kansas|Kansas State|Kennesaw State|Kent State|Kentucky|Liberty|Louisiana|Louisiana Tech|Louisville|LSU|Marshall|Maryland|Memphis|Miami (FL)|Miami (OH)|Michigan|Michigan State|Middle Tennessee|Minnesota|Mississippi State|Missouri|Missouri State|Navy|NC State|Nebraska|Nevada|New Mexico|New Mexico State|North Carolina|North Texas|Northern Illinois|Northwestern|Notre Dame|Ohio|Ohio State|Oklahoma|Oklahoma State|Old Dominion|Ole Miss|Oregon|Oregon State|Penn State|Pittsburgh|Purdue|Rice|Rutgers|Sam Houston|San Diego State|San Jose State|SMU|South Alabama|South Carolina|South Florida|Southern Miss|Stanford|Syracuse|TCU|Temple|Tennessee|Texas|Texas A&M|Texas State|Texas Tech|Toledo|Troy|Tulane|Tulsa|UAB|UCF|UCLA|UMass|UNLV|USC|Utah|Utah State|UTEP|UTSA|Vanderbilt|Virginia|Virginia Tech|Wake Forest|Washington|Washington State|West Virginia|Western Kentucky|Western Michigan|Wisconsin|Wyoming|Delaware|UL Monroe""".split('|')
CFB_SEED_IDS = {'Air Force': ('AFA', '2005', '21496F', 'E5EBF5'), 'Akron': ('AKR', '2006', '21496F', 'E5EBF5'), 'Alabama': ('BAMA', '333', '9E1B32', 'FFFFFF'), 'Appalachian State': ('APP', '2026', '21496F', 'E5EBF5'), 'Arizona': ('ARIZ', '12', '21496F', 'E5EBF5'), 'Arizona State': ('ASU', '9', '21496F', 'E5EBF5'), 'Arkansas': ('ARK', '8', '21496F', 'E5EBF5'), 'Arkansas State': ('ARST', '2032', '21496F', 'E5EBF5'), 'Army': ('ARMY', '349', '21496F', 'E5EBF5'), 'Auburn': ('AUB', '2', '0C2340', 'E87722'), 'Ball State': ('BALL', '2050', '21496F', 'E5EBF5'), 'Baylor': ('BAY', '239', '21496F', 'E5EBF5'), 'Boise State': ('BSU', '68', '0033A0', 'D64309'), 'Boston College': ('BC', '103', '21496F', 'E5EBF5'), 'Bowling Green': ('BGSU', '189', '21496F', 'E5EBF5'), 'Buffalo': ('BUF', '2084', '21496F', 'E5EBF5'), 'BYU': ('BYU', '252', '002E5D', 'FFFFFF'), 'California': ('CAL', '25', '21496F', 'E5EBF5'), 'Central Michigan': ('CMU', '2117', '21496F', 'E5EBF5'), 'Charlotte': ('CLT', '2429', '21496F', 'E5EBF5'), 'Cincinnati': ('CIN', '2132', '21496F', 'E5EBF5'), 'Clemson': ('CLEM', '228', 'F56600', '522D80'), 'Coastal Carolina': ('CCU', '324', '21496F', 'E5EBF5'), 'Colorado': ('COLO', '38', '21496F', 'E5EBF5'), 'Colorado State': ('CSU', '36', '21496F', 'E5EBF5'), 'Connecticut': ('CONN', '41', '21496F', 'E5EBF5'), 'Duke': ('DUKE', '150', '21496F', 'E5EBF5'), 'East Carolina': ('ECU', '151', '21496F', 'E5EBF5'), 'Eastern Michigan': ('EMU', '2199', '21496F', 'E5EBF5'), 'FIU': ('FIU', '2229', '21496F', 'E5EBF5'), 'Florida': ('FLA', '57', '0021A5', 'FA4616'), 'Florida Atlantic': ('FAU', '2226', '21496F', 'E5EBF5'), 'Florida State': ('FSU', '52', '782F40', 'CEB888'), 'Fresno State': ('FRES', '278', '21496F', 'E5EBF5'), 'Georgia': ('UGA', '61', 'BA0C2F', '000000'), 'Georgia Southern': ('GASO', '290', '21496F', 'E5EBF5'), 'Georgia State': ('GAST', '2247', '21496F', 'E5EBF5'), 'Georgia Tech': ('GT', '59', '21496F', 'E5EBF5'), 'Hawaii': ('HAW', '62', '21496F', 'E5EBF5'), 'Houston': ('HOU', '248', '21496F', 'E5EBF5'), 'Illinois': ('ILL', '356', '21496F', 'E5EBF5'), 'Indiana': ('IND', '84', '990000', 'EEEDDD'), 'Iowa': ('IOWA', '2294', '000000', 'FFCD00'), 'Iowa State': ('ISU', '66', '21496F', 'E5EBF5'), 'Jacksonville State': ('JVST', '55', '21496F', 'E5EBF5'), 'James Madison': ('JMU', '256', '21496F', 'E5EBF5'), 'Kansas': ('KU', '2305', '21496F', 'E5EBF5'), 'Kansas State': ('KSU', '2306', '21496F', 'E5EBF5'), 'Kennesaw State': ('KENN', '338', '21496F', 'E5EBF5'), 'Kent State': ('KENT', '2309', '21496F', 'E5EBF5'), 'Kentucky': ('UK', '96', '21496F', 'E5EBF5'), 'Liberty': ('LIB', '2335', '21496F', 'E5EBF5'), 'Louisiana': ('UL', '309', '21496F', 'E5EBF5'), 'Louisiana Tech': ('LT', '2348', '21496F', 'E5EBF5'), 'Louisville': ('LOU', '97', '21496F', 'E5EBF5'), 'LSU': ('LSU', '99', '461D7C', 'FDD023'), 'Marshall': ('MRSH', '276', '21496F', 'E5EBF5'), 'Maryland': ('MD', '120', '21496F', 'E5EBF5'), 'Memphis': ('MEM', '235', '21496F', 'E5EBF5'), 'Miami (FL)': ('MIAMI', '2390', 'F47321', '005030'), 'Miami (OH)': ('MOH', '193', '21496F', 'E5EBF5'), 'Michigan': ('MICH', '130', '00274C', 'FFCB05'), 'Michigan State': ('MSU', '127', '21496F', 'E5EBF5'), 'Middle Tennessee': ('MTSU', '2393', '21496F', 'E5EBF5'), 'Minnesota': ('MINN', '135', '21496F', 'E5EBF5'), 'Mississippi State': ('MSST', '344', '21496F', 'E5EBF5'), 'Missouri': ('MIZ', '142', '21496F', 'E5EBF5'), 'Missouri State': ('MOST', '2623', '21496F', 'E5EBF5'), 'Navy': ('NAVY', '2426', '21496F', 'E5EBF5'), 'NC State': ('NCSU', '152', '21496F', 'E5EBF5'), 'Nebraska': ('NEB', '158', 'E41C38', 'FFFFFF'), 'Nevada': ('NEV', '2440', '21496F', 'E5EBF5'), 'New Mexico': ('UNM', '167', '21496F', 'E5EBF5'), 'New Mexico State': ('NMSU', '166', '21496F', 'E5EBF5'), 'North Carolina': ('UNC', '153', '21496F', 'E5EBF5'), 'North Texas': ('UNT', '249', '21496F', 'E5EBF5'), 'Northern Illinois': ('NIU', '2459', '21496F', 'E5EBF5'), 'Northwestern': ('NW', '77', '4E2A84', 'FFFFFF'), 'Notre Dame': ('ND', '87', '0C2340', 'C99700'), 'Ohio': ('OHIO', '195', '21496F', 'E5EBF5'), 'Ohio State': ('OSU', '194', 'BB0000', '666666'), 'Oklahoma': ('OU', '201', '841617', 'FFFFFF'), 'Oklahoma State': ('OKST', '197', '21496F', 'E5EBF5'), 'Old Dominion': ('ODU', '295', '21496F', 'E5EBF5'), 'Ole Miss': ('MISS', '145', '21496F', 'E5EBF5'), 'Oregon': ('ORE', '2483', '007030', 'FEE123'), 'Oregon State': ('ORST', '204', '21496F', 'E5EBF5'), 'Penn State': ('PSU', '213', '041E42', 'FFFFFF'), 'Pittsburgh': ('PITT', '221', '21496F', 'E5EBF5'), 'Purdue': ('PUR', '2509', 'CEB888', '000000'), 'Rice': ('RICE', '242', '21496F', 'E5EBF5'), 'Rutgers': ('RUTG', '164', '21496F', 'E5EBF5'), 'Sam Houston': ('SHSU', '2534', '21496F', 'E5EBF5'), 'San Diego State': ('SDSU', '21', '21496F', 'E5EBF5'), 'San Jose State': ('SJSU', '23', '21496F', 'E5EBF5'), 'SMU': ('SMU', '2567', '21496F', 'E5EBF5'), 'South Alabama': ('USA', '6', '21496F', 'E5EBF5'), 'South Carolina': ('SC', '2579', '21496F', 'E5EBF5'), 'South Florida': ('USF', '58', '21496F', 'E5EBF5'), 'Southern Miss': ('USM', '2572', '21496F', 'E5EBF5'), 'Stanford': ('STAN', '24', '21496F', 'E5EBF5'), 'Syracuse': ('SYR', '183', '21496F', 'E5EBF5'), 'TCU': ('TCU', '2628', '21496F', 'E5EBF5'), 'Temple': ('TEM', '218', '21496F', 'E5EBF5'), 'Tennessee': ('TENN', '2633', 'FF8200', 'FFFFFF'), 'Texas': ('TEX', '251', 'BF5700', 'FFFFFF'), 'Texas A&M': ('TAM', '245', '21496F', 'E5EBF5'), 'Texas State': ('TXST', '326', '21496F', 'E5EBF5'), 'Texas Tech': ('TTU', '2641', '21496F', 'E5EBF5'), 'Toledo': ('TOL', '2649', '21496F', 'E5EBF5'), 'Troy': ('TROY', '2653', '21496F', 'E5EBF5'), 'Tulane': ('TULN', '2655', '21496F', 'E5EBF5'), 'Tulsa': ('TLSA', '202', '21496F', 'E5EBF5'), 'UAB': ('UAB', '5', '21496F', 'E5EBF5'), 'UCF': ('UCF', '2116', '21496F', 'E5EBF5'), 'UCLA': ('UCLA', '26', '2D68C4', 'F2A900'), 'UMass': ('MASS', '113', '21496F', 'E5EBF5'), 'UNLV': ('UNLV', '2439', '21496F', 'E5EBF5'), 'USC': ('USC', '30', '990000', 'FFC72C'), 'Utah': ('UTAH', '254', '21496F', 'E5EBF5'), 'Utah State': ('USU', '328', '21496F', 'E5EBF5'), 'UTEP': ('UTEP', '2638', '21496F', 'E5EBF5'), 'UTSA': ('UTSA', '2636', '21496F', 'E5EBF5'), 'Vanderbilt': ('VAN', '238', '21496F', 'E5EBF5'), 'Virginia': ('UVA', '258', '21496F', 'E5EBF5'), 'Virginia Tech': ('VT', '259', '21496F', 'E5EBF5'), 'Wake Forest': ('WAKE', '154', '21496F', 'E5EBF5'), 'Washington': ('WASH', '264', '4B2E83', 'B7A57A'), 'Washington State': ('WSU', '265', '21496F', 'E5EBF5'), 'West Virginia': ('WVU', '277', '21496F', 'E5EBF5'), 'Western Kentucky': ('WKU', '98', '21496F', 'E5EBF5'), 'Western Michigan': ('WMU', '2711', '21496F', 'E5EBF5'), 'Wisconsin': ('WIS', '275', 'C5050C', 'FFFFFF'), 'Wyoming': ('WYO', '2751', '21496F', 'E5EBF5'), 'Delaware': ('DEL', '48', '21496F', 'E5EBF5'), 'UL Monroe': ('ULM', '2433', '21496F', 'E5EBF5')}

IOWA_GOLD_LOGO = 'https://brand.uiowa.edu/sites/brand.uiowa.edu/files/styles/widescreen__1024_x_576/public/2020-05/Tigerhawk-gold%20on%20black%402x.png?h=e39f7b2b&itok=nzyKK2Lk'

def _primary_college_logo(tid, logos=()):
    # ESPN's regular full-color logo, not dark, alternate, or wordmark variants.
    import re
    tid = str(tid or "")
    if tid == "2294": return IOWA_GOLD_LOGO
    canonical = f"https://a.espncdn.com/i/teamlogos/ncaa/500/{tid}.png" if tid.isdigit() else ""
    for item in logos or ():
        if not isinstance(item, dict): continue
        href = str(item.get("href", ""))
        # Some schools use a GUID-based default mark instead of a numeric asset.
        if re.fullmatch(r"https://a\.espncdn\.com/guid/[0-9a-fA-F-]+/logos/default\.png", href):
            return href
    return canonical

def _normalize_college_logo(team):
    import re, unicodedata
    if not isinstance(team, dict): return
    tid = str(team.get("teamId") or "")
    url = str(team.get("logoUrl") or "")
    match = re.fullmatch(r"https?://a\.espncdn\.com/i/teamlogos/ncaa/\d+/(?:dark/)?(\d+)\.png(?:\?.*)?", url)
    if not tid.isdigit():
        def key(v):
            return "".join(c for c in unicodedata.normalize("NFKD",str(v)).casefold() if c.isalnum())
        names = {key(n):str(v[1]) for n,v in CFB_SEED_IDS.items()}
        names.update({key(n):names[key(m)] for n,m in {'App State': 'Appalachian State', 'UConn': 'Connecticut', 'Florida International': 'FIU', "Hawai'i": 'Hawaii', 'Massachusetts': 'UMass', 'Miami': 'Miami (FL)', 'San José State': 'San Jose State'}.items()})
        tid = names.get(key(team.get("name","")), "")
    if not tid.isdigit() and match: tid = match.group(1)
    if tid.isdigit():
        team["teamId"] = tid
        # Keep the regular 200px fallback when the controller already tried the
        # 500px version and selected the same primary mark at a smaller size.
        if tid != "2294" and url == f"https://a.espncdn.com/i/teamlogos/ncaa/200/{tid}.png":
            team["logoUrl"] = url
        else:
            team["logoUrl"] = _primary_college_logo(tid, [{"href":url}])

def _college_fallback():
    import re
    used = set(); out = []
    for name in CFB_FALLBACK_NAMES:
        code, tid, color, trim = CFB_SEED_IDS.get(name, ('', '', '21496F', 'E5EBF5'))
        if not code:
            code = ''.join(p[0] for p in re.findall(r'[A-Za-z]+', name)).upper()[:6]
            if len(code) < 2: code = re.sub('[^A-Z0-9]', '', name.upper())[:6]
        orig = code
        n = 2
        while code in used: code = orig + str(n); n += 1
        used.add(code)
        out.append({'code':code,'abbr':code,'name':name,'id':tid,'bg':'#'+color,'trim':'#'+trim,'record':'','logo':_primary_college_logo(tid)})
    return out

def _espn_get(path):
    import urllib.request
    url = 'https://site.api.espn.com' + path
    req = urllib.request.Request(url, headers={'User-Agent':'SportscastStudio/2.0 (college football scoreboard)', 'Accept':'application/json'})
    with urllib.request.urlopen(req, timeout=5) as response:
        return json.load(response)

def _college_catalog(force=False):
    with COLLEGE_LOCK:
        if COLLEGE_CACHE['teams'] and time.time()-COLLEGE_CACHE['time'] < (90 if force else 1200):
            return {'teams':COLLEGE_CACHE['teams'], 'source':COLLEGE_CACHE.get('source','fallback'), 'cached':True,'rankingsAvailable':COLLEGE_CACHE.get('rankingsAvailable',False)}
        import concurrent.futures
        import re
        # Fetch Division I FBS/FCS catalogs, current-week records and conference standings in parallel.
        year = time.gmtime().tm_year if time.gmtime().tm_mon >= 2 else time.gmtime().tm_year-1
        paths = {
            f'teams{g}': f'/apis/site/v2/sports/football/college-football/teams?groups={g}&limit=1000'
            for g in (80,81)
        }
        paths.update({f'games{g}':f'/apis/site/v2/sports/football/college-football/scoreboard?groups={g}&limit=500' for g in (80,81)})
        paths.update({f'standings{g}':f'/apis/v2/sports/football/college-football/standings?season={year}&group={g}' for g in (80,81)})
        paths['rankings']='/apis/site/v2/sports/football/college-football/rankings'
        payloads = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=7) as ex:
            future_map={ex.submit(_espn_get,path):name for name,path in paths.items()}
            for future in concurrent.futures.as_completed(future_map):
                try:payloads[future_map[future]]=future.result()
                except Exception:pass
        entries={}
        for group in (80,81):
            payload=payloads.get(f'teams{group}') or {}
            sports=payload.get('sports') or []
            leagues=[lg for sp in sports for lg in sp.get('leagues',[])]
            lists=[lg.get('teams') or [] for lg in leagues]
            if not lists and isinstance(payload.get('teams'),list): lists=[payload['teams']]
            for arr in lists:
                for wrapper in arr:
                    t=wrapper.get('team',wrapper) if isinstance(wrapper,dict) else {}
                    if not isinstance(t,dict):continue
                    tid=str(t.get('id') or '')
                    if not tid.isdigit():continue
                    name=str(t.get('location') or t.get('shortDisplayName') or t.get('displayName') or '').strip()
                    if not name:continue
                    color=str(t.get('color') or '21496F').lstrip('#')
                    trim=str(t.get('alternateColor') or 'E5EBF5').lstrip('#')
                    if not re.fullmatch('[0-9A-Fa-f]{6}',color):color='21496F'
                    if not re.fullmatch('[0-9A-Fa-f]{6}',trim):trim='E5EBF5'
                    abbr=re.sub('[^A-Z0-9]','',str(t.get('abbreviation') or name[:4]).upper())[:8] or str(tid)
                    logo=_primary_college_logo(tid,t.get('logos'))
                    entries[tid]={'code':abbr,'abbr':abbr,'name':name,'id':tid,'bg':'#'+color,'trim':'#'+trim,'record':'','logo':logo}
        records={}
        ranks={}
        # Prefer the game broadcast's curated rank, then the AP poll for other teams.
        for poll in (payloads.get('rankings') or {}).get('rankings',[]):
            if 'ap' not in str(poll.get('shortName','')).lower() and 'associated press' not in str(poll.get('name','')).lower():continue
            for item in poll.get('ranks',[]):
                tid=str((item.get('team') or {}).get('id','')); rank=item.get('current')
                if tid and str(rank).isdigit() and 1<=int(rank)<=25:ranks[tid]=str(rank)
        rankings_available=bool(ranks)
        for group in (80,81):
            payload=payloads.get(f'games{group}') or {}
            for event in payload.get('events') or []:
                for competition in event.get('competitions') or []:
                    for competitor in competition.get('competitors') or []:
                        tid=str((competitor.get('team') or {}).get('id',''))
                        rank=(competitor.get('curatedRank') or {}).get('current')
                        if tid and str(rank).isdigit() and 1<=int(rank)<=25:ranks[tid]=str(rank)
                        arr=competitor.get('records') or []
                        overall=next((str(r.get('summary','')) for r in arr if r.get('type')=='total' or r.get('name')=='overall'), '')
                        if not overall and arr:overall=str(arr[0].get('summary',''))
                        if tid and re.fullmatch(r'\d+-\d+(?:-\d+)?',overall):records[tid]=overall
        # On bye weeks, overall standings can provide W-L even if a team has no game.
        def from_standings(payload):
            found={};seen=set()
            def visit(node,depth=0):
                if depth>15 or not isinstance(node,(dict,list)) or id(node) in seen:return
                seen.add(id(node))
                if isinstance(node,list):
                    for x in node:visit(x,depth+1)
                    return
                team=node.get('team') or {}
                tid=str(team.get('id','')) if isinstance(team,dict) else ''
                stats=node.get('stats') or []
                if tid and isinstance(stats,list):
                    by_name={str(x.get('name','')).lower():x for x in stats if isinstance(x,dict)}
                    overall=str(by_name.get('overall',{}).get('displayValue',''))
                    if not re.fullmatch(r'\d+-\d+(?:-\d+)?',overall):
                        try:
                            wins=int(float(by_name['wins'].get('value',by_name['wins'].get('displayValue',0))))
                            losses=int(float(by_name['losses'].get('value',by_name['losses'].get('displayValue',0))))
                            overall=f'{wins}-{losses}'
                        except (ValueError,TypeError,KeyError):overall=''
                    if re.fullmatch(r'\d+-\d+(?:-\d+)?',overall):found[tid]=overall
                for k,v in node.items():
                    if k in ('children','standings','entries','groups','teams','conferences','items'):
                        visit(v,depth+1)
            visit(payload)
            return found
        for group in (80,81):
            records.update({k:v for k,v in from_standings(payloads.get(f'standings{group}') or {}).items() if k not in records})
        fallback=_college_fallback()
        if entries:
            # The ESPN catalogs may omit a team due to API outages or pagination.
            known={x['name'].casefold() for x in entries.values()}
            known_ids=set(entries)
            rows=list(entries.values())+[x for x in fallback if x['id'] not in known_ids]
        else:rows=fallback
        # Reserve Purdue's stable code before resolving abbreviation collisions.
        rows.sort(key=lambda t: t['id']!='2509')
        for row in rows:
            if row['id']=='2509':row.update(code='PUR',abbr='PUR',name='Purdue')
        used=set()
        for row in rows:
            code=row['code'];index=2
            while code in used:code=row['code']+'_'+str(index);index+=1
            row['code']=code;used.add(code)
            row['record']=records.get(row['id'],'')
            row['rank']=ranks.get(row['id'],'')
        rows.sort(key=lambda t:t['name'].casefold())
        if entries or not COLLEGE_CACHE['teams']:
            COLLEGE_CACHE['teams']=rows
            COLLEGE_CACHE['time']=time.time()
            COLLEGE_CACHE['source']='ESPN+fallback' if entries else 'fallback'
            COLLEGE_CACHE['rankingsAvailable']=rankings_available
        return {'teams':COLLEGE_CACHE['teams'],'source':COLLEGE_CACHE.get('source','fallback'),'cached':False,'rankingsAvailable':COLLEGE_CACHE.get('rankingsAvailable',False)}

PORT = int(os.environ.get('PORT', '8765'))
HOST = os.environ.get('HOST', '127.0.0.1')
EDIT_KEY = os.environ.get('SPORTSCAST_CONTROL_KEY') or secrets.token_urlsafe(20)
# Only a verifier for the separately shared, high-entropy brother code is stored.
BROTHER_CODE_HASH = 'ac712b163b76cbdc3eddace95a21c2b77e695501eee7b96c03a612a4a3620fd0'
# Independent signing material: brother session cookies never use the owner's key.
BROTHER_SESSION_KEY = secrets.token_urlsafe(32)
BROTHER_STATE_MARKER = 'brother-session'
PENALTY_TYPES = {'False Start': ('5 YARDS', 'False Start'), 'Offside': ('5 YARDS', 'Offside'), 'Encroachment': ('5 YARDS', 'Encroachment'), 'Neutral Zone Infraction': ('5 YARDS', 'Neutral Zone Infraction'), 'Delay of Game': ('5 YARDS', 'Delay of Game'), 'Illegal Formation': ('5 YARDS', 'Illegal Formation'), 'Illegal Shift / Motion': ('5 YARDS', 'Illegal Shift / Motion'), 'Illegal Substitution / Too Many Men on the Field': ('5 YARDS', 'Too Many Men on Field'), 'Ineligible Receiver Downfield': ('5 YARDS', 'Ineligible Downfield'), 'Running into the Kicker': ('5 YARDS', 'Running into the Kicker'), 'Defensive Holding': ('5 YARDS', 'Defensive Holding'), 'Illegal Use of Hands': ('5 YARDS', 'Illegal Use of Hands'), 'Offensive Holding': ('10 YARDS', 'Offensive Holding'), 'Offensive Pass Interference (OPI)': ('10 YARDS', 'Offensive Pass Interference'), 'Illegal Block in the Back': ('10 YARDS', 'Illegal Block in the Back'), 'Intentional Grounding': ('10 YARDS', 'Intentional Grounding'), 'Illegal Forward Pass': ('10 YARDS', 'Illegal Forward Pass'), 'Roughing the Passer': ('15 YARDS', 'Roughing the Passer'), 'Roughing the Kicker': ('15 YARDS', 'Roughing the Kicker'), 'Face Mask': ('15 YARDS', 'Face Mask'), 'Horse Collar Tackle': ('15 YARDS', 'Horse Collar Tackle'), 'Unnecessary Roughness': ('15 YARDS', 'Unnecessary Roughness'), 'Unsportsmanlike Conduct': ('15 YARDS', 'Unsportsmanlike Conduct'), 'Chop Block / Clipping': ('15 YARDS', 'Chop Block / Clipping'), 'Tripping': ('15 YARDS', 'Tripping'), 'Defensive Pass Interference (DPI)': ('SPOT FOUL', 'Defensive Pass Interference')}

# Cache the latest validated scoreboard on the local service filesystem.
# Free Render deploys can replace this filesystem; OBS also has browser-side fallback.
STATE_PATH = Path(os.environ.get('SPORTSCAST_STATE_PATH', str(HERE / '.sportscast-active-game.json')))
ROOM_PATHS = {'owner': STATE_PATH, 'brother': STATE_PATH.with_name(STATE_PATH.stem+'-brother'+STATE_PATH.suffix)}
def _load_saved_state(path):
    try:
        value=json.loads(path.read_text(encoding='utf-8'))
        if not (isinstance(value,dict) and isinstance(value.get('away'),dict) and isinstance(value.get('home'),dict)):
            return None
        value['design'] = 'espn' if value.get('sport') == 'cfb' and value.get('design') == 'espn' else 'fox' if value.get('design') == 'fox' else 'cbs'
        value['cfbDesign'] = value['design']
        if value.get('sport') == 'cfb':
            for side in ('away','home'): _normalize_college_logo(value[side])
        return value
    except (OSError,ValueError,TypeError):
        return None

def _save_state(value, path):
    try:
        path.parent.mkdir(parents=True,exist_ok=True)
        temp=path.with_name(path.name+'.tmp')
        temp.write_text(json.dumps(value,separators=(',',':')),encoding='utf-8')
        temp.replace(path)
    except OSError:
        pass  # A read-only deployment must still serve live scores normally.

STATES = {room:_load_saved_state(path) for room,path in ROOM_PATHS.items()}
VERSIONS = {room:1 if state else 0 for room,state in STATES.items()}
LOCK = threading.Lock()
COOKIE_NAME = "sportscast_session"
COOKIE_DAYS = 30


# Do not embed a privileged key into an overlay URL. Only the controller can POST.
class Handler(BaseHTTPRequestHandler):
    server_version = 'Sportscast/1.0'
    def respond(self, content, code=200, ctype='text/html; charset=utf-8'):
        if isinstance(content, str): content = content.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Robots-Tag', 'noindex')
        self.end_headers()
        self.wfile.write(content)

    @property
    def room(self):
        path=self.path.partition('?')[0]
        return 'brother' if path=='/brother' or path.startswith('/brother/') else 'owner'

    @property
    def prefix(self):
        return '/brother' if self.room=='brother' else ''

    @property
    def cookie_name(self):
        return COOKIE_NAME+'_brother' if self.room=='brother' else COOKIE_NAME

    @property
    def signing_key(self):
        return BROTHER_SESSION_KEY if self.room=='brother' else EDIT_KEY

    def routed_path(self):
        path, _, query=self.path.partition('?')
        return path[len(self.prefix):] or '/', query

    def code_matches(self, submitted):
        if not submitted:
            return False
        if self.room=='brother':
            return hmac.compare_digest(hashlib.sha256(submitted.encode('utf-8')).hexdigest(), BROTHER_CODE_HASH)
        return hmac.compare_digest(submitted.encode('utf-8'), EDIT_KEY.encode('utf-8'))

    def scoped_html(self, html, controller=False):
        if self.room=='owner':
            return html
        # Only transform local quoted routes; external ESPN/NFL URLs are untouched.
        html=re.sub(r'''["']/(?:api/|obs(?=/|["'])|stats(?=/|["'])|control(?=["'])|overlay(?=["'])|login(?=["'])|logout(?=["']))''',
                    lambda m:m.group(0)[0]+'/brother'+m.group(0)[1:],html)
        # Browser storage must also be isolated even on a shared device.
        html=html.replace('localStorage.', 'window.scBrotherStorage.')
        storage = '''<script>window.scBrotherStorage={
          getItem:function(k){return window.localStorage.getItem("sportscast-brother:"+k)},
          setItem:function(k,v){return window.localStorage.setItem("sportscast-brother:"+k,v)},
          removeItem:function(k){return window.localStorage.removeItem("sportscast-brother:"+k)}
        };</script>'''
        if '<head>' in html:
            html=html.replace('<head>','<head>'+storage,1)
        if controller:
            html=html.replace('<body>','<body><div style="background:#263b58;color:#e9f4ff;padding:8px 14px;text-align:center;font:700 12px system-ui">BROTHER CONTROLLER · Separate scoreboard</div>',1)
        return html

    def trusted_device(self):
        raw = self.headers.get('Cookie', '')
        try:
            cookies = SimpleCookie()
            cookies.load(raw)
            morsel = cookies.get(self.cookie_name)
            if not morsel:
                return False
            exp_string, signature = morsel.value.split('.', 1)
            expiry = int(exp_string)
            if expiry < int(time.time()) or expiry > int(time.time()) + COOKIE_DAYS * 86400 + 60:
                return False
            message = 'sportscast-controller-v1|' + exp_string
            expected = hmac.new(self.signing_key.encode(), message.encode(), hashlib.sha256).hexdigest()
            return hmac.compare_digest(signature, expected)
        except (ValueError, TypeError):
            return False

    def session_cookie(self, clear=False):
        # Cookies are Secure on the public HTTPS site; local development stays usable on HTTP.
        host = self.headers.get('Host', '').split(':')[0].lower()
        is_local = host in ('localhost', '127.0.0.1', '[::1]')
        attrs = '; Path='+ (self.prefix or '/') +'; HttpOnly; SameSite=Lax'
        if not is_local:
            attrs += '; Secure'
        if clear:
            return self.cookie_name + '=; Max-Age=0' + attrs
        expires = str(int(time.time()) + COOKIE_DAYS * 86400)
        payload = 'sportscast-controller-v1|' + expires
        signature = hmac.new(self.signing_key.encode(), payload.encode(), hashlib.sha256).hexdigest()
        return self.cookie_name + '=' + expires + '.' + signature + '; Max-Age=' + str(COOKIE_DAYS * 86400) + attrs

    def redirect(self, path, cookie=None):
        self.send_response(303)
        self.send_header('Location', path)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Referrer-Policy', 'no-referrer')
        if cookie:
            self.send_header('Set-Cookie', cookie)
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_GET(self):
        path, query = self.routed_path()
        if path in ('/stats','/obs/stats'):
            if path == '/stats' and not self.trusted_device():
                return self.respond(self.landing('Sign in to open Live Stats.'),401)
            return self.respond(self.scoped_html((HERE / 'stats.html').read_text(encoding='utf-8')))
        if path == '/api/uniforms':
            if not self.trusted_device():return self.respond('Unauthorized',401,'text/plain')
            try:
                result=uniforms_backend.uniforms(urllib.parse.parse_qs(query))
                return self.respond(json.dumps(result),ctype='application/json; charset=utf-8')
            except ValueError as exc:
                return self.respond(json.dumps({'error':str(exc)}),400,'application/json; charset=utf-8')
        if path in ('/api/stats/games','/api/stats/summary','/api/stats/selection','/api/live-game'):
            try:
                params=urllib.parse.parse_qs(query)
                if path == '/api/live-game':
                    if not self.trusted_device():return self.respond('Unauthorized',401,'text/plain')
                    result=stats_backend.live_game(params,_espn_get)
                elif path.endswith('/games'):
                    if not self.trusted_device():return self.respond('Unauthorized',401,'text/plain')
                    result=stats_backend.games(params,_espn_get)
                elif path.endswith('/summary'):
                    chosen=stats_backend.selection(self.room)
                    if not self.trusted_device() and (not chosen['visible'] or chosen['league']!=params.get('league',[''])[0] or chosen['event']!=params.get('event',[''])[0]):
                        return self.respond('Unauthorized',401,'text/plain')
                    result=stats_backend.summary(params,_espn_get)
                else:result=stats_backend.selection(self.room)
                return self.respond(json.dumps(result),ctype='application/json; charset=utf-8')
            except (ValueError,RuntimeError) as exc:
                return self.respond(json.dumps({'error':str(exc)}),400 if isinstance(exc,ValueError) else 503,'application/json; charset=utf-8')
        if path == '/health':
            return self.respond('ok', ctype='text/plain; charset=utf-8')
        if path == '/api/cbs-logo-probe':
            try:
                asset = urllib.parse.parse_qs(query).get('asset',[''])[0]
                return self.respond(_cbs_logo_probe(asset),ctype='image/png')
            except (ValueError, OSError, RuntimeError):
                return self.respond('Logo sizing unavailable',404,'text/plain; charset=utf-8')
        if path == '/api/college-teams':
            result = _college_catalog(force='refresh=1' in query)
            return self.respond(json.dumps(result), ctype='application/json; charset=utf-8')
        if path == '/api/state':
            with LOCK: payload = {'version': VERSIONS[self.room], 'state': STATES[self.room]}
            return self.respond(json.dumps(payload), ctype='application/json; charset=utf-8')
        if path in ['/obs', '/overlay']:
            return self.respond(self.scoped_html((HERE / 'overlay.html').read_text(encoding='utf-8')))
        if path == '/logout':
            return self.redirect(self.prefix+'/control', cookie=self.session_cookie(clear=True))
        if path == '/control':
            params = urllib.parse.parse_qs(query)
            submitted = params.get('key', [''])[0]
            if submitted and self.room=='owner' and self.code_matches(submitted):
                # Support old private links, but remove their key from the browser URL.
                return self.redirect(self.prefix+'/control', cookie=self.session_cookie())
            if not self.trusted_device():
                return self.respond(self.landing('Enter the controller code once to remember this browser.'), 401)
            html = (HERE / 'controller.html').read_text(encoding='utf-8')
            html = html.replace('__SPORTSCAST_KEY__', json.dumps(BROTHER_STATE_MARKER if self.room=='brother' else EDIT_KEY))
            html = html.replace('</body>', '<div style="max-width:1190px;margin:8px auto 20px;padding:0 12px;text-align:right"><a href="/logout" style="color:#b8d5ff;font:12px system-ui">Sign out of controller</a></div></body>', 1)
            return self.respond(self.scoped_html(html,controller=True))
        if path == '/':
            if self.room=='brother':return self.redirect('/brother/control')
            return self.respond((HERE / 'index.html').read_bytes()) if (HERE / 'index.html').exists() else self.redirect('/control')
        self.respond('Not found', 404, 'text/plain; charset=utf-8')

    def landing(self, warning=''):
        alert = f'<p style="color:#ffb7a2">{escape(warning)}</p>' if warning else ''
        html = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sportscast Studio</title>
        <style>body{margin:0;background:#0d1729;color:#eaf2ff;font:15px system-ui,sans-serif;min-height:100vh;display:grid;place-items:center}main{padding:32px;background:#17263e;border:1px solid #3b536f;border-radius:16px;max-width:420px;width:90%;box-sizing:border-box}h1{margin:0 0 8px}p{color:#b5c8df;line-height:1.6}input,button{padding:12px;border-radius:9px;font:inherit}input{background:#09182c;border:1px solid #617495;color:white;width:100%;box-sizing:border-box}button{background:#2b60e0;color:white;border:0;margin-top:12px;cursor:pointer}a{color:#9cc6ff}</style>
        <main><h1>▤ Sportscast Studio</h1><p>Enter your controller code once. This browser will remember you for 30 days. The public OBS overlay is view-only.</p>'''+alert+'''<form action="/login" method="POST"><input name="key" type="password" required placeholder="Controller code" autocomplete="off"/><button>Remember This Device &amp; Open Controls</button></form><p>OBS overlay: <a href="/obs">Open scoreboard-only view</a></p></main></html>'''
        if self.room=='brother':
            html=html.replace('▤ Sportscast Studio','▤ Sportscast Studio · Brother').replace('This browser will remember you for 30 days.','Your brother scoreboard is separate. You may need to enter your code again after a server restart.')
        return self.scoped_html(html)

    def do_POST(self):
        path, _ = self.routed_path()
        if path == '/api/stats/selection':
            if not self.trusted_device() or self.headers.get('Content-Type','').split(';')[0] != 'application/json':
                return self.respond('Unauthorized',401,'text/plain')
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 1<=size<=4096:raise ValueError('Invalid request size')
                result=stats_backend.select(json.loads(self.rfile.read(size)), self.room)
                return self.respond(json.dumps(result),ctype='application/json; charset=utf-8')
            except (ValueError,TypeError) as exc:
                return self.respond(json.dumps({'error':str(exc)}),400,'application/json; charset=utf-8')
        if path == '/login':
            try:
                n = int(self.headers.get('Content-Length', '0'))
                if n < 1 or n > 4096:
                    raise ValueError('invalid size')
                form = urllib.parse.parse_qs(self.rfile.read(n).decode('utf-8'))
                submitted = form.get('key', [''])[0]
                if not self.code_matches(submitted):
                    return self.respond(self.landing('That controller code did not match.'), 403)
                return self.redirect(self.prefix+'/control', cookie=self.session_cookie())
            except (ValueError, UnicodeError):
                return self.respond(self.landing('Could not read the controller code.'), 400)
        if path != '/api/state':
            return self.respond('Not found', 404, 'text/plain; charset=utf-8')
        token = self.headers.get('X-Sportscast-Key', '')
        if self.room=='brother':
            allowed=self.trusted_device() and hmac.compare_digest(token.encode('utf-8'), BROTHER_STATE_MARKER.encode('utf-8'))
        else:
            allowed=hmac.compare_digest(token.encode('utf-8'), EDIT_KEY.encode('utf-8'))
        if not allowed:
            return self.respond('Unauthorized', 401, 'text/plain; charset=utf-8')
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if n < 2 or n > 64000: raise ValueError('invalid size')
            data = json.loads(self.rfile.read(n).decode('utf-8'))
            if not isinstance(data, dict) or not isinstance(data.get('away'), dict) or not isinstance(data.get('home'), dict):
                raise ValueError('invalid scoreboard state')
            # Allow only data fields needed by our overlay.
            fields = ('code', 'name', 'teamId', 'rank', 'bgColor', 'trimColor', 'record', 'score', 'logoUrl', 'logoHidden', 'recordHidden', 'wingBg', 'wingBorder', 'tabHidden', 'tabBg', 'tabBorder', 'tabText', 'tabTextColor', 'timeoutCount')
            cleaned = {}
            for side in ('away', 'home'):
                d = data[side]
                cleaned[side] = {k: (bool(d[k]) if isinstance(d.get(k), bool) else str(d.get(k, ''))[:500]) for k in fields}
                look=str(d.get('uniformLook',''))
                cleaned[side]['uniformLook']=look if look in ('primary','white','black','rivalry') else ''
                rank = str(d.get('rank', ''))
                cleaned[side]['rank'] = rank if rank.isdecimal() and 1 <= int(rank) <= 25 else ''
                import re
                for colorfield in ('bgColor','trimColor'):
                    raw = str(d.get(colorfield, ''))[:20]
                    cleaned[side][colorfield] = raw if re.fullmatch(r'#[0-9a-fA-F]{6}', raw) else '#254a73'
            for k in ('clock','quarter','playclock','scale'):
                cleaned[k] = str(data.get(k, ''))[:40]
            cleaned['design'] = 'espn' if data.get('sport') == 'cfb' and data.get('design') == 'espn' else 'fox' if data.get('design') == 'fox' else 'cbs'
            cleaned['sport'] = 'cfb' if data.get('sport') == 'cfb' else 'nfl'
            if cleaned['sport'] == 'cfb':
                for side in ('away','home'): _normalize_college_logo(cleaned[side])
            cleaned['cfbDesign'] = cleaned['design']
            cleaned['reviewActive'] = bool(data.get('reviewActive', False))
            cleaned['cfbDown'] = str(data.get('cfbDown', '1ST & 10'))[:44]
            incomplete_id = str(data.get('incompleteDownId', ''))[:48]
            cleaned['incompleteDownId'] = incomplete_id if re.fullmatch(r'[1-4]:[0-9]{1,16}:[0-9]{1,10}', incomplete_id) else ''
            cleaned['cfbDownHidden'] = bool(data.get('cfbDownHidden', False))
            cleaned['possession'] = data.get('possession') if data.get('possession') in ('away', 'home') else 'none'
            cleaned['flagTeam'] = data.get('flagTeam') if data.get('flagTeam') in ('away', 'home') else 'none'
            cleaned['foxDown'] = str(data.get('foxDown', '1ST & 10'))[:50]
            cleaned['foxDownHidden'] = bool(data.get('foxDownHidden', False))
            import re
            for color_name in ('foxAccent','foxTrim'):
                c = str(data.get(color_name, ''))[:20]
                cleaned[color_name] = c if re.fullmatch(r'#[0-9a-fA-F]{6}',c) else '#4f2683'
            selected_penalty = str(data.get('penaltyType', ''))[:90]
            cleaned['penaltyType'] = selected_penalty if selected_penalty in PENALTY_TYPES else ''
            penalty_meta = PENALTY_TYPES.get(cleaned['penaltyType'], ('', ''))
            cleaned['penaltyYards'], cleaned['penaltyDisplay'] = penalty_meta
            cleaned['timeoutSide'] = data.get('timeoutSide') if data.get('timeoutSide') in ('away', 'home') else 'none'
            cleaned['timeoutActive'] = bool(data.get('timeoutActive', False)) and cleaned['timeoutSide'] != 'none'
            cleaned['timeoutRemaining'] = str(data.get('timeoutRemaining', ''))[:24]
            cleaned['timeoutTeamName'] = str(data.get('timeoutTeamName', ''))[:45]
            cleaned['fgSide'] = data.get('fgSide') if data.get('fgSide') in ('away', 'home') else 'away'
            cleaned['fgActive'] = bool(data.get('fgActive', False))
            fg_number = str(data.get('fgYards', '')).strip()
            cleaned['fgYards'] = fg_number if fg_number.isascii() and fg_number.isdecimal() and 1 <= int(fg_number) <= 120 else '' 
            import re
            for name in ('timeoutBg','timeoutTrim','fgBg','fgTrim'):
                value = str(data.get(name, ''))[:32].strip()
                cleaned[name] = value if re.fullmatch(r'#[0-9A-Fa-f]{6}', value) else '#284560'

            # TOUCHDOWN overlay: validate the transient event without affecting regular game state.
            td_side = data.get('touchdownSide') if data.get('touchdownSide') in ('away', 'home') else 'none'
            cleaned['touchdownSide'] = td_side
            td_id = str(data.get('touchdownId', ''))[:48]
            cleaned['touchdownId'] = td_id if re.fullmatch(r'[A-Za-z0-9-]{1,48}', td_id) else ''
            try: td_until = int(data.get('touchdownUntil', 0))
            except (ValueError, TypeError, OverflowError): td_until = 0
            cleaned['touchdownUntil'] = td_until if 1700000000000 <= td_until <= 4200000000000 else 0
            cleaned['touchdownActive'] = bool(data.get('touchdownActive')) and td_side != 'none' and bool(cleaned['touchdownId']) and cleaned['touchdownUntil'] != 0
            cleaned['touchdownName'] = str(data.get('touchdownName', ''))[:55]
            cleaned['touchdownCode'] = str(data.get('touchdownCode', ''))[:12]
            look=str(data.get('touchdownLook',''))
            cleaned['touchdownLook']=look if look in ('primary','white','black','rivalry') else ''
            cleaned['touchdownLogo'] = str(data.get('touchdownLogo', ''))[:500] if str(data.get('touchdownLogo', '')).startswith(('https://','http://')) else ''
            for color_name in ('touchdownBg','touchdownTrim'):
                color=str(data.get(color_name, ''))[:16]
                cleaned[color_name]=color if re.fullmatch(r'#[0-9a-fA-F]{6}',color) else '#0b162a'
            cleaned['centerText'] = str(data.get('centerText', 'SPORTSCAST'))[:40]
            bg = str(data.get('centerBg', ''))[:250]
            cleaned['centerBg'] = bg if ('linear-gradient(' in bg and not any(x in bg for x in '<>\\')) else ''
            trim = str(data.get('centerTrim', ''))[:45]
            cleaned['centerTrim'] = trim if not any(x in trim for x in '<>\\') else ''
            for k in ('clockHidden','playclockHidden','flag'):
                cleaned[k] = bool(data.get(k, False))
            with LOCK:
                room=self.room
                if cleaned != STATES[room]:
                    STATES[room] = cleaned
                    VERSIONS[room] += 1
                    _save_state(cleaned, ROOM_PATHS[room])
                version = VERSIONS[room]
            self.respond(json.dumps({'ok': True, 'version': version}), ctype='application/json; charset=utf-8')
        except (ValueError, UnicodeError, KeyError, TypeError) as exc:
            self.respond('Bad state: '+str(exc), 400, 'text/plain; charset=utf-8')

    def log_message(self, fmt, *args):
        # Do not print the controller secret embedded in /control URLs.
        path, _ = self.routed_path()
        if path in ('/control', '/login', '/logout','/api/state'): return
        super().log_message(fmt, *args)

if __name__ == '__main__':
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f'http://127.0.0.1:{PORT}/control?key={urllib.parse.quote(EDIT_KEY)}'
    print('\n' + '='*55, flush=True)
    print('SPORTSCAST STUDIO — SCOREBOARD & OBS LINK', flush=True)
    # Hosted controller codes are secrets: never put them in service logs.
    print(f'Controller: http://127.0.0.1:{PORT}/control', flush=True)
    if not os.environ.get('SPORTSCAST_CONTROL_KEY') and not os.environ.get('RENDER'):
        print('Local controller (keep private): '+url, flush=True)
    print(f'OBS only: http://127.0.0.1:{PORT}/obs', flush=True)
    print('Keep this terminal open while using OBS.', flush=True)
    print('='*55+'\n', flush=True)
    if os.environ.get('SPORTSCAST_OPEN_BROWSER', '0') == '1':
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try: httpd.serve_forever()
    except KeyboardInterrupt: print('\nSportscast stopped.',flush=True)
    finally: httpd.server_close()
