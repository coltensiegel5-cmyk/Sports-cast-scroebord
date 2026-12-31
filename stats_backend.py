"""Optional live-stats feature. No dependency outside the Python standard library."""
import json, re, time, threading, urllib.parse
from datetime import date, datetime
from zoneinfo import ZoneInfo

_LOCK = threading.RLock()
_CACHE = {}
_DEFAULT_SELECTION = {'league':'nfl','event':'','mode':'teams','team':'','category':'','player':'','visible':False}
_SELECTIONS = {room:dict(_DEFAULT_SELECTION) for room in ('owner','brother')}
_LEAGUES = {'nfl':'nfl','cfb':'college-football'}

def selection(room='owner'):
    with _LOCK: return dict(_SELECTIONS[room])

def select(payload, room='owner'):
    if not isinstance(payload,dict): raise ValueError('Invalid selection')
    out = {k:str(payload.get(k,''))[:120] for k in ('league','event','mode','team','category','player')}
    if out['league'] not in _LEAGUES or out['mode'] not in ('teams','player'): raise ValueError('Invalid league or graphic')
    if not re.fullmatch(r'\d{1,20}',out['event']): raise ValueError('Select a game first')
    if out['mode']=='player' and not all(out[k] for k in ('team','category','player')): raise ValueError('Select a player first')
    out['visible'] = payload.get('visible') is True
    with _LOCK: _SELECTIONS[room].update(out)
    return selection(room)

def cached(path, fetch, ttl):
    with _LOCK:
        prior = _CACHE.get(path)
        if prior and time.monotonic()-prior[0] < ttl:
            return {'data':prior[2],'fetchedAt':prior[1],'stale':False}
    try:
        obj=fetch(path)
        if not isinstance(obj,dict) or 'error' in obj or 'errors' in obj: raise ValueError('Invalid ESPN response')
        now=time.time()
        with _LOCK:
            if len(_CACHE)>=160: _CACHE.pop(next(iter(_CACHE)))
            _CACHE[path]=(time.monotonic(),now,obj)
        return {'data':obj,'fetchedAt':now,'stale':False}
    except Exception:
        if prior: return {'data':prior[2],'fetchedAt':prior[1],'stale':True}
        raise RuntimeError('ESPN data is temporarily unavailable. Try again shortly.')

def team_info(team):
    team=team or {}
    color=str(team.get('color') or '334155').lstrip('#')
    return {'id':str(team.get('id','')),'name':str(team.get('shortDisplayName') or team.get('displayName') or team.get('name') or ''),'abbr':str(team.get('abbreviation') or ''),'color':'#'+color if re.fullmatch('[0-9A-Fa-f]{6}',color) else '#334155','logo':str(team.get('logo') or next((l.get('href') for l in team.get('logos',[]) if l.get('href')), '') or '')}

def games(params, fetch):
    league=params.get('league',['nfl'])[0]; day=params.get('date',[''])[0]
    if league not in _LEAGUES: raise ValueError('Invalid league')
    try: d=date.fromisoformat(day).strftime('%Y%m%d')
    except ValueError: raise ValueError('Choose a valid date')
    query={'dates':d,'limit':300}
    if league=='cfb':query['groups']=80
    path='/apis/site/v2/sports/football/'+_LEAGUES[league]+'/scoreboard?'+urllib.parse.urlencode(query)
    r=cached(path,fetch,30); items=[]
    for e in r['data'].get('events',[]):
        status=e.get('status',{}).get('type',{})
        items.append({'id':str(e.get('id','')),'name':e.get('shortName') or e.get('name',''),'status':status.get('shortDetail') or status.get('description',''),'state':status.get('state',''),'date':e.get('date','')})
    return {'games':items,'fetchedAt':r['fetchedAt'],'stale':r['stale']}

def summary(params,fetch):
    league=params.get('league',['nfl'])[0]; event=params.get('event',[''])[0]
    if league not in _LEAGUES or not re.fullmatch(r'\d{1,20}',event):raise ValueError('Invalid game')
    r=cached('/apis/site/v2/sports/football/'+_LEAGUES[league]+'/summary?event='+event,fetch,15)
    obj=r['data']; header=obj.get('header') or {}; box=obj.get('boxscore') or {}; comp=next(iter(header.get('competitions') or []),{}); status=comp.get('status') or {}; typ=status.get('type') or {}
    teams=[]; players=[]; order={}
    for c in comp.get('competitors',[]):
        t=team_info(c.get('team')); t.update({'score':str(c.get('score','—')),'side':c.get('homeAway',''),'stats':[]}); order[t['id']]=t; teams.append(t)
    for tbox in box.get('teams',[]):
        info=team_info(tbox.get('team')); key=info['id']; t=order.get(key)
        if t is None:
            t={**info,'score':'—','side':tbox.get('homeAway',''),'stats':[]}; teams.append(t);order[key]=t
        else:
            for k in ('logo','name','abbr'):
                if not t.get(k):t[k]=info[k]
            if info['color']!='#334155':t['color']=info['color']
        t['stats']=[{'key':str(s.get('name') or s.get('label') or ''),'label':str(s.get('label') or s.get('displayName') or s.get('name') or ''),'value':str(s.get('displayValue',s.get('value','—')))} for s in tbox.get('statistics',[]) if isinstance(s,dict)]
    teams.sort(key=lambda t:0 if t['side']=='away' else 1)
    for pb in box.get('players',[]):
        info=team_info(pb.get('team'))
        for cat in pb.get('statistics',[]):
            labels=[str(v) for v in (cat.get('labels') or cat.get('names') or cat.get('keys') or [])]
            key=str(cat.get('name') or cat.get('type') or cat.get('displayName') or '')
            rows=[]
            for row in cat.get('athletes',[]):
                a=row.get('athlete') or {}; vals=row.get('stats') or []
                if a.get('id') and vals:rows.append({'id':str(a['id']),'name':str(a.get('displayName') or a.get('shortName') or ''),'values':[str(v) if v is not None else '—' for v in vals]})
            if rows:players.append({'team':info['id'],'key':key,'name':str(cat.get('displayName') or key),'labels':labels,'rows':rows})
    if not teams:raise RuntimeError('Game box score is not available yet.')
    situation=comp.get('situation') or {}; plays=obj.get('plays') or []; last=plays[-1] if plays and isinstance(plays[-1],dict) else {}
    if not last:
        current=(obj.get('drives') or {}).get('current') or {}; last=next(iter((current.get('plays') or [])[::-1]),{})
    return {'teams':teams,'players':players,'status':typ.get('shortDetail') or typ.get('description') or '', 'state':typ.get('state',''),'clock':status.get('displayClock',''),'period':status.get('period'),'lastPlay':str(last.get('text') or situation.get('lastPlay',{}).get('text') or ''),'fetchedAt':r['fetchedAt'],'stale':r['stale']}


def live_game(params,fetch):
    """Normalize the selected scoreboard event; absent fields stay null."""
    league=params.get('league',['nfl'])[0]; event=params.get('event',[''])[0]
    if league not in _LEAGUES or not re.fullmatch(r'\d{1,20}',event):raise ValueError('Invalid game')
    try: day=date.fromisoformat(params.get('date',[''])[0]).strftime('%Y%m%d')
    except ValueError:raise ValueError('Choose a valid date')
    query={'dates':day,'limit':300}
    if league=='cfb':query['groups']=80
    r=cached('/apis/site/v2/sports/football/'+_LEAGUES[league]+'/scoreboard?'+urllib.parse.urlencode(query),fetch,12)
    e=next((x for x in r['data'].get('events',[]) if str(x.get('id'))==event),None)
    if not e:raise RuntimeError('Selected game is no longer on this date. Refresh the game list.')
    comp=next(iter(e.get('competitions') or []),{}); status=comp.get('status') or e.get('status') or {}; typ=status.get('type') or {}; sit=comp.get('situation') or {}
    def integer(v,low,high):
        if isinstance(v,bool) or not re.fullmatch(r'\d+',str(v)):return None
        n=int(v);return n if low<=n<=high else None
    state=typ.get('state',''); desc=str(typ.get('shortDetail') or typ.get('description') or '')
    period=integer(status.get('period'),0,100)
    quarter='FINAL' if state=='post' else 'HALFTIME' if 'halftime' in (str(typ.get('name',''))+' '+desc).lower() else '1ST' if state=='pre' else {1:'1ST',2:'2ND',3:'3RD',4:'4TH'}.get(period,'OT' if period and period>4 else None)
    clock=str(status.get('displayClock','')); clock=clock if re.fullmatch(r'\d{1,3}:[0-5]\d',clock) else None
    if state=='pre':clock='15:00'
    if state=='post':clock='0:00'
    teams={}
    for c in comp.get('competitors',[]):
        side=c.get('homeAway'); t=team_info(c.get('team')); score=integer(c.get('score'),0,999)
        if side not in ('away','home') or not t['id']:continue
        if score is None and state=='pre':score=0
        records=[x for x in c.get('records',[]) if isinstance(x,dict)]
        record=next((str(x.get('summary','')) for x in records if x.get('type')=='total' or str(x.get('name','')).lower()=='overall'),'')
        t.update(score=score, record=record if re.fullmatch(r'\d+-\d+(?:-\d+)?',record) else '', timeouts=integer(sit.get(side+'Timeouts',c.get('timeouts')),0,3), rank=integer((c.get('curatedRank') or {}).get('current'),1,25))
        teams[side]=t
    if set(teams)!= {'away','home'}:raise RuntimeError('Both teams are not available yet.')
    possession=sit.get('possession'); possession=possession.get('id') if isinstance(possession,dict) else possession
    side=next((s for s,t in teams.items() if t['id']==str(possession)),None)
    down=integer(sit.get('down'),1,4); distance=integer(sit.get('distance'),0,99)
    text=str(sit.get('shortDownDistanceText') or sit.get('downDistanceText') or '')
    m=re.match(r'([1-4])(?:st|nd|rd|th)\s*(?:&|and)\s*(goal|inches|\d+)',text,re.I)
    if m:
        down=down or int(m[1]); distance=distance if distance is not None else integer(m[2],0,99)
    mode='goal' if 'goal' in text.lower() and m else 'inches' if ('inches' in text.lower() or distance==0) else 'yards'
    if mode=='yards' and distance is None:down=None
    if state!='in' or quarter=='HALFTIME':side='none';down=None
    try:
        game_date=datetime.fromisoformat(str(comp.get('date') or e.get('date') or '').replace('Z','+00:00')).astimezone(ZoneInfo('America/New_York')).date().isoformat()
    except (ValueError,TypeError):game_date=date.fromisoformat(params.get('date',[''])[0]).isoformat()
    return {'gameDate':game_date,'teams':teams,'quarter':quarter,'clock':clock,'possession':side,'down':down,'distance':distance,'mode':mode,'playclock':integer(sit.get('playClock',status.get('playClock')),0,99),'status':desc,'state':state,'fetchedAt':r['fetchedAt'],'stale':r['stale']}
