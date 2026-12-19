"""Literal reusable functions from executed research source; no inference adapter."""
import re
import collections
from sklearn.metrics import accuracy_score, f1_score, recall_score, roc_auc_score, average_precision_score, confusion_matrix

def norm(s): return re.sub(r'\W+',' ',s.lower()).strip()

def parse(s):
    if '|' in s:
        ms=[re.fullmatch(r'\s*([^:]+):\s*(.+)',t.strip(),re.S) for t in s.split('|')]
        if not all(ms): raise ValueError('pipe format')
        pairs=[(m[1].strip(),m[2].strip()) for m in ms]
    else:
        first=re.match(r'\s*([A-Za-z][\w ]{0,25}):',s)
        if not first: raise ValueError('first speaker')
        x=first[1]
        others=[v for v in re.findall(r'(?<!\w)([A-Z][a-zA-Z0-9]*(?: [AB])?):\s*',s) if v!=x]
        if not others: raise ValueError('second speaker')
        y=collections.Counter(others).most_common(1)[0][0]
        ms=list(re.finditer(r'(?<!\w)('+re.escape(x)+'|'+re.escape(y)+r'):\s*',s))
        pairs=[(m[1],s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip()) for i,m in enumerate(ms)]
    aliases={'Person A':'A','UserA':'A','Person B':'B','UserB':'B'}
    pairs=[(aliases.get(k,k),v) for k,v in pairs]
    names=list(dict.fromkeys(k for k,v in pairs))
    if len(names)!=2 or any(not v for k,v in pairs): raise ValueError('speaker count')
    return [('A' if k==names[0] else 'B',v) for k,v in pairs]

def metrics(y,p):
    pred=(p>=.5).astype(int)
    return dict(accuracy=accuracy_score(y,pred),macro_f1=f1_score(y,pred,average='macro'),scam_recall=recall_score(y,pred),roc_auc=roc_auc_score(y,p),average_precision=average_precision_score(y,p),confusion=confusion_matrix(y,pred,labels=[0,1]).tolist())
