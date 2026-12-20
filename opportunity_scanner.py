"""Experimental, rules-based opportunity watchlist with opt-in publishing."""
import json, math, sqlite3, time, threading, hashlib, random
from datetime import datetime, timezone, timedelta
import requests

BASE='https://api.binance.com/api/v3'
BYBIT='https://api.bybit.com/v5/market'
KRAKEN='https://api.kraken.com/0/public'
COINBASE='https://api.exchange.coinbase.com'
SESSION=requests.Session()
STABLE={'USDC','FDUSD','TUSD','USDP','DAI','EUR','TRY','BRL','BIDR','ARS','UAH','RUB','GBP','AUD'}

def utcnow(): return datetime.now(timezone.utc).isoformat(timespec='seconds')
def init(db_path):
    with sqlite3.connect(db_path) as db:
        db.execute('CREATE TABLE IF NOT EXISTS runtime_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
        db.execute('''CREATE TABLE IF NOT EXISTS opportunity_alerts (
          id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT NOT NULL, side TEXT NOT NULL,
          strategy TEXT NOT NULL, timeframe TEXT NOT NULL, entry REAL NOT NULL, stop_loss REAL NOT NULL,
          tp1 REAL NOT NULL, tp2 REAL NOT NULL, tp3 REAL NOT NULL, rr REAL NOT NULL,
          last_price REAL NOT NULL, reason TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'WATCH',
          created TEXT NOT NULL, expires TEXT NOT NULL, post_text TEXT NOT NULL,
          posted_at TEXT NOT NULL DEFAULT '',
          UNIQUE(symbol,side,strategy,timeframe,created))''')
        db.execute('CREATE INDEX IF NOT EXISTS idx_opportunity_created ON opportunity_alerts(created)')
        db.execute('''CREATE TABLE IF NOT EXISTS opportunity_activity (
          id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT NOT NULL,
          kind TEXT NOT NULL, symbol TEXT NOT NULL DEFAULT '', detail TEXT NOT NULL DEFAULT '')''')
        for column in ('auto_publish INTEGER NOT NULL DEFAULT 0', "publish_error TEXT NOT NULL DEFAULT ''",
                       "posted_at TEXT NOT NULL DEFAULT ''"):
            try: db.execute('ALTER TABLE opportunity_alerts ADD COLUMN '+column)
            except sqlite3.OperationalError: pass

def coin_base(symbol):
    return str(symbol).removesuffix('USDT').removesuffix('USD')

def recently_published_coin_bases(db_path):
    cutoff=(datetime.now(timezone.utc)-timedelta(hours=24)).isoformat(timespec='seconds')
    with sqlite3.connect(db_path) as db:
        rows=db.execute("""SELECT symbol FROM opportunity_alerts
            WHERE status='PUBLISHED' AND COALESCE(NULLIF(posted_at,''),created)>?""",(cutoff,)).fetchall()
    return {coin_base(row[0]) for row in rows}

def api(path,params=None):
    r=SESSION.get(BASE+path,params=params,timeout=12)
    r.raise_for_status(); return r.json()

def universe(limit=100):
    info=api('/exchangeInfo'); tickers=api('/ticker/24hr')
    active={s['symbol'] for s in info['symbols'] if s.get('status')=='TRADING' and s.get('quoteAsset')=='USDT' and s.get('isSpotTradingAllowed',False) and s.get('baseAsset') not in STABLE and not s.get('baseAsset','').endswith(('UP','DOWN','BULL','BEAR'))}
    ranked=sorted((t for t in tickers if t['symbol'] in active),key=lambda t:float(t.get('quoteVolume',0)),reverse=True)
    return [t['symbol'] for t in ranked[:limit]]

def bybit(path, params=None):
    r=SESSION.get(BYBIT+path,params=params,timeout=15)
    r.raise_for_status()
    data=r.json()
    if data.get('retCode') != 0:
        raise RuntimeError('Bybit market data error: '+str(data.get('retMsg','unknown')))
    return data.get('result',{})

def bybit_universe(limit=100):
    # Public Bybit spot market metadata and 24h turnover, no API key.
    instruments=[]; cursor=None
    for _ in range(12):
        params={'category':'spot','limit':1000}
        if cursor: params['cursor']=cursor
        page=bybit('/instruments-info',params)
        instruments.extend(page.get('list',[]))
        cursor=page.get('nextPageCursor')
        if not cursor:break
    active={s['symbol'] for s in instruments if s.get('status')=='Trading' and s.get('quoteCoin')=='USDT' and s.get('baseCoin') not in STABLE and not s.get('baseCoin','').endswith(('UP','DOWN','BULL','BEAR'))}
    tickers=bybit('/tickers',{'category':'spot'}).get('list',[])
    ranked=sorted((t for t in tickers if t.get('symbol') in active),key=lambda t:float(t.get('turnover24h') or 0),reverse=True)
    if not ranked:raise RuntimeError('Bybit returned no active USDT spot pairs')
    return [t['symbol'] for t in ranked[:limit]]

def bybit_klines(symbol):
    # Bybit returns newest-first; normalize to Binance-style oldest-first rows.
    raw=bybit('/kline',{'category':'spot','symbol':symbol,'interval':'60','limit':85}).get('list',[])
    if not raw:raise RuntimeError('No Bybit candles for '+symbol)
    return sorted(raw,key=lambda k:int(k[0]))

def kraken(path, params=None):
    r=SESSION.get(KRAKEN+path,params=params,timeout=18)
    r.raise_for_status()
    data=r.json()
    if data.get('error'):
        raise RuntimeError('Kraken: '+', '.join(data['error']))
    return data.get('result',{})

def kraken_universe(limit=100):
    # Kraken has fewer USDT markets than Binance. Include USD spot pairs too,
    # keeping the REAL quote asset in the label (never mislabel USD as USDT).
    pairs=kraken('/AssetPairs')
    candidates={}
    for key,pair in pairs.items():
        ws=pair.get('wsname','')
        if not ws.endswith(('/USDT','/USD')) or pair.get('status','online')!='online':continue
        base,quote=ws.split('/')
        if base in STABLE or base.endswith(('UP','DOWN','BULL','BEAR')):continue
        if '.d' in key or pair.get('ordermin') is None:continue
        symbol=('BTC' if base=='XBT' else base)+quote
        candidates[key]=(base,symbol,quote)
    if not candidates:raise RuntimeError('Kraken returned no eligible USD/USDT spot pairs')
    volumes={}
    keys=list(candidates)
    for i in range(0,len(keys),40):
        tickers=kraken('/Ticker',{'pair':','.join(keys[i:i+40])})
        for key,t in tickers.items():
            if key not in candidates:continue
            try:volumes[key]=float(t['v'][1])*float(t['p'][1])
            except (KeyError,ValueError,TypeError,IndexError):continue
    # Deduplicate the same underlying asset listed in USD and USDT markets.
    ranked=sorted(volumes,key=lambda key:volumes[key],reverse=True)
    out=[];seen=set()
    for key in ranked:
        base,symbol,quote=candidates[key]
        if base in seen:continue
        seen.add(base);out.append((symbol,key))
        if len(out)>=limit:break
    if not out:raise RuntimeError('Kraken returned no 24h volumes')
    return out

def kraken_klines(pair):
    result=kraken('/OHLC',{'pair':pair,'interval':60})
    rows=next((v for k,v in result.items() if k!='last'),[])
    if not rows:raise RuntimeError('No Kraken candles for '+pair)
    # Normalize to Binance columns: time,open,high,low,close,volume.
    return [[int(k[0])*1000,k[1],k[2],k[3],k[4],k[6]] for k in rows[-85:]]

def coinbase_universe(limit=100):
    r=SESSION.get(COINBASE+'/products',timeout=20,headers={'User-Agent':'CryptoNewsRadar/1.0'})
    r.raise_for_status()
    products=r.json()
    eligible=[]
    for p in products:
        base=p.get('base_currency','');quote=p.get('quote_currency','')
        if quote not in ('USD','USDT') or p.get('status')!='online' or p.get('trading_disabled'):continue
        if base in STABLE or base.endswith(('UP','DOWN','BULL','BEAR')):continue
        eligible.append((base+quote,p['id']))
    if not eligible:raise RuntimeError('Coinbase returned no eligible trading pairs')
    # Coinbase public products endpoint does not supply volume. Prefer USD products
    # and use stable deterministic ordering, without claiming a top-volume ranking.
    eligible.sort(key=lambda item:(not item[1].endswith('-USD'),item[1]))
    seen=set();out=[]
    for symbol,pid in eligible:
        base=symbol.removesuffix('USDT').removesuffix('USD')
        if base in seen:continue
        seen.add(base);out.append((symbol,pid))
        if len(out)>=limit:break
    return out

def coinbase_klines(product_id):
    r=SESSION.get(COINBASE+'/products/'+product_id+'/candles',params={'granularity':3600},timeout=18,
                  headers={'User-Agent':'CryptoNewsRadar/1.0'})
    r.raise_for_status()
    rows=r.json()
    if not isinstance(rows,list) or not rows:raise RuntimeError('No Coinbase candles for '+product_id)
    # Coinbase: time, low, high, open, close, volume.
    return [[int(k[0])*1000,k[3],k[2],k[1],k[4],k[5]] for k in sorted(rows,key=lambda x:x[0])[-85:]]

def select_provider(limit):
    errors=[]
    providers=[('Binance',lambda:[(symbol,symbol) for symbol in universe(limit)]),
               ('Bybit',lambda:[(symbol,symbol) for symbol in bybit_universe(limit)]),
               ('Kraken',lambda:kraken_universe(limit)),
               ('Coinbase',lambda:coinbase_universe(limit))]
    for name,fn in providers:
        try:
            pairs=fn()
            if pairs:return name,pairs
            errors.append(name+': no pairs returned')
        except Exception as exc:
            errors.append(name+': '+str(exc)[:130])
    raise RuntimeError('All public market-data providers unavailable. '+'; '.join(errors))

def atr(bars,n=14):
    tr=[]
    for i in range(1,len(bars)):
        h,l,p=bars[i][2],bars[i][3],bars[i-1][4]
        tr.append(max(h-l,abs(h-p),abs(l-p)))
    return sum(tr[-n:])/n if len(tr)>=n else 0

def setup(symbol,klines,minimum_rr=2.0):
    # Use CLOSED candles only. All indicators computed from actual exchange data.
    b=[(float(k[0]),float(k[1]),float(k[2]),float(k[3]),float(k[4]),float(k[5])) for k in klines[:-1]]
    if len(b)<65:return None
    last=b[-1]; prev=b[-2]; a=atr(b)
    if a<=0:return None
    price=last[4]; volumes=[x[5] for x in b[-22:-2]]
    avgvol=sum(volumes)/len(volumes)
    if avgvol<=0:return None
    prior=b[-22:-2]; resistance=max(x[2] for x in prior); support=min(x[3] for x in prior)
    trend=sum(x[4] for x in b[-50:])/50
    # Conservative setup gate: volume and candle close beyond prior 20-bar range.
    # Retest: previous candle crossed range, current candle touches level and holds.
    candidates=[]
    if last[4]>resistance+0.08*a and last[5]>1.35*avgvol and last[4]>trend:
        candidates.append(('LONG','Breakout',price,min(last[3],resistance-0.8*a),f'Closed above 20-candle resistance {resistance:.8g} with elevated volume'))
    if last[4]<support-0.08*a and last[5]>1.35*avgvol and last[4]<trend:
        candidates.append(('SHORT','Breakdown',price,max(last[2],support+0.8*a),f'Closed below 20-candle support {support:.8g} with elevated volume'))
    # Retest of a breakout/breakdown from the preceding candle, with volume confirmation.
    earlier=b[-23:-3]
    oldhi=max(x[2] for x in earlier); oldlo=min(x[3] for x in earlier)
    if prev[4]>oldhi+0.08*a and last[3]<=oldhi+0.35*a and last[4]>oldhi and last[4]>trend and prev[5]>1.25*avgvol:
        candidates.append(('LONG','Retest',last[4],min(last[3],oldhi-0.7*a),f'Retest of broken resistance near {oldhi:.8g}; price closed back above it'))
    if prev[4]<oldlo-0.08*a and last[2]>=oldlo-0.35*a and last[4]<oldlo and last[4]<trend and prev[5]>1.25*avgvol:
        candidates.append(('SHORT','Retest',last[4],max(last[2],oldlo+0.7*a),f'Retest of broken support near {oldlo:.8g}; price closed back below it'))
    for side,strategy,entry,sl,reason in candidates:
        risk=abs(entry-sl)
        if risk<0.6*a or risk>3.5*a:continue
        if side=='LONG' and not sl<entry:continue
        if side=='SHORT' and not sl>entry:continue
        # Reject stale/extended entry levels. No chasing moves far from entry.
        if abs(price-entry)>0.65*a:continue
        sign=1 if side=='LONG' else -1
        # Fixed R-multiples are illustrative targets, not chart-validated resistance levels.
        tps=[entry+sign*risk*r for r in (1,1.5,minimum_rr)]
        if min(tps)<=0:continue
        return dict(symbol=symbol,side=side,strategy=strategy,timeframe='1h',entry=entry,stop_loss=sl,
                    tp1=tps[0],tp2=tps[1],tp3=tps[2],rr=minimum_rr,last_price=price,reason=reason)
    return None

def fmt(v):
    if v>=1000:return f'{v:,.2f}'
    if v>=1:return f'{v:.4f}'.rstrip('0').rstrip('.')
    return f'{v:.8f}'.rstrip('0').rstrip('.')

def post(s, sequence=0):
    # Reproducible but varied trader-style presentation. One relevant emoji and
    # relevant hashtags on every opportunity; never fabricate chart levels.
    seed=int(hashlib.sha256((s['symbol']+s['side']+str(sequence)).encode()).hexdigest()[:12],16)
    rng=random.Random(seed)
    symbol=s['symbol']; base=symbol.removesuffix('USDT').removesuffix('USD')
    direction='bullish' if s['side']=='LONG' else 'bearish'
    mark=rng.choice(['🎯','📊','👀','⚡','🔎'])
    opener=rng.choice([
        f'{symbol} | {s["side"]} setup on the {s["timeframe"]} chart',
        f'Watching {symbol} for a {direction} {s["strategy"].lower()} setup.',
        f'{symbol}: a {s["strategy"].lower()} worth watching ({s["timeframe"]}).',
        f'A {s["side"]} opportunity is forming on {symbol} ({s["timeframe"]}).',
    ])
    levels=(f'Entry: {fmt(s["entry"])}\n'
            f'TP1: {fmt(s["tp1"])} | TP2: {fmt(s["tp2"])} | TP3: {fmt(s["tp3"])}\n'
            f'SL: {fmt(s["stop_loss"])}')
    note=rng.choice([
        f'Targets are risk-based (1R / 1.5R / {s["rr"]:g}R), not confirmed chart levels. Watch price and invalidation.',
        f'These TPs are calculated from the stop distance, not separate resistance/support zones. Setup remains conditional.',
        f'Risk-based targets only (1R, 1.5R, {s["rr"]:g}R). Not a confirmed entry signal; check the live market first.',
    ])
    tags=[f'#{base}',rng.choice(['#PriceAction','#TradeSetup','#TechnicalAnalysis','#MarketStructure'])]
    if rng.random()<0.55:tags.append('#Breakout' if s['strategy'] in ('Breakout','Breakdown') else '#Retest')
    return opener+' '+mark+'\n\n'+s['reason']+'.\n\n'+levels+'\n\n'+note+'\n\n'+' '.join(tags)

def scan(db_path,limit=100,minimum_rr=2.0,stop=None,progress=None):
    provider,pairs=select_provider(limit)
    total=0; found=0; errors=0; duplicates=0; signals=0
    with sqlite3.connect(db_path) as db:
        reset_row=db.execute("SELECT value FROM runtime_meta WHERE key='opportunity_reset_max_id'").fetchone()
        reset_max_id=int(reset_row[0]) if reset_row else 0
    recently_published=recently_published_coin_bases(db_path)
    for symbol,provider_symbol in pairs:
        if stop is not None and stop.is_set():break
        try:
            klines=(api('/klines',{'symbol':provider_symbol,'interval':'1h','limit':85}) if provider=='Binance' else
                    bybit_klines(provider_symbol) if provider=='Bybit' else
                    kraken_klines(provider_symbol) if provider=='Kraken' else
                    coinbase_klines(provider_symbol))
            s=setup(symbol,klines,minimum_rr)
            if s:
                signals+=1
                # Do not publish the same underlying coin more than once per day.
                with sqlite3.connect(db_path) as db:
                    recent_coin_post=coin_base(symbol) in recently_published
                    existing=db.execute("SELECT 1 FROM opportunity_alerts WHERE symbol=? AND side=? AND strategy=? AND created>? AND id>? LIMIT 1",(symbol,s['side'],s['strategy'],(datetime.now(timezone.utc)-timedelta(hours=8)).isoformat(timespec='seconds'),reset_max_id)).fetchone()
                    if recent_coin_post:
                        duplicates+=1
                        db.execute('INSERT INTO opportunity_activity(created,kind,symbol,detail) VALUES(?,?,?,?)',
                                   (utcnow(),'DUPLICATE',symbol,'same coin published within 24h'))
                    elif existing:
                        duplicates+=1
                        db.execute('INSERT INTO opportunity_activity(created,kind,symbol,detail) VALUES(?,?,?,?)',
                                   (utcnow(),'DUPLICATE',symbol,s['side']+' '+s['strategy']+' — 8h cooldown'))
                    else:
                        ts=utcnow(); expiry=(datetime.now(timezone.utc)+timedelta(hours=2)).isoformat(timespec='seconds')
                        db.execute('''INSERT INTO opportunity_alerts(symbol,side,strategy,timeframe,entry,stop_loss,tp1,tp2,tp3,rr,last_price,reason,created,expires,post_text)
                                      VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                                   (s['symbol'],s['side'],s['strategy'],s['timeframe'],s['entry'],s['stop_loss'],s['tp1'],s['tp2'],s['tp3'],s['rr'],s['last_price'],s['reason'],ts,expiry,post(s, sequence=db.execute("SELECT COUNT(*) FROM opportunity_alerts").fetchone()[0])))
                        found+=1
                        db.execute('INSERT INTO opportunity_activity(created,kind,symbol,detail) VALUES(?,?,?,?)',
                                   (ts,'NEW',symbol,s['side']+' '+s['strategy']))
        except (requests.RequestException,ValueError,KeyError,IndexError,sqlite3.Error):errors+=1
        total+=1
        if progress:progress(total,len(pairs),found,errors)
        if stop is not None and stop.wait(0.08):break
    return {'checked':total,'universe':len(pairs),'new':found,'signals':signals,'duplicates':duplicates,'errors':errors,'provider':provider}
