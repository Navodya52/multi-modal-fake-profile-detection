"""Frozen conversation parser and 21 behavioral features (T08E/T09A).

No sample data, paths, review IDs or dataset-freeze mutations are included.
"""
import collections
import re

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

LEXICON = {'romantic': '\\b(love|darling|sweetheart|miss you)\\b', 'financial': '\\b(money|payment|bank|transfer|cash|loan|funds|fee)\\b', 'investment': '\\b(invest|investment|crypto|bitcoin|profit|trading)\\b', 'off_platform': '\\b(whatsapp|telegram|signal|wechat)\\b', 'urgency': '\\b(urgent|immediately|asap|right now|emergency)\\b', 'trust': '\\b(trust|honest|believe|promise)\\b', 'verification': '\\b(verify|verification|video call|identity)\\b'}

def behavioral_features(text):
    """Original per-record features, preserving lexicons, regexes and ordering."""
    pairs = parse(text)
    msgs = [value for _, value in pairs]
    s = ' '.join(msgs)
    f = {'message_count': len(msgs),
         'avg_message_length_chars': sum(map(len, msgs)) / len(msgs),
         'word_count': len(re.findall(r'\b\w+\b', s)),
         'character_count': len(s), 'question_count': s.count('?'),
         'exclamation_count': s.count('!'),
         'url_count': len(re.findall(r'https?://|www\.', s, re.I))}
    for key, pattern in LEXICON.items():
        f[key + '_count'] = len(re.findall(pattern, s, re.I))
        f['has_' + key] = int(f[key + '_count'] > 0)
    return f
