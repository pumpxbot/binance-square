"""Observed-price paper-trade tracking; never claims real executions or fills."""
from datetime import datetime, timezone
import requests

S=requests.Session()
def price(symbol):
    """Public last traded prices; use the exact quote, no synthetic conversions."""
    base = symbol[:-4] if symbol.endswith('USDT') else symbol[:-3] if symbol.endswith('USD') else ''
    quote = symbol[len(base):]
    if not base: raise ValueError('Unknown quote for '+symbol)
    attempts=[]
    # Try Coinbase first: often accessible from Railway when Binance/Bybit are not.
    for pair in ([f'{base}-{quote}'] + ([f'{base}-USD'] if quote=='USDT' else [])):
        if pair.split('-')[1]!=quote: continue  # NEVER silently change quote currency
        try:
            r=S.get('https://api.exchange.coinbase.com/products/'+pair+'/ticker',timeout=9,headers={'User-Agent':'CryptoNewsRadar/1.0'})
            r.raise_for_status(); v=float(r.json()['price'])
            if v>0:return v,'Coinbase',datetime.now(timezone.utc).isoformat(timespec='seconds')
        except Exception as exc:attempts.append('Coinbase '+str(exc)[:70])
    try:
        r=S.get('https://api.kraken.com/0/public/Ticker',params={'pair':base+quote},timeout=9)
        r.raise_for_status();data=r.json()
        if data.get('error'):raise RuntimeError(str(data['error']))
        result=next(iter(data['result'].values()));v=float(result['c'][0])
        if v>0:return v,'Kraken',datetime.now(timezone.utc).isoformat(timespec='seconds')
    except Exception as exc:attempts.append('Kraken '+str(exc)[:70])
    try:
        r=S.get('https://api.binance.com/api/v3/ticker/price',params={'symbol':symbol},timeout=7)
        r.raise_for_status();v=float(r.json()['price'])
        if v>0:return v,'Binance',datetime.now(timezone.utc).isoformat(timespec='seconds')
    except Exception as exc:attempts.append('Binance '+str(exc)[:70])
    try:
        r=S.get('https://api.bybit.com/v5/market/tickers',params={'category':'spot','symbol':symbol},timeout=7)
        r.raise_for_status(); data=r.json();v=float(data['result']['list'][0]['lastPrice'])
        if v>0:return v,'Bybit',datetime.now(timezone.utc).isoformat(timespec='seconds')
    except Exception as exc:attempts.append('Bybit '+str(exc)[:70])
    raise RuntimeError('No live quote for '+symbol+': '+'; '.join(attempts))

def milestone(trade,price_now):
    """Cumulative highest crossed TP; stop is terminal. Uses observed snapshots, not OHLC guesses."""
    side=trade['side']; entry=float(trade['entry']);sl=float(trade['stop_loss'])
    targets=[float(trade['tp1']),float(trade['tp2']),float(trade['tp3'])]
    if (side=='LONG' and price_now<=sl) or (side=='SHORT' and price_now>=sl):return 'SL',-1
    rank=sum(price_now>=tp if side=='LONG' else price_now<=tp for tp in targets)
    return ('TP'+str(rank),rank) if rank else ('',0)

def post(trade, milestone_name, observed, provider):
    entry=float(trade['entry']);side=trade['side'];symbol=trade['symbol']
    change=(observed/entry-1)*100*(1 if side=='LONG' else -1)
    if milestone_name=='SL':
        title=f'${symbol} {side} — Stop Loss reached 🛑'
    else:
        rank=int(milestone_name[-1]); title=f'${symbol} {side} — '+(' + '.join('TP'+str(i) for i in range(1,rank+1)))+' reached! ✅'
    return (f'{title}\n\nObserved market price: {observed:.8g}\nOriginal entry: {entry:.8g}\n'
            f'Price move since entry: {change:+.2f}%\n'
            f'Paper trade update based on observed {provider} market data — not an executed trade or realized profit.\n\n'
            f'#{symbol[:-4] if symbol.endswith("USDT") else symbol[:-3]} #Crypto #TradeUpdate')
