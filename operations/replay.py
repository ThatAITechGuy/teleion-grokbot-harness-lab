"""Offline scheduler comparison. Inputs and outcomes are synthetic and deterministic."""
from dataclasses import dataclass
from pathlib import Path
from collections import Counter
import json

@dataclass(frozen=True)
class Event:
    minute:int
    account:str
    job:str
    outcome:str
    receipt:bool=False

def replay(events,variant):
    if variant not in ('independent','global','scoped'):
        raise ValueError('unknown policy')
    pause=set();delay={};delivered=set();trace=[];totals=Counter()
    prior=-1
    for e in events:
        if e.minute < prior:raise ValueError('out-of-order event')
        if not isinstance(e.minute,int) or e.minute<0 or not e.account or not e.job:
            raise ValueError('invalid scheduled event')
        if type(e.receipt) is not bool or (e.receipt and e.outcome!='reported_complete'):
            raise ValueError('invalid delivery evidence')
        prior=e.minute
        key=(e.account,e.job)
        scope=e.account if variant=='scoped' else '*'
        if e.outcome=='capacity_confirmed':
            pause.discard(scope);action='resume'
        elif e.outcome=='unverified_notice':
            action='ignore_notice'
        elif e.outcome not in {'payer_empty','rate_limit','interrupt','reported_complete'}:
            raise ValueError('unknown outcome')
        elif variant!='independent' and key in delivered:
            action='suppressed_duplicate'
        elif variant!='independent' and (scope in pause or e.minute<delay.get(key,-1)):
            action='defer'
            if e.receipt:totals['missed_ready']+=1
        else:
            totals['attempts']+=1;action=e.outcome
            if e.outcome=='payer_empty':
                totals['payer_denials']+=1
                if variant!='independent':pause.add(scope)
            elif e.outcome=='rate_limit':
                delay[key]=e.minute+3
            elif e.outcome=='interrupt':
                delay[key]=e.minute+1
            elif not e.receipt:
                totals['incomplete_reports']+=1;action='no_receipt'
            elif key in delivered:
                totals['duplicate_delivery']+=1;action='duplicate_delivery'
            else:
                delivered.add(key);action='delivered'
        trace.append(dict(minute=e.minute,scope=e.account,job=e.job,decision=action))
    return dict(policy=variant,unique_deliveries=len(delivered),**{k:totals[k] for k in ['attempts','payer_denials','missed_ready','duplicate_delivery','incomplete_reports']},trace=trace)

def fixture():
    return [Event(*r) for r in json.loads(Path(__file__).with_name('events.json').read_text())]

if __name__=='__main__':
    for policy in ['independent','global','scoped']:
        print(json.dumps(replay(fixture(),policy),separators=(',',':')))
