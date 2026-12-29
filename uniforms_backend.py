"""Public NFL uniform schedule lookup. Selection never depends on this optional feed."""
from datetime import date
from html.parser import HTMLParser
from urllib.request import Request, urlopen
import re, time, threading
from concurrent.futures import ThreadPoolExecutor

SOURCE = 'https://www.colorwaysports.com/stories/nfl-uniform-schedule-{season}'
NAMES = dict(ARI='Cardinals', ATL='Falcons', BAL='Ravens', BUF='Bills', CAR='Panthers',
 CHI='Bears', CIN='Bengals', CLE='Browns', DAL='Cowboys', DEN='Broncos', DET='Lions',
 GB='Packers', HOU='Texans', IND='Colts', JAX='Jaguars', KC='Chiefs', LAC='Chargers',
 LAR='Rams', LV='Raiders', MIA='Dolphins', MIN='Vikings', NE='Patriots', NO='Saints',
 NYG='Giants', NYJ='Jets', PHI='Eagles', PIT='Steelers', SEA='Seahawks', SF='49ers',
 TB='Buccaneers', TEN='Titans', WSH='Commanders')
ALIASES={'WAS':'WSH','JAC':'JAX','LA':'LAR','OAK':'LV','SD':'LAC'}
BY_NAME={v.lower():k for k,v in NAMES.items()}
_LOCK=threading.Lock()
_CACHE={}
_TEAM_LINKS={}
_TEAM_CACHE={}
TTL=1200

# Published Week 16/17 schedule as of Dec 28, 2026. Only exact matches are used
# when the source is temporarily unavailable; never imply later confirmation.
_SEED = {
 ('2026-12-28','NYG','DET'):('White (confirmed)','Black (confirmed)'),
 ('2026-12-25','GB','CHI'):('White (worn)','Rivalries (worn)'),
 ('2026-12-31','BAL','CIN'):('Darkness Falls (confirmed)','White (schedule)'),
 ('2027-01-02','WSH','JAX'):('White (confirmed)','Teal (schedule)'),
 ('2027-01-02','KC','LAC'):('White (schedule)','Super Chargers (confirmed)'),
 ('2027-01-03','NO','ATL'):('White (confirmed)','Red (confirmed)'),
 ('2027-01-03','IND','CLE'):('White (schedule)','Brown (schedule)'),
 ('2027-01-03','NYG','DAL'):('Blue (confirmed)','White (confirmed)'),
 ('2027-01-03','PIT','TEN'):('White (schedule)','Titans Blue (schedule)'),
 ('2027-01-03','BUF','MIA'):('White (schedule)','Dark Water (confirmed)'),
 ('2027-01-03','MIN','NYJ'):('Winter Warrior (schedule)','Green (schedule)'),
 ('2027-01-03','LAR','TB'):('White (confirmed)','Red (schedule)'),
 ('2027-01-03','SEA','CAR'):('White (schedule)','Black (confirmed)'),
 ('2027-01-03','LV','ARI'):('White (schedule)','Cardinal Red (confirmed)'),
 ('2027-01-03','DET','CHI'):('White (schedule)','Navy (schedule)'),
 ('2027-01-03','PHI','SF'):('White (schedule)','Red 1994 Throwback (confirmed)'),
 ('2027-01-03','DEN','NE'):('Summit White (confirmed)','Navy (schedule)'),
 ('2027-01-04','HOU','GB'):('White (schedule)','Green (schedule)'),
}

class Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables=[];self.table=None;self.row=None;self.cell=None
        self.depth=0
    def handle_starttag(self,tag,attrs):
        if tag=='table':
            self.depth+=1
            if self.depth==1:self.table=[]
        if self.depth!=1:return
        if tag=='tr':self.row=[]
        if tag in ('td','th') and self.row is not None:self.cell=[]
        if tag=='br' and self.cell is not None:self.cell.append(' ')
    def handle_data(self,text):
        if self.cell is not None:self.cell.append(text)
    def handle_endtag(self,tag):
        if self.depth==1:
            if tag in ('td','th') and self.cell is not None and self.row is not None:
                self.row.append(' '.join(''.join(self.cell).split()));self.cell=None
            elif tag=='tr' and self.row is not None and self.table is not None:
                self.table.append(self.row);self.row=None
            elif tag=='table' and self.table is not None:
                self.tables.append(self.table);self.table=None
        if tag=='table':self.depth=max(0,self.depth-1)

def code_for(name):
    name=' '.join(name.lower().split()).strip()
    for nickname,code in BY_NAME.items():
        if name==nickname or name.endswith(' '+nickname):return code
    return None

def parse_schedule(html, season):
    parser=Tables();parser.feed(html);result={}
    for table in parser.tables:
        # Only the published matchup tables; ignore team stats and other tables.
        cols=None
        for row in table:
            low=[x.lower() for x in row]
            if any('road team wears' in x for x in low) and any('home team wears' in x for x in low):
                try:cols=(next(i for i,v in enumerate(low) if 'day' in v or 'date' in v),next(i for i,v in enumerate(low) if v=='game' or 'matchup' in v),next(i for i,v in enumerate(low) if 'road team wears' in v),next(i for i,v in enumerate(low) if 'home team wears' in v))
                except StopIteration:cols=None
                continue
            if not cols or len(row)<=max(cols):continue
            day,match,away,home=(row[i] for i in cols)
            md=re.search(r'\b(\d{1,2})/(\d{1,2})\b',day)
            pair=re.split(r'\s+(?:at|@)\s+',match,flags=re.I)
            if not md or len(pair)!=2:continue
            a,h=map(code_for,pair)
            if not a or not h:continue
            month,dd=map(int,md.groups())
            try:date_key=date(season+(month<=2),month,dd).isoformat()
            except ValueError:continue
            if away and home:result[(date_key,a,h)]=(away[:100],home[:100])
    return result

class TextAndLinks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.tokens=[];self.href=None;self.anchor=[];self.links={};self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','noscript'):self.skip+=1
        if tag=='a' and not self.skip:
            self.href=dict(attrs).get('href','');self.anchor=[]
    def handle_data(self,text):
        if self.skip:return
        text=' '.join(text.split())
        if text:
            self.tokens.append(text)
            if self.href is not None:self.anchor.append(text)
    def handle_endtag(self,tag):
        if tag in ('script','style','noscript'):self.skip=max(0,self.skip-1)
        if tag=='a' and self.href is not None:
            name=' '.join(self.anchor)
            code=code_for(name)
            if code and re.fullmatch(r'/stories/[a-z0-9-]+-uniform-schedule-\d{4}',self.href):self.links[code]=self.href
            self.href=None;self.anchor=[]

def request_html(url):
    req=Request(url,headers={'User-Agent':'SportscastStudio/2.0 (football uniform schedule)','Accept':'text/html'})
    with urlopen(req,timeout=4) as r:
        return r.read(5_000_000).decode('utf-8',errors='replace')

def fetch_schedule(season):
    now=time.monotonic()
    with _LOCK:
        entry=_CACHE.get(season)
        if entry and now-entry[0]<TTL:return entry[1]
    try:
        html=request_html(SOURCE.format(season=season))
        rows=parse_schedule(html,season)
        meta=TextAndLinks();meta.feed(html)
        if not rows and not meta.links:raise ValueError('no supported matchup schedule')
        with _LOCK:_TEAM_LINKS[season]=meta.links
    except Exception:
        rows=entry[1] if entry else {}
    with _LOCK:
        if len(_CACHE)>4:_CACHE.clear();_TEAM_LINKS.clear()
        _CACHE[season]=(now,rows)
    return rows

def parse_team_schedule(html,season):
    parser=TextAndLinks();parser.feed(html)
    text=' '.join(parser.tokens)
    rows={}
    # Cards on a team's schedule contain week, opponent, jersey and game date.
    names='|'.join(re.escape(n) for n in NAMES.values())
    pat=r'\bWEEK\s+(\d{1,2})\s+(at|vs\.?)\s+('+names+r')\s+(.{1,120}?)\s+(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s*·?\s*(Sep|Oct|Nov|Dec|Jan|Feb)\s+(\d{1,2})\b'
    months={'Sep':9,'Oct':10,'Nov':11,'Dec':12,'Jan':1,'Feb':2}
    for m in re.finditer(pat,text,re.I):
        _,side,opponent,label,month,day=m.groups()
        month=months[month.title()]
        try:day=date(season+(month<=2),month,int(day)).isoformat()
        except ValueError:continue
        label=label.strip()
        if not label or label.lower() in ('tba','off','bye'):continue
        if '★' in label and not any(x in label.lower() for x in ('confirmed','worn','announced')):label=label.replace('★','').strip()+' (confirmed)'
        rows[(day,code_for(opponent),'away' if side.lower()=='at' else 'home')]=label[:100]
    return rows

def team_schedule(season,code):
    key=(season,code);now=time.monotonic()
    with _LOCK:
        entry=_TEAM_CACHE.get(key)
        if entry and now-entry[0]<TTL:return entry[1]
        path=_TEAM_LINKS.get(season,{}).get(code)
    if not path:return {}
    try:rows=parse_team_schedule(request_html('https://www.colorwaysports.com'+path),season)
    except Exception:rows=entry[1] if entry else {}
    with _LOCK:
        if len(_TEAM_CACHE)>64:_TEAM_CACHE.clear()
        _TEAM_CACHE[key]=(now,rows)
    return rows

def jersey_details(label,code,default_state):
    text=' '.join(str(label).split())[:100]
    low=text.lower()
    state='confirmed' if any(x in low for x in ('(confirmed)','(worn)','(announced)')) else 'scheduled' if '(schedule)' in low else default_state
    # The label describes the jersey first; a later pants or helmet color isn't the jersey.
    first=re.split(r'\s*[·|]\s*',low)[0]
    if 'helmet' in first and '·' in low:
        segments=low.split('·')
        if len(segments)>1 and 'pants' not in segments[1]:first=segments[1].strip()
    if code=='CHI' and 'rivalries' in low:look='rivalry'
    elif any(x in first for x in ('winter warrior','summit white','arctic white','vintage white','all white','white')):look='white'
    elif any(x in first for x in ('darkness falls','midnight mode','all black','black')):look='black'
    elif 'dark water' in first or 'super chargers' in first:look='primary'
    else:look='primary'
    return {'label':re.sub(r'\s*\((?:confirmed|schedule|worn|announced)\)\s*','',text,flags=re.I).strip(),'look':look,'status':state}

def uniforms(params):
    league=params.get('league',['nfl'])[0]
    if league not in ('nfl','cfb'):raise ValueError('Invalid league')
    try:day=date.fromisoformat(params.get('date',[''])[0])
    except ValueError:raise ValueError('Choose a valid date')
    a,h=(ALIASES.get(str(params.get(s,[''])[0]).upper(),str(params.get(s,[''])[0]).upper()) for s in ('away','home'))
    if not all(re.fullmatch(r'[A-Z0-9_\-]{1,20}',x) for x in (a,h)):raise ValueError('Select a valid matchup')
    # Most home teams wear team color; Dallas usually chooses white at home.
    # These are estimates only, never represented as team announcements.
    estimated=('Primary team color','White') if league=='nfl' and h=='DAL' else ('White','Primary team color')
    season=day.year-(day.month<=2)
    key=(day.isoformat(),a,h);source='';status='estimated';labels=estimated
    if league=='nfl' and a in NAMES and h in NAMES:
        found=fetch_schedule(season).get(key)
        if found:
            labels=found;source=SOURCE.format(season=season);status='scheduled'
        elif key in _SEED:
            labels=_SEED[key];source=SOURCE.format(season=season);status='published snapshot'
        elif _TEAM_LINKS.get(season):
            with ThreadPoolExecutor(max_workers=2) as pool:
                af=pool.submit(team_schedule,season,a);hf=pool.submit(team_schedule,season,h)
                av=af.result().get((day.isoformat(),h,'away'));hv=hf.result().get((day.isoformat(),a,'home'))
            if av or hv:
                source=SOURCE.format(season=season);status='scheduled' if av and hv else 'partial'
                labels=(av or estimated[0],hv or estimated[1])
    out={}
    for i,(side,code,label) in enumerate([('away',a,labels[0]),('home',h,labels[1])]):
        ds='estimated' if status=='partial' and label==estimated[i] else 'scheduled' if status=='partial' else status
        d=jersey_details(label,code,ds)
        if status=='published snapshot':d['status']='published snapshot'
        out[side]=d
    return {'uniforms':out,'source':source,'sourceStatus':status,'date':day.isoformat()}
