mkdir -p public && cat > public/index.html <<'__SHATTERCAST_WEATHER_DEC22_16PAGES_STATIC__'
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Shatter Cast Weather Graphics - 16 Slides</title>
<style>
:root{
  --bg1:#071526; --bg2:#0b2441; --bg3:#102f57;
  --white:#f6fbff; --muted:#c8d7ea; --blue:#2fa4ff; --cyan:#5fd1ff;
  --red:#ff4d5f; --orange:#ff8c2a; --yellow:#ffd15a; --green:#3ad07c; --purple:#b38cff;
}
*{box-sizing:border-box}
html,body{margin:0;height:100%;overflow:hidden;font-family:Arial,Helvetica,sans-serif;background:#030d1c;color:var(--white)}
body{background:radial-gradient(circle at top right, rgba(95,209,255,.16), transparent 22%),radial-gradient(circle at bottom left, rgba(255,140,42,.14), transparent 26%),linear-gradient(135deg,var(--bg1),var(--bg2) 58%,var(--bg3));}
.stage{position:relative;width:100vw;height:100vh;overflow:hidden}
.stage:before{content:"";position:absolute;inset:0;background:linear-gradient(transparent 74%, rgba(1,8,18,.58) 76%, rgba(1,8,18,.96) 100%);pointer-events:none}
.brand{position:absolute;left:20px;top:16px;z-index:200;padding:12px 18px;border-radius:18px;background:rgba(4,11,25,.56);border:1px solid rgba(255,255,255,.12);font-size:30px;font-weight:1000;letter-spacing:.5px}.brand span{color:var(--cyan)}
.topic{position:absolute;right:20px;top:18px;z-index:200;padding:12px 16px;border-radius:18px;background:rgba(4,11,25,.56);border:1px solid rgba(255,255,255,.12);font-size:14px;font-weight:900;letter-spacing:1.7px;text-transform:uppercase;color:#d9ebff}
.slide{position:absolute;inset:0;padding:92px 34px 92px;display:grid;grid-template-rows:auto 1fr auto;opacity:0;transform:translateX(70px) scale(.985);transition:opacity .55s ease,transform .55s ease;pointer-events:none}
.slide.active{opacity:1;transform:none;pointer-events:auto}
.kicker{font-size:16px;letter-spacing:2.2px;text-transform:uppercase;font-weight:1000;color:#9adfff}
.headline{margin:8px 0 0;font-size:60px;line-height:.95;font-weight:1000;letter-spacing:-2px;text-transform:uppercase}
.sub{margin-top:10px;font-size:25px;font-weight:700;color:#e9f3ff}
.content{display:grid;grid-template-columns:1.08fr .92fr;gap:18px;align-items:stretch;margin-top:18px;min-height:0}.content.one{grid-template-columns:1fr}
.card{background:linear-gradient(180deg, rgba(255,255,255,.09), rgba(255,255,255,.045));border:1px solid rgba(255,255,255,.12);border-radius:24px;padding:18px;box-shadow:0 14px 35px rgba(0,0,0,.22)}
.card.accent-blue{background:linear-gradient(180deg, rgba(47,164,255,.18), rgba(255,255,255,.05))}
.card.accent-red{background:linear-gradient(180deg, rgba(255,77,95,.18), rgba(255,255,255,.05))}
.card.accent-orange{background:linear-gradient(180deg, rgba(255,140,42,.18), rgba(255,255,255,.05))}
.card.accent-purple{background:linear-gradient(180deg, rgba(179,140,255,.18), rgba(255,255,255,.05))}
.grid2{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.grid4{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.stat{padding:14px;border-radius:18px;background:rgba(0,0,0,.18);border:1px solid rgba(255,255,255,.1)}.stat .top{font-size:13px;font-weight:1000;letter-spacing:1.2px;text-transform:uppercase;color:#a7e4ff}.stat .num{font-size:42px;font-weight:1000;line-height:1;margin-top:6px}.stat .lab{font-size:17px;font-weight:800;margin-top:6px;color:#f2f7ff}
.list{display:flex;flex-direction:column;gap:12px}.bullet{padding:14px 16px;border-radius:17px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.11);font-size:20px;font-weight:760;line-height:1.26}.bullet strong{color:#ffd9b6}
.map{display:grid;grid-template-columns:repeat(5,1fr);grid-template-rows:repeat(4,1fr);gap:8px;height:100%}.region{padding:9px;border-radius:14px;border:1px solid rgba(255,255,255,.08);display:flex;align-items:flex-end;font-size:13px;font-weight:900;letter-spacing:.5px;text-transform:uppercase;background:rgba(255,255,255,.04)}
.risk-blank{background:rgba(255,255,255,.04)} .risk-mrg{background:rgba(0,145,70,.35)} .risk-slt{background:rgba(255,225,0,.42); color:#0a1222} .risk-enh{background:rgba(255,124,0,.35)} .risk-tor{background:rgba(255,77,95,.36)} .risk-snow{background:rgba(116,197,255,.32)} .risk-rain{background:rgba(136,92,255,.32)}
.bar{height:14px;border-radius:999px;background:rgba(255,255,255,.08);overflow:hidden;margin-top:8px;border:1px solid rgba(255,255,255,.09)}.fill{height:100%}.fill.tor{background:linear-gradient(90deg,#f1e64c,#ff7d34,#ff4d5f)} .fill.wind{background:linear-gradient(90deg,#ffe36a,#ffb347,#ff7d34)} .fill.hail{background:linear-gradient(90deg,#7fd7ff,#3fa8ff,#376cff)}
.labelRow{display:flex;justify-content:space-between;font-size:14px;font-weight:900;color:#d5e4f5;margin-top:5px}
.smallTitle{font-size:22px;font-weight:1000;text-transform:uppercase;margin:0 0 10px;color:#fff}
.bottom{display:flex;justify-content:space-between;gap:16px;align-items:flex-end;margin-top:14px}.say{max-width:64%;background:rgba(0,0,0,.23);border-radius:18px;padding:15px 18px;border:1px solid rgba(255,255,255,.1)}.say .t{font-size:14px;font-weight:1000;letter-spacing:2px;text-transform:uppercase;color:#a7e4ff;margin-bottom:8px}.say p{margin:0;font-size:16px;line-height:1.34;color:#fff7f0}.src{max-width:33%;font-size:12px;line-height:1.34;color:#d8e3f5;opacity:.92;text-align:right}
.controls{position:absolute;right:18px;bottom:16px;z-index:220;display:flex;align-items:center;gap:10px;padding:12px 14px;border-radius:18px;background:rgba(0,0,0,.56);border:1px solid rgba(255,255,255,.12)}.controls button{border:none;border-radius:12px;padding:10px 14px;font-weight:900;cursor:pointer;font-size:15px}.light{background:#f2f6ff;color:#082045}.dark{background:linear-gradient(180deg,#36b0ff,#0069c7);color:#fff}.ghost{background:rgba(255,255,255,.1);color:#fff}.timer{min-width:90px;text-align:center;font-weight:900}.count{font-weight:800;color:#e8f0ff}
.badges{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}.badge{padding:8px 12px;border-radius:999px;background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.14);font-size:15px;font-weight:900}
.twoColText{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.note{font-size:15px;color:#dce8fa;line-height:1.35;font-weight:700}
hr.sep{border:none;border-top:1px solid rgba(255,255,255,.1);margin:14px 0}
</style>
</head>
<body>
<div class="stage">
  <div class="brand">SHATTER <span>CAST</span></div>
  <div class="topic">Severe + Winter Weather • 16 Slides</div>

  <section class="slide active">
    <div><div class="kicker">National Weather Overview</div><h1 class="headline">Active Christmas Week Pattern</h1><div class="sub">Severe storms today and tomorrow, a major snow band in the Midwest, heavy rain farther east, and a roaring jet stream overhead.</div></div>
    <div class="content one"><div class="card accent-blue"><div class="grid4"><div class="stat"><div class="top">SPC Today</div><div class="num">2/5</div><div class="lab">Slight Risk</div></div><div class="stat"><div class="top">SPC Tomorrow</div><div class="num">2/5</div><div class="lab">Slight Risk</div></div><div class="stat"><div class="top">Snow</div><div class="num">50-80%</div><div class="lab">warning-criteria chances KS-IA-MN-WI</div></div><div class="stat"><div class="top">Jet Stream</div><div class="num">190+</div><div class="lab">mph upper-level flow possible</div></div></div><div class="badges"><div class="badge">SPC convective outlooks</div><div class="badge">WPC winter weather + heavy rain</div><div class="badge">NWS forecast discussions</div><div class="badge">Holiday travel impacts</div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">Open</div><p>Tonight we’re tracking a busy setup: severe weather on both Day 1 and Day 2, a significant Midwest snowstorm, flooding concerns, and an upper-level jet close to 200 miles per hour powering the whole thing.</p></div><div class="src">Based on today’s SPC Day 1 and Day 2 convective outlooks, WPC short range and winter-weather discussions, and NWS forecast discussions for Dec. 22–23, 2026.</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">SPC Day 1</div><h1 class="headline">Today’s Categorical Severe Outlook</h1><div class="sub">Slight Risk from the southern/central Plains into the lower Mississippi Valley and central Gulf Coast.</div></div>
    <div class="content"><div class="card accent-orange"><div class="smallTitle">Main risk zones</div><div class="map">
      <div class="region risk-blank">West</div><div class="region risk-blank">N. Plains</div><div class="region risk-slt">Central Plains</div><div class="region risk-blank">Midwest</div><div class="region risk-blank">Northeast</div>
      <div class="region risk-blank">Southwest</div><div class="region risk-slt">Southern Plains</div><div class="region risk-slt">Ozarks</div><div class="region risk-blank">Ohio Valley</div><div class="region risk-blank">Mid-Atlantic</div>
      <div class="region risk-blank">SoCal</div><div class="region risk-blank">West TX</div><div class="region risk-slt">East TX / LA / AR</div><div class="region risk-slt">Lower MS Valley</div><div class="region risk-slt">Central Gulf Coast</div>
      <div class="region risk-blank">Desert SW</div><div class="region risk-blank">South TX</div><div class="region risk-mrg">Coastal TX fringe</div><div class="region risk-mrg">AL / FL Panhandle edge</div><div class="region risk-blank">Florida Peninsula</div>
    </div></div><div class="card"><div class="list"><div class="bullet"><strong>SPC Summary:</strong> Large hail, damaging winds, and a few tornadoes are possible this afternoon through tonight.</div><div class="bullet"><strong>Where to watch:</strong> Oklahoma, Kansas, north and east Texas, Arkansas, Louisiana, Mississippi, Alabama, and the western Florida Panhandle.</div><div class="bullet"><strong>Main window:</strong> afternoon development in the Plains, then evening and overnight severe weather shifting toward east Texas and the Gulf Coast.</div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">Talk track</div><p>The overall Day 1 message is a broad Slight Risk, with multiple rounds of storms possible from the Plains into the Gulf Coast states later today and tonight.</p></div><div class="src">SPC Day 1 outlook: Slight Risk from the southern/central Plains into the lower Mississippi Valley and central Gulf Coast; severe storms capable of hail, damaging wind, and a few tornadoes, some possibly strong.【turn820643view2†L20-L29】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">SPC Day 1</div><h1 class="headline">Today’s Tornado Outlook</h1><div class="sub">A few tornadoes are possible, and SPC notes a couple could be strong.</div></div>
    <div class="content"><div class="card accent-red"><div class="smallTitle">Tornado threat focus</div><div class="list"><div class="bullet"><strong>Best corridor:</strong> central/southern Plains into east Texas, the lower Mississippi Valley, and the central Gulf Coast.</div><div class="bullet"><strong>Storm mode:</strong> discrete supercells at first, then embedded circulations within line segments tonight.</div><div class="bullet"><strong>Strong-tornado wording:</strong> SPC explicitly says a couple tornadoes could be strong.</div></div></div><div class="card"><div class="smallTitle">Hazard scale</div><div class="note">Threat coverage is not the biggest part of this setup, but the wind profiles are strong enough that any surface-based supercell could spin. That means even with a broader hail/wind setup, tornadoes are absolutely on the table.</div><div class="bar"><div class="fill tor" style="width:54%"></div></div><div class="labelRow"><span>Low</span><span>Moderate concern</span><span>High</span></div><hr class="sep"><div class="badge">Key phrase: “a few tornadoes, a couple of which could be strong”</div></div></div>
    <div class="bottom"><div class="say"><div class="t">What to say</div><p>Tornadoes aren’t the only hazard today, but the environment does support them. Any storm that stays surface-based could rotate, especially later this evening and overnight.</p></div><div class="src">SPC summary: “a few tornadoes, a couple of which could be strong.”【turn820643view2†L24-L29】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">SPC Day 1</div><h1 class="headline">Today’s Wind Outlook</h1><div class="sub">Damaging wind is one of the biggest concerns as storms organize into line segments.</div></div>
    <div class="content"><div class="card accent-orange"><div class="smallTitle">Why wind stands out</div><div class="list"><div class="bullet"><strong>50+ kt low-level flow</strong> and strong forcing support fast-moving storms.</div><div class="bullet"><strong>Upscale growth</strong> into one or more line segments raises the damaging-wind threat.</div><div class="bullet"><strong>Overnight risk</strong> increases from Texas into the lower Mississippi Valley and toward the Gulf Coast.</div></div></div><div class="card"><div class="bar"><div class="fill wind" style="width:76%"></div></div><div class="labelRow"><span>Localized</span><span>Scattered damaging gusts possible</span><span>Widespread</span></div><hr class="sep"><div class="smallTitle">Best wind corridors</div><div class="twoColText"><div class="note">• TX Panhandle / Red River zone this evening<br>• Central Oklahoma into the Ozarks<br>• East Texas into Louisiana overnight</div><div class="note">• Mississippi / Alabama later tonight<br>• Central Gulf Coast near the end of the period</div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">Talk track</div><p>If storms quickly merge into clusters or lines, the damaging-wind threat becomes more widespread. That could be the hazard more people see than anything else.</p></div><div class="src">SPC notes increasing damaging-wind potential with line segments and clusters across the southern Plains, lower Mississippi Valley, and Gulf Coast.【turn820643view2†L60-L69】【turn820643view2†L84-L90】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">SPC Day 1</div><h1 class="headline">Today’s Hail Outlook</h1><div class="sub">Large hail is possible with initial supercells and elevated storms ahead of the main line.</div></div>
    <div class="content"><div class="card accent-blue"><div class="smallTitle">Why hail is in play</div><div class="list"><div class="bullet"><strong>Cold air aloft</strong> and relatively low melting levels favor hail production.</div><div class="bullet"><strong>Initial supercells</strong> in Texas and the southern Plains could drop the larger stones.</div><div class="bullet"><strong>Elevated storms</strong> ahead of the main front may also produce hail across east Texas into Arkansas/Louisiana.</div></div></div><div class="card"><div class="bar"><div class="fill hail" style="width:70%"></div></div><div class="labelRow"><span>Small hail</span><span>Large hail possible</span><span>Greater concern</span></div><hr class="sep"><div class="note">SPC specifically mentions hail potential developing in east Texas / southeast Oklahoma / Arkansas / Louisiana, plus the Texas Coastal Plain once storms become more established later tonight.</div></div></div>
    <div class="bottom"><div class="say"><div class="t">On-air line</div><p>Hail may be the first severe hazard we see before storms fully organize, especially in any isolated or semi-discrete storm that gets going ahead of the line.</p></div><div class="src">SPC references hail potential with elevated storms in east TX into AR/LA and with supercells near the Texas Coastal Plain later tonight.【turn820643view2†L71-L79】【turn820643view2†L84-L90】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">Model Focus</div><h1 class="headline">HRRR Idea For Today</h1><div class="sub">Use this as your “latest run trend” slide while you talk through timing and storm mode.</div></div>
    <div class="content"><div class="card accent-purple"><div class="smallTitle">Suggested timing breakdown</div><div class="list"><div class="bullet"><strong>Late afternoon:</strong> initial development from northeast Oklahoma into eastern Kansas / western Missouri.</div><div class="bullet"><strong>Evening:</strong> storms expand near the TX Panhandle, central Oklahoma, and the Red River area.</div><div class="bullet"><strong>Night:</strong> clusters and line segments spread into east Texas, Louisiana, Arkansas, Mississippi, Alabama, and the central Gulf Coast.</div></div></div><div class="card"><div class="smallTitle">How to present it</div><div class="note">Open a real HRRR browser tab or model page on another screen if you want a live map, but this slide gives you the talking points: initiation, upscale growth, overnight Gulf Coast transfer, and hazard evolution from hail to wind/tornado.</div><div class="badges"><div class="badge">Initiation</div><div class="badge">Supercells</div><div class="badge">Line segments</div><div class="badge">Overnight Gulf Coast push</div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">What to say</div><p>The HRRR idea today is pretty straightforward: storms fire in the Plains, organize by evening, then race southeast and east through the overnight with multiple severe hazards.</p></div><div class="src">Timing concept is consistent with SPC’s Day 1 discussion of afternoon Plains development and overnight activity toward east TX and the central Gulf Coast.【turn820643view2†L43-L53】【turn820643view2†L92-L102】</div></div>
  </section>

  

  <section class="slide">
    <div><div class="kicker">SPC Day 2</div><h1 class="headline">Tomorrow’s Categorical Severe Outlook</h1><div class="sub">Slight Risk across the Gulf Coast states and in portions of Illinois and Indiana.</div></div>
    <div class="content"><div class="card accent-orange"><div class="smallTitle">Main risk zones</div><div class="map">
      <div class="region risk-blank">West</div><div class="region risk-blank">N. Plains</div><div class="region risk-blank">Central Plains</div><div class="region risk-mrg">Great Lakes</div><div class="region risk-blank">Northeast</div>
      <div class="region risk-blank">Southwest</div><div class="region risk-blank">South Plains</div><div class="region risk-blank">Mid-MS Valley</div><div class="region risk-slt">Illinois / Indiana</div><div class="region risk-mrg">Ohio Valley</div>
      <div class="region risk-blank">Texas</div><div class="region risk-blank">Lower TX</div><div class="region risk-mrg">TN Valley</div><div class="region risk-slt">Central/Eastern Gulf Coast</div><div class="region risk-mrg">Carolinas</div>
      <div class="region risk-blank">South TX</div><div class="region risk-blank">West Gulf</div><div class="region risk-mrg">AL / GA inland</div><div class="region risk-slt">FL Panhandle / Gulf Coast arc</div><div class="region risk-mrg">Southeast</div>
    </div></div><div class="card"><div class="list"><div class="bullet"><strong>SPC Summary:</strong> severe thunderstorms appear possible across the Gulf Coast states and in portions of Illinois and Indiana on Wednesday.</div><div class="bullet"><strong>Marginal expansion:</strong> parts of the Great Lakes, Tennessee Valley, and Carolinas also get a broader lower-end severe risk.</div><div class="bullet"><strong>Tomorrow’s story:</strong> a dual-focus setup—one farther north near Illinois/Indiana, one farther south along the Gulf Coast states.</div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">Talk track</div><p>Tomorrow’s outlook keeps a Slight Risk in two separate corridors: the Gulf Coast states and parts of Illinois and Indiana, which is something a lot of Midwest viewers will want to keep an eye on.</p></div><div class="src">SPC Day 2 summary: Slight Risk across the Gulf Coast states and in portions of Illinois and Indiana; Marginal Risk extending into the Great Lakes, Tennessee Valley, and Carolinas.【turn514006search0】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">SPC Day 2</div><h1 class="headline">Tomorrow’s Tornado Outlook</h1><div class="sub">Brief tornadoes remain possible, especially where storms can tap the strongest low-level shear.</div></div>
    <div class="content"><div class="card accent-red"><div class="list"><div class="bullet"><strong>Gulf Coast focus:</strong> stronger moisture and shear support at least a tornado concern with storms racing east.</div><div class="bullet"><strong>Illinois / Indiana focus:</strong> low-topped, fast-moving storms may still spin, even if instability is limited.</div><div class="bullet"><strong>Primary phrase:</strong> this is a fast-moving setup where short-lived tornadoes could happen quickly.</div></div></div><div class="card"><div class="bar"><div class="fill tor" style="width:48%"></div></div><div class="labelRow"><span>Low</span><span>Watch the shear profiles</span><span>Higher</span></div><hr class="sep"><div class="note">For your graphic narration, emphasize speed: storms tomorrow may not look classic, but the wind field is strong enough that any favorable cell can become dangerous in a hurry.</div></div></div>
    <div class="bottom"><div class="say"><div class="t">Narration idea</div><p>This may be more of a fast-moving severe-weather day than a high-instability day, but tornadoes still can’t be ignored, especially in the stronger shear corridors.</p></div><div class="src">SPC Day 2 keeps a severe setup across the Gulf Coast and IL/IN while WPC and local NWS discussions note the role of very strong wind fields.【turn514006search0】【turn634507search0】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">SPC Day 2</div><h1 class="headline">Tomorrow’s Wind Outlook</h1><div class="sub">Damaging gusts may be the most widespread hazard on Wednesday.</div></div>
    <div class="content"><div class="card accent-orange"><div class="list"><div class="bullet"><strong>Illinois / Indiana:</strong> strong forcing and fast storm motion may support a quick line or low-topped supercells.</div><div class="bullet"><strong>Gulf Coast states:</strong> repeated convection along the cold front may bring pockets of damaging wind.</div><div class="bullet"><strong>Cold-front sweep:</strong> winds outside of thunderstorms also become a story once the system pulls through.</div></div></div><div class="card"><div class="bar"><div class="fill wind" style="width:82%"></div></div><div class="labelRow"><span>Localized</span><span>Scattered wind damage</span><span>Broader concern</span></div><hr class="sep"><div class="note">Tomorrow’s severe setup is strongly forced. That usually means damaging winds become the easiest severe hazard to realize over a larger area.</div></div></div>
    <div class="bottom"><div class="say"><div class="t">Best line</div><p>If you’re looking for the most widespread severe hazard tomorrow, damaging wind is probably at the top of the list, especially with storms moving so quickly.</p></div><div class="src">NWS Chicago notes a conditional severe threat Wednesday with primary hazards including damaging wind gusts and brief tornadoes.【turn935068search2】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">SPC Day 2</div><h1 class="headline">Tomorrow’s Hail Outlook</h1><div class="sub">Hail risk should still exist, but wind may be the easier hazard to realize over a broad area.</div></div>
    <div class="content"><div class="card accent-blue"><div class="list"><div class="bullet"><strong>Best hail chance:</strong> any semi-discrete storm ahead of the main line, especially in the Gulf Coast corridor.</div><div class="bullet"><strong>Farther north:</strong> limited instability may cap hail size, but isolated severe hail is still possible.</div><div class="bullet"><strong>Presentation note:</strong> keep hail as a secondary hazard tomorrow behind wind, but still worth mentioning.</div></div></div><div class="card"><div class="bar"><div class="fill hail" style="width:52%"></div></div><div class="labelRow"><span>Low</span><span>Secondary severe hazard</span><span>Higher</span></div><hr class="sep"><div class="note">You can phrase this as: “hail is still possible, especially in any isolated storm, but tomorrow may lean more toward damaging winds and quick spin-up issues.”</div></div></div>
    <div class="bottom"><div class="say"><div class="t">Narration angle</div><p>Tomorrow’s setup still has hail in it, but compared to today, it feels more like a secondary part of the story than the headline.</p></div><div class="src">SPC Day 2 maintains broad severe concern, while regional NWS discussions emphasize strong wind fields and fast storm motion for Wednesday.【turn514006search0】【turn634507search0】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">Model Focus</div><h1 class="headline">HRRR Idea For Tomorrow</h1><div class="sub">A dual-region severe setup with Midwest and Gulf Coast attention.</div></div>
    <div class="content"><div class="card accent-purple"><div class="smallTitle">Suggested timing breakdown</div><div class="list"><div class="bullet"><strong>Morning:</strong> ongoing showers and storms near the Gulf Coast and lower Mississippi Valley.</div><div class="bullet"><strong>Afternoon:</strong> severe potential peaks in parts of Illinois and Indiana as the stronger forcing arrives.</div><div class="bullet"><strong>Evening:</strong> storms continue east across the Southeast / southern Appalachians with heavy rain and a severe risk farther east.</div></div></div><div class="card"><div class="smallTitle">How to present it</div><div class="note">This is your “watch the latest HRRR” page. Use it to talk through the Midwest warm sector, the IL/IN corridor, and the Gulf Coast storms that may already be ongoing in the morning before the focus shifts eastward.</div><div class="badges"><div class="badge">Morning Gulf Coast storms</div><div class="badge">Afternoon IL/IN</div><div class="badge">Evening East shift</div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">Talk track</div><p>The tomorrow HRRR slide is all about timing. We’ll watch whether the model keeps a two-zone severe look—one near the Gulf Coast and one up around Illinois and Indiana.</p></div><div class="src">Consistent with SPC Day 2 dual-corridor setup and WPC short-range forecast highlighting severe storms on Wednesday in both regions.【turn514006search0】【turn398878search5】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">WPC Winter Weather</div><h1 class="headline">Snow Outlook: Major Midwest Travel Trouble</h1><div class="sub">Confidence is increasing in a significant snowstorm from Kansas and Iowa north into Minnesota and Wisconsin.</div></div>
    <div class="content"><div class="card accent-blue"><div class="smallTitle">Main snow corridor</div><div class="map">
      <div class="region risk-blank">West</div><div class="region risk-blank">Northern Rockies</div><div class="region risk-blank">Dakotas</div><div class="region risk-snow">Upper Midwest</div><div class="region risk-blank">Great Lakes East</div>
      <div class="region risk-blank">Southwest</div><div class="region risk-snow">CO / NM mtns</div><div class="region risk-snow">NE Kansas</div><div class="region risk-snow">Central Iowa</div><div class="region risk-snow">SE Minnesota / NW Wisconsin</div>
      <div class="region risk-blank">AZ high terrain</div><div class="region risk-blank">TX Panhandle fringe</div><div class="region risk-snow">Northern Minnesota</div><div class="region risk-mrg">Western Great Lakes</div><div class="region risk-blank">Northeast</div>
      <div class="region risk-blank">South</div><div class="region risk-blank">Lower Plains</div><div class="region risk-blank">Mid-South</div><div class="region risk-blank">Ohio Valley</div><div class="region risk-blank">East Coast</div>
    </div></div><div class="card"><div class="list"><div class="bullet"><strong>WPC confidence:</strong> 50–80% chances of warning-criteria snowfall from far northeast Kansas to central Iowa to southeast Minnesota, northwest Wisconsin, and northern Minnesota.</div><div class="bullet"><strong>Wind + snow:</strong> blowing snow and near-blizzard conditions are possible at times.</div><div class="bullet"><strong>Travel angle:</strong> this is a major pre-Christmas travel impact zone.</div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">On-air line</div><p>Severe weather is only half the story. The winter side of this system could be a huge issue from Kansas through Iowa and up into Minnesota and Wisconsin, with heavy snow and blowing snow both in play.</p></div><div class="src">WPC winter-weather discussion says guidance shows widespread 50–80% chances for warning-criteria snow from far northeast KS to central IA to southeast MN, northwest WI, and northern MN, with blowing snow and near-blizzard conditions possible.【turn398878search9】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">Upper-air driver</div><h1 class="headline">Near-200 MPH Jet Stream</h1><div class="sub">This system is being fueled by an extremely strong subtropical jet nosing into the Great Lakes.</div></div>
    <div class="content"><div class="card accent-red"><div class="grid3"><div class="stat"><div class="top">LOT AFD</div><div class="num">165+</div><div class="lab">kt jet noted</div></div><div class="stat"><div class="top">In mph</div><div class="num">190+</div><div class="lab">close to 200 mph</div></div><div class="stat"><div class="top">Result</div><div class="num">Strong</div><div class="lab">cyclogenesis + severe wx</div></div></div><hr class="sep"><div class="note">That upper-level jet helps deepen the surface low, strengthens the wind field, boosts storm organization, and supports both the severe-weather side and the winter-weather side of the storm.</div></div><div class="card"><div class="list"><div class="bullet"><strong>Why it matters:</strong> stronger jet = stronger lift, stronger wind shear, and a more dynamic storm system.</div><div class="bullet"><strong>Severe side:</strong> supports damaging winds, storm organization, and tornado potential.</div><div class="bullet"><strong>Winter side:</strong> helps intensify the low and tighten the gradient, increasing wind and blowing snow.</div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">Best wording</div><p>When I say 200 mile-an-hour jet stream winds are possible, I’m talking about the upper-level engine driving this whole storm. It’s one of the biggest reasons this setup is so active.</p></div><div class="src">NWS Chicago discussion references a robust 165+ kt upper-level subtropical jet; 165 kt is roughly 190 mph, i.e., close to 200 mph.【turn634507search0】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">Extra hazard</div><h1 class="headline">Flooding / Heavy Rain Adds To The Story</h1><div class="sub">Central Gulf Coast today, then the Southeast and southern Appalachians tomorrow.</div></div>
    <div class="content"><div class="card accent-purple"><div class="grid2"><div class="stat"><div class="top">Today</div><div class="num">2/4</div><div class="lab">Slight excessive-rain risk</div></div><div class="stat"><div class="top">Tomorrow</div><div class="num">3/4</div><div class="lab">Moderate risk in SE / S. Appalachians</div></div></div><hr class="sep"><div class="note">This gives you another strong add-on slide: not just severe storms and snow, but also a meaningful heavy-rain and flooding story as the system progresses east.</div></div><div class="card"><div class="list"><div class="bullet"><strong>Today:</strong> central Gulf Coast heavy-rain concern.</div><div class="bullet"><strong>Tomorrow:</strong> Southeast / southern Appalachians become the heavier-rain focus.</div><div class="bullet"><strong>Travel angle:</strong> standing water, reduced visibility, and airport delays are possible.</div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">Why keep this</div><p>This is one of the best extra slides to add because it widens the audience. Even people outside the severe or snow zones could still have impactful weather from heavy rain.</p></div><div class="src">WPC short-range forecast discussion highlights a Slight Risk of excessive rainfall today over parts of the central Gulf Coast and a Moderate Risk tomorrow over parts of the Southeast and southern Appalachians.【turn398878search5】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">Cold side</div><h1 class="headline">Sharp Cold Blast After The Front</h1><div class="sub">Much colder air, gusty winds, and snow showers follow the storm.</div></div>
    <div class="content"><div class="card"><div class="list"><div class="bullet"><strong>Post-frontal wind:</strong> strong westerly winds and a sharp temperature drop arrive after the system passes.</div><div class="bullet"><strong>Wind chills:</strong> single digits and teens are possible in parts of the Midwest / Great Lakes after the front.</div><div class="bullet"><strong>Christmas Eve add-on:</strong> snow showers or flurries may whip around behind the main storm.</div></div></div><div class="card accent-blue"><div class="grid3"><div class="stat"><div class="top">Wind gusts</div><div class="num">30-40</div><div class="lab">mph behind the front</div></div><div class="stat"><div class="top">Wind chills</div><div class="num">Teens</div><div class="lab">single digits in spots</div></div><div class="stat"><div class="top">Behind system</div><div class="num">Snow</div><div class="lab">showers / flurries possible</div></div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">On-air note</div><p>Don’t forget the back side. Once the severe weather and rain move through, the colder and windier weather becomes the next travel issue.</p></div><div class="src">NWS Chicago key messages mention sharply colder air arriving for Christmas Eve, gusts up to 30–40 mph, wind chills in the teens/single digits, and wind-whipped snow showers/flurries.【turn935068search2】</div></div>
  </section>

  <section class="slide">
    <div><div class="kicker">Wrap-up</div><h1 class="headline">Key Messages For Your Forecast</h1><div class="sub">A clean final slide you can read almost word-for-word.</div></div>
    <div class="content one"><div class="card accent-blue"><div class="list"><div class="bullet"><strong>1.</strong> Severe storms are possible both today and tomorrow with a Slight Risk on both days.</div><div class="bullet"><strong>2.</strong> Today’s severe focus runs from the southern/central Plains to the lower Mississippi Valley and central Gulf Coast.</div><div class="bullet"><strong>3.</strong> Tomorrow shifts the severe focus to the Gulf Coast states and parts of Illinois and Indiana.</div><div class="bullet"><strong>4.</strong> A significant snowstorm is likely across parts of Kansas, Iowa, Minnesota, and Wisconsin with blowing snow and travel trouble.</div><div class="bullet"><strong>5.</strong> The whole system is being powered by a roaring upper-level jet near 190 to 200 miles per hour.</div><div class="bullet"><strong>6.</strong> Heavy rain, flooding, and a sharp cold blast on the back side add even more impacts.</div></div></div></div>
    <div class="bottom"><div class="say"><div class="t">Close</div><p>That’s the full national weather picture. Keep checking for updates, especially on the latest SPC outlooks, WPC winter forecasts, and local NWS offices before you go live.</p></div><div class="src">Source base: SPC Day 1/Day 2 convective outlooks, WPC winter-weather and short-range discussions, and NWS forecast discussions for Dec. 22–23, 2026.【turn820643view2】【turn514006search0】【turn398878search5】【turn398878search9】【turn634507search0】</div></div>
  </section>

  <div class="controls">
    <button class="light" id="prev">Back</button>
    <button class="dark" id="pause">Pause</button>
    <div class="timer" id="timer">1:00</div>
    <button class="light" id="next">Next</button>
    <button class="ghost" id="restart">Restart</button>
    <div class="count" id="count">1 / 16</div>
  </div>
</div>
<script>
const slides=[...document.querySelectorAll('.slide')];
let i=0, auto=true, slideSeconds=60, remain=slideSeconds, interval;
const timer=document.getElementById('timer'), count=document.getElementById('count'), pause=document.getElementById('pause');
function fmt(s){const m=Math.floor(s/60),sec=String(s%60).padStart(2,'0');return `${m}:${sec}`;}
function render(){slides.forEach((s,n)=>s.classList.toggle('active',n===i));timer.textContent=fmt(remain);count.textContent=`${i+1} / ${slides.length}`;}
function go(n){i=(n+slides.length)%slides.length;remain=slideSeconds;render();}
function next(){go(i+1)} function prev(){go(i-1)}
function tick(){clearInterval(interval);interval=setInterval(()=>{if(!auto) return; remain--; if(remain<0){next(); remain=slideSeconds;} timer.textContent=fmt(remain);},1000)}
document.getElementById('next').onclick=next; document.getElementById('prev').onclick=prev; document.getElementById('restart').onclick=()=>{i=0;remain=slideSeconds;render();};
pause.onclick=()=>{auto=!auto; pause.textContent=auto?'Pause':'Play';};
document.addEventListener('keydown',e=>{if(e.key==='ArrowRight')next(); if(e.key==='ArrowLeft')prev(); if(e.key===' '){e.preventDefault(); auto=!auto; pause.textContent=auto?'Pause':'Play';}});
render(); tick();
</script>
</body>
</html>
__SHATTERCAST_WEATHER_DEC22_16PAGES_STATIC__
