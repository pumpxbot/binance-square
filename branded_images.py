"""Premium branded image renderer; market candles are fetched by opportunity_image.
All price levels are projections until actually observed by paper tracker.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import hashlib
import opportunity_image as charts

W=H=1200

def f(sz,bold=False):return charts.font(sz,bold)
def txt(d,xy,s,size,color='#ffffff',bold=False):d.text(xy,str(s),font=f(size,bold),fill=color)
def fmt(x):return charts.fmt(float(x))
def line(d,coords,color,width=2):d.line(coords,fill=color,width=width)

def branded_chart(alert,output,milestone=None,observed=None):
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    # Never generate synthetic candles: failures prevent misleading charts.
    provider,bars=charts.candles_for(alert['symbol'])
    bars=bars[-36:]
    side=str(alert['side']).upper();short=side=='SHORT';good='#ff655f' if short else '#3cff8e'
    latest=bars[-1]
    signature='|'.join(map(str,(alert.get('id',alert['symbol']),milestone or 'setup',observed or '',
                                provider,int(latest[0]),latest[4],latest[5])))
    digest=int(hashlib.sha256(signature.encode()).hexdigest()[:8],16)
    themes=[
        ((5,15,21),(10,32,36),(30,214,138)),
        ((7,14,26),(15,29,48),(70,166,255)),
        ((13,10,23),(34,19,41),(192,112,255)),
        ((5,17,23),(13,38,38),(48,218,191)),
    ]
    variant=digest%50
    top,bottom,accent=themes[digest%len(themes)]
    bg=Image.new('RGB',(W,H))
    d=ImageDraw.Draw(bg)
    for y in range(H):
        t=y/(H-1)
        color=tuple(round(top[i]*(1-t)+bottom[i]*t) for i in range(3))
        d.line((0,y,W,y),fill=color)
    glow=Image.new('RGBA',(W,H));g=ImageDraw.Draw(glow)
    glow_boxes=[
        ((-280,-240,730,750),(760,610,1540,1390)),
        ((620,-380,1500,510),(-300,700,460,1450)),
        ((-400,360,520,1310),(720,-360,1550,480)),
        ((-250,-320,570,480),(610,650,1490,1470)),
    ]
    first,second=glow_boxes[(digest>>3)%len(glow_boxes)]
    g.ellipse(first,fill=(*accent,42))
    g.ellipse(second,fill=(*accent,25))
    glow=glow.filter(ImageFilter.GaussianBlur(125))
    bg=Image.alpha_composite(bg.convert('RGBA'),glow)

    d=ImageDraw.Draw(bg,'RGBA')

    symbol=str(alert['symbol']).upper()
    ticker=symbol.split('/')[0].split('-')[0].strip()
    if ticker==symbol:
        for quote in ('USDT','USDC','BUSD','USD'):
            if ticker.endswith(quote) and len(ticker)>len(quote):
                ticker=ticker[:-len(quote)]
                break
    ticker_font=110 if len(ticker)<=6 else 82
    tag='MARKET SIGNAL  ·  1H' if not milestone else 'TRADE UPDATE  ·  '+str(milestone).upper()+' REACHED'
    tag_fill=(120,12,20,225) if short else (18,78,47,225)
    tag_edge=(255,85,85,255) if short else (*accent,255)
    tag_font=f(25,True);tag_width=d.textbbox((0,0),tag,font=tag_font)[2]
    d.rounded_rectangle((72,58,126+tag_width+26,126),radius=24,fill=tag_fill,outline=tag_edge,width=2)
    d.ellipse((96,87,108,99),fill=(255,115,115,255) if short else (*accent,255))
    d.text((126,76),tag,font=tag_font,fill='#ffffff')
    txt(d,(76,190),ticker,ticker_font,'#ffffff',True)
    ticker_width=d.textbbox((0,0),ticker,font=f(ticker_font,True))[2]
    arrow_x=84+ticker_width+16
    arrow_color=good
    if short:
        line(d,(arrow_x,209,arrow_x+42,251),arrow_color,8)
        line(d,(arrow_x+17,251,arrow_x+42,251),arrow_color,8)
        line(d,(arrow_x+42,226,arrow_x+42,251),arrow_color,8)
    else:
        line(d,(arrow_x,251,arrow_x+42,209),arrow_color,8)
        line(d,(arrow_x+17,209,arrow_x+42,209),arrow_color,8)
        line(d,(arrow_x+42,209,arrow_x+42,234),arrow_color,8)
    txt(d,(80,315),symbol+'  ·  '+side,27,'#a8bec1')

    box=(70,380,1130,815)
    d.rounded_rectangle(box,radius=26,fill=(5,19,26,246),outline=(*accent,220),width=2)
    txt(d,(98,403),'HISTORICAL PRICE  ·  REAL 1H CANDLES  ·  '+provider,17,'#91a9ad',True)
    left,right,top,bottom=108,1010,455,680
    lo=min(bar[3] for bar in bars);hi=max(bar[2] for bar in bars)
    margin=max((hi-lo)*.08,hi*.001);lo-=margin;hi+=margin
    y_for=lambda price: bottom-(price-lo)/(hi-lo)*(bottom-top)
    last_close=float(bars[-1][4]);last_y=y_for(last_close)
    for i in range(3):
        y=top+(bottom-top)*i/2
        line(d,(left,y,right,y),(61,91,102,100),1)
        if abs(y-last_y)>20:
            txt(d,(1024,y-11),fmt(hi-(hi-lo)*i/2),14,'#91a9ad')
    step=(right-left)/len(bars);body=max(4,int(step*.42))
    volume_top,volume_bottom=726,756
    max_volume=max(float(bar[5]) for bar in bars) or 1
    for i,bar in enumerate(bars):
        _,opening,high,low,close,volume=bar
        x=left+(i+.5)*step;colour='#4bd3a5' if close>=opening else '#e17883'
        line(d,(x,y_for(high),x,y_for(low)),colour,1)
        y_open,y_close=sorted((y_for(opening),y_for(close)))
        d.rectangle((x-body/2,y_open,x+body/2,max(y_open+2,y_close)),fill=colour)
        volume_height=max(2,round(float(volume)/max_volume*(volume_bottom-volume_top)))
        volume_colour=(75,211,165,105) if close>=opening else (225,120,131,105)
        d.rectangle((x-body/2,volume_bottom-volume_height,x+body/2,volume_bottom),
                    fill=volume_colour)
    separator_y=698
    line(d,(left,separator_y,right,separator_y),(61,91,102,75),1)
    txt(d,(left,703),'VOLUME',12,'#789296')
    txt(d,(left,772),'OLDER',12,'#789296')
    txt(d,(right-120,772),'LATEST CLOSED',12,'#789296')
    dash_x=left
    while dash_x<right:
        line(d,(dash_x,last_y,min(dash_x+8,right),last_y),(*accent,150),1)
        dash_x+=14
    close_label=fmt(last_close);close_font=f(13,True)
    close_width=d.textbbox((0,0),close_label,font=close_font)[2]
    d.rounded_rectangle((1017,last_y-13,1122,last_y+13),radius=6,
                        fill=(7,21,28,255),outline=(*accent,180),width=1)
    d.text((1120-close_width,last_y-10),close_label,font=close_font,fill=(*accent,255))

    levels=[
        ('ENTRY',float(alert['entry']),'#f7e4a0',(57,49,32,220)),
        ('TP1',float(alert['tp1']),good,(15,55,43,225)),
        ('TP2',float(alert['tp2']),good,(15,55,43,225)),
        ('TP3',float(alert['tp3']),good,(15,55,43,225)),
        ('STOP',float(alert['stop_loss']),'#ff7474',(65,32,37,225)),
    ]
    row_left,row_right,gap,row_top=70,1130,12,838
    cell_width=(row_right-row_left-gap*(len(levels)-1))/len(levels)
    for i,(name,value,colour,fill) in enumerate(levels):
        x=row_left+i*(cell_width+gap)
        d.rounded_rectangle((x,row_top,x+cell_width,row_top+116),radius=16,fill=fill,
                            outline=(*accent,90),width=1)
        txt(d,(x+14,row_top+16),name,15,colour,True)
        value_text=fmt(value)
        value_size=21 if len(value_text)<10 else 17
        txt(d,(x+14,row_top+49),value_text,value_size,'#ffffff',True)

    if milestone:
        title='STOP LOSS REACHED' if milestone=='SL' else str(milestone).upper()+' REACHED'
        title_colour='#ff7474' if milestone=='SL' else '#53ff9b'
        txt(d,(76,994),title,27,title_colour,True)
        if observed is not None:
            entry=float(alert['entry'])
            move=(float(observed)/entry-1)*100*(-1 if short else 1)
            txt(d,(76,1041),'Observed: '+fmt(observed)+'  ·  Move: '+f'{move:+.2f}%',
                21,'#ffffff',True)
        txt(d,(76,1092),'PAPER TRADE  ·  SIMULATED  ·  NOT REALIZED PROFIT',
            16,'#ffdb92',True)
    else:
        txt(d,(76,1100),'TARGETS ARE PROJECTIONS  ·  NOT CONFIRMED PRICE LEVELS',
            18,'#d5f5e5',True)
        txt(d,(76,1144),'Historical closed candles  ·  Verify live price before trading',
            17,'#a8bec1')
    bg.convert('RGB').save(output,'PNG',optimize=True)
    return variant,provider
