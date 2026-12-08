"""Render a real OHLC chart for an opportunity, with 50 deterministic visual variants."""
from pathlib import Path
import hashlib, random
from PIL import Image, ImageDraw, ImageFont
import opportunity_scanner as market

W,H=1200,900
PALETTES=[('#141a24','#242e3b','#70e0a5','#ff796f'),('#101827','#243247','#7ce6c1','#fb7888'),('#171b22','#343a48','#9bdf80','#ff826d'),('#121a20','#2a393c','#78d7c8','#ef807c'),('#1a1926','#393449','#a7e89b','#ff8b83'),('#111c26','#2b3d4b','#8bdcb0','#f78a76'),('#1b2029','#3c4650','#b3e59b','#fa7c86'),('#151923','#343c4a','#85e0d1','#f37d7d'),('#1b1b21','#393b43','#8de4a8','#ff9179'),('#101b1d','#2a3c3b','#9bddc0','#ff8a83')]

def candles_for(symbol):
    """Use the first accessible exchange, preserving the true symbol/quote."""
    failures=[]
    for name, universe, fetch in [
        ('Binance',lambda: [(s,s) for s in market.universe(150)],lambda s:market.api('/klines',{'symbol':s,'interval':'1h','limit':85})),
        ('Bybit',lambda:[(s,s) for s in market.bybit_universe(150)],market.bybit_klines),
        ('Kraken',lambda:market.kraken_universe(150),market.kraken_klines),
        ('Coinbase',lambda:market.coinbase_universe(150),market.coinbase_klines)]:
        try:
            found=next((key for label,key in universe() if label==symbol),None)
            if found is None:continue
            raw=fetch(found)
            if len(raw)<30:continue
            return name,[(float(c[0]),float(c[1]),float(c[2]),float(c[3]),float(c[4]),float(c[5])) for c in raw[:-1]]
        except Exception as e:failures.append(f'{name}: {str(e)[:80]}')
    raise RuntimeError('Real chart data unavailable for '+symbol+'; '+'; '.join(failures))

def font(size,bold=False):
    paths=('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
           'C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf')
    for p in paths:
        try:return ImageFont.truetype(p,size)
        except OSError:pass
    return ImageFont.load_default()

def fmt(x):
    return f'{x:,.2f}' if x>=10 else (f'{x:,.4f}' if x>=0.1 else f'{x:,.7f}')

def render(alert, output):
    """Actual OHLC candles; TP levels are projections, not historical achievements."""
    provider,bars=candles_for(alert['symbol'])
    digest=int(hashlib.sha256(str(alert['id']).encode()).hexdigest()[:10],16)
    variant=digest%50; rng=random.Random(digest)
    bg,grid,up,down=PALETTES[variant%10]
    if variant//10%2:up,down='#a2df91','#ff887a'
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im,'RGBA')
    white=(237,241,246,255); muted=(166,181,197,255)
    d.text((76,49),alert['symbol']+'  ·  '+alert['side'],font=font(49,True),fill=white)
    d.text((78,112),f"REAL 1H CANDLES  |  {alert['strategy'].upper()}  |  {provider}",font=font(23),fill=muted)
    left,right,top,bottom=80,985,195,718
    levels=[('ENTRY',float(alert['entry']),'#f3d67a'),('TP1',float(alert['tp1']),up),('TP2',float(alert['tp2']),up),('TP3',float(alert['tp3']),up),('SL',float(alert['stop_loss']),down)]
    bars=bars[-68:]
    lo=min([x[3] for x in bars]+[v for _,v,_ in levels]);hi=max([x[2] for x in bars]+[v for _,v,_ in levels]);margin=max((hi-lo)*0.09,hi*0.001)
    lo-=margin;hi+=margin
    y=lambda p: bottom-(p-lo)/(hi-lo)*(bottom-top)
    for i in range(6):
        yy=top+(bottom-top)*i/5
        d.line((left,yy,right,yy),fill=grid,width=1)
        d.text((1001,yy-12),fmt(hi-(hi-lo)*i/5),font=font(18),fill=muted)
    # Draw historic candles only. No synthetic future prices.
    step=(right-left)/len(bars); body=max(3,int(step*.58))
    for i,bar in enumerate(bars):
        _,o,h,l,c,_=bar;x=left+step*(i+.5);col=up if c>=o else down
        d.line((x,y(h),x,y(l)),fill=col,width=2)
        a,b=sorted([y(o),y(c)]);d.rectangle((x-body/2,a,x+body/2,max(b,a+2)),fill=col)
    # Levels are explicitly hypothetical, shown as guides rather than achieved targets.
    for label,val,col in levels:
        yy=y(val)
        d.line((left,yy,right,yy),fill=col,width=3)
        text=f'{label}  {fmt(val)}';tw=d.textbbox((0,0),text,font=font(19,True))[2]
        d.rounded_rectangle((right-tw-22,yy-29,right+6,yy-3),radius=6,fill=(18,23,31,235))
        d.text((right-tw-11,yy-27),text,font=font(19,True),fill=col)
    d.line((left,bottom,right,bottom),fill=grid,width=2)
    d.text((76,770),'TARGETS = RISK/REWARD PROJECTIONS  ·  NOT CONFIRMED PRICE LEVELS',font=font(19,True),fill=muted)
    d.text((76,813),'Chart: historical closed candles only  |  Verify live price before trading',font=font(18),fill=muted)
    Path(output).parent.mkdir(parents=True,exist_ok=True)
    im.save(output,format='PNG',optimize=True)
    return variant,provider
