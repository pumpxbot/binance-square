"""Premium branded image renderer; market candles are fetched by opportunity_image.
All price levels are projections until actually observed by paper tracker.
"""
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw
import random
import opportunity_image as charts

W=H=1200

def resolve_chart_style(style,avoid=None):
    """Resolve chart design; random mode avoids repeating the previous design."""
    if style=='random':
        choices=[design for design in range(1,6) if design != avoid]
        if not choices:
            choices=list(range(1,6))
        return random.SystemRandom().choice(choices)
    if isinstance(style,bool):
        raise ValueError('Chart style must be between 1 and 5, or random')
    try:
        resolved=int(style)
    except (TypeError,ValueError) as exc:
        raise ValueError('Chart style must be between 1 and 5, or random') from exc
    if resolved not in range(1,6):
        raise ValueError('Chart style must be between 1 and 5, or random')
    return resolved

def f(sz,bold=False):return charts.font(sz,bold)
def txt(d,xy,s,size,color='#ffffff',bold=False):d.text(xy,str(s),font=f(size,bold),fill=color)
def fmt(x):return charts.fmt(float(x))
def line(d,coords,color,width=2):d.line(coords,fill=color,width=width)

def branded_chart(alert,output,milestone=None,observed=None,style=1):
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    style=resolve_chart_style(style)
    # Never generate synthetic candles: failures prevent misleading charts.
    provider,bars=charts.candles_for(alert['symbol'])
    bars=bars[-48:]
    short=str(alert['side']).upper()=='SHORT'
    themes=[
        ((5,15,21),(10,32,36),(30,214,138)),
        ((12,18,29),(25,33,48),(76,166,255)),
        ((7,20,20),(16,39,35),(54,211,150)),
        ((16,16,29),(31,28,48),(181,119,255)),
        ((11,19,25),(25,34,42),(79,205,185)),
    ]
    top_colour,bottom_colour,accent=themes[style-1]
    bg=Image.new('RGB',(W,H))
    background=ImageDraw.Draw(bg)
    for y in range(H):
        t=y/(H-1)
        colour=tuple(round(top_colour[i]*(1-t)+bottom_colour[i]*t) for i in range(3))
        background.line((0,y,W,y),fill=colour)
    d=ImageDraw.Draw(bg,'RGBA')

    symbol=str(alert['symbol']).upper()
    ticker=symbol.split('/')[0].split('-')[0].strip()
    if ticker==symbol:
        for quote in ('USDT','USDC','BUSD','USD'):
            if ticker.endswith(quote) and len(ticker)>len(quote):
                ticker=ticker[:-len(quote)]
                break
    title_size=84 if len(ticker)<=7 else 64
    txt(d,(72,54),ticker,title_size,'#ffffff',True)
    txt(d,(76,158),symbol+'  ·  '+str(alert['side']).upper()+'  ·  1H',27,'#d0dce2',True)

    if style==4:
        panel=(70,265,300,950)
        d.rounded_rectangle(panel,radius=22,fill=(5,15,24,205),outline=(*accent,150),width=2)
        sidebar=[
            ('PAIR',symbol),
            ('TIMEFRAME','1 HOUR'),
            ('DIRECTION','SHORT' if short else 'LONG'),
            ('DATA',provider.upper()),
        ]
        for i,(label,value) in enumerate(sidebar):
            y=300+i*142
            txt(d,(92,y),label,16,'#8fa6b0',True)
            txt(d,(92,y+37),value,21,'#ffffff',True)
        left,right,chart_top,chart_bottom=330,885,310,885
        tag_left,tag_right=900,1168
    else:
        left,right,chart_top,chart_bottom=92,920,310,870
        tag_left,tag_right=936,1168

    levels=[
        ('ENTRY',float(alert['entry']),'#f2cd63'),
        ('TP1',float(alert['tp1']),'#42e29b'),
        ('TP2',float(alert['tp2']),'#42e29b'),
        ('TP3',float(alert['tp3']),'#42e29b'),
        ('STOP',float(alert['stop_loss']),'#ff6975'),
    ]
    if style==1:
        d.rounded_rectangle((70,270,1130,970),radius=25,fill=(5,17,25,220),
                            outline=(*accent,220),width=2)
        chart_top+=22;chart_bottom-=20
    elif style==2:
        line(d,(70,272,1130,272),(*accent,160),2)
        line(d,(70,970,1130,970),(*accent,160),2)
    elif style==3:
        line(d,(70,272,1130,272),(*accent,160),2)
        line(d,(70,970,1130,970),(*accent,160),2)
    elif style==5:
        chart_bottom=758
        line(d,(70,792,1130,792),(*accent,150),2)

    lows=[float(bar[3]) for bar in bars]+[value for _,value,_ in levels]
    highs=[float(bar[2]) for bar in bars]+[value for _,value,_ in levels]
    low,high=min(lows),max(highs)
    margin=max((high-low)*.08,high*.001)
    low-=margin;high+=margin
    y_for=lambda price: chart_bottom-(price-low)/(high-low)*(chart_bottom-chart_top)

    if style==3:
        entry_y=y_for(float(alert['entry']))
        target_y=y_for(float(alert['tp3']))
        stop_y=y_for(float(alert['stop_loss']))
        d.rectangle((left,min(entry_y,target_y),right,max(entry_y,target_y)),
                    fill=(35,190,126,35))
        d.rectangle((left,min(entry_y,stop_y),right,max(entry_y,stop_y)),
                    fill=(235,84,93,30))
    grid_count=6 if style in (2,5) else 5
    for i in range(grid_count):
        y=chart_top+(chart_bottom-chart_top)*i/(grid_count-1)
        line(d,(left,y,right,y),(77,105,117,105),1)
        price=high-(high-low)*i/(grid_count-1)
        label=fmt(price)
        txt(d,(left+7,y-23),label,17,'#b7c8ce')

    step=(right-left)/len(bars);body=max(5,int(step*.56))
    for i,bar in enumerate(bars):
        _,opening,candle_high,candle_low,close,volume=bar
        x=left+(i+.5)*step
        colour='#35d6a0' if close>=opening else '#ed6875'
        line(d,(x,y_for(candle_high),x,y_for(candle_low)),colour,2)
        y_open,y_close=sorted((y_for(opening),y_for(close)))
        d.rectangle((x-body/2,y_open,x+body/2,max(y_open+3,y_close)),fill=colour)

    min_gap=52
    placed=[]
    ordered=sorted(((y_for(value),name,value,colour) for name,value,colour in levels),
                   key=lambda item:item[0])
    for actual_y,name,value,colour in ordered:
        label_y=max(chart_top+15,min(actual_y,chart_bottom-15))
        if placed:
            label_y=max(label_y,placed[-1][0]+min_gap)
        placed.append((label_y,actual_y,name,value,colour))
    overflow=placed[-1][0]-(chart_bottom-15)
    if overflow>0:
        placed=[(label_y-overflow,actual_y,name,value,colour)
                for label_y,actual_y,name,value,colour in placed]
    for label_y,actual_y,name,value,colour in placed:
        line(d,(left,actual_y,right,actual_y),colour,5 if name in ('ENTRY','STOP') else 4)
        line(d,(right,actual_y,tag_left,label_y),colour,2)
        text=f'{name}  {fmt(value)}'
        d.rounded_rectangle((tag_left,label_y-25,tag_right,label_y+25),radius=9,
                            fill=(5,15,22,248),outline=(*ImageColor.getrgb(colour),245),width=3)
        size=24
        while d.textbbox((0,0),text,font=f(size,True))[2]>tag_right-tag_left-24 and size>18:
            size-=1
        txt(d,(tag_left+12,label_y-size//2-2),text,size,colour,True)

    if style==5:
        volume_top,volume_bottom=815,930
        max_volume=max(float(bar[5]) for bar in bars) or 1
        for i,bar in enumerate(bars):
            opening,close,volume=float(bar[1]),float(bar[4]),float(bar[5])
            x=left+(i+.5)*step
            height=max(3,round(volume/max_volume*(volume_bottom-volume_top)))
            colour=(53,214,160,185) if close>=opening else (237,104,117,185)
            d.rectangle((x-body/2,volume_bottom-height,x+body/2,volume_bottom),fill=colour)
        txt(d,(left,936),'VOLUME',14,'#91a9ad',True)
    else:
        txt(d,(left,chart_bottom+24),'OLDER',14,'#91a9ad')
        txt(d,(right-140,chart_bottom+24),'LATEST CLOSED',14,'#91a9ad')

    if milestone:
        title='STOP LOSS REACHED' if milestone=='SL' else str(milestone).upper()+' REACHED'
        title_colour='#ff7474' if milestone=='SL' else '#53ff9b'
        txt(d,(76,1010),title,25,title_colour,True)
        if observed is not None:
            txt(d,(76,1052),'Observed price: '+fmt(float(observed)),20,'#ffffff',True)
        txt(d,(76,1102),'PAPER TRADE  ·  SIMULATED  ·  NOT REALIZED PROFIT',
            16,'#ffdb92',True)
    else:
        txt(d,(76,1065),'Historical closed 1H candles  ·  TP levels are projections, not confirmed prices',
            17,'#c7ddd9')
        txt(d,(76,1110),'Verify live price before trading.',16,'#91a9ad')
    bg.save(output,'PNG',optimize=True)
    return style,provider
