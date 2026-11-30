#!/usr/bin/env python3
"""Build the readable Markdown table from a campaign crawl JSON.

Usage: python3 scripts/build_campaign_table.py [crawl.json] [out.md]
Defaults to data/campaign-d62f4efa.json and data/campaign-d62f4efa.md.
Armour is derived from wargear text only; Munda's save field is always null.
"""
import json
import sys
from collections import OrderedDict
IN = sys.argv[1] if len(sys.argv) > 1 else 'data/campaign-d62f4efa.json'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'data/campaign-d62f4efa.md'
d = json.load(open(IN))
gangs = OrderedDict((g['id'], g) for g in d['gangs'])
by = {gid: [] for gid in gangs}
for f in d['fighters']:
    by[f['gang']['id']].append(f)

def wep(w):
    out = []
    for g in w:
        for p in g['profiles']:
            if not p['name'] or p['name'].startswith('-') and not p['range_short']:
                pass
            bits = []
            if p['range_short'] or p['range_long']:
                bits.append(f"R {p['range_short'] or '-'}/{p['range_long'] or '-'}")
            if p['acc_short'] or p['acc_long']:
                bits.append(f"Acc {p['acc_short'] or '-'}/{p['acc_long'] or '-'}")
            bits.append(f"S {p['strength'] or '-'}")
            bits.append(f"AP {p['ap'] or '-'}")
            bits.append(f"D {p['damage'] or '-'}")
            if p['ammo'] and p['ammo'] != '-':
                bits.append(f"Ammo {p['ammo']}")
            if p['traits']:
                bits.append(p['traits'])
            out.append(f"{p['name']} ({', '.join(bits)})")
    return '; '.join(out) or '-'

def armour(wargear):
    hits = []
    for w in wargear:
        l = w.lower()
        if 'mesh' in l: hits.append(f"{w} → 5+ (rule; wargear text says 4+)")
        elif 'carapace armour (heavy)' in l: hits.append(f"{w} → 3+")
        elif 'flak' in l: hits.append(f"{w} → 6+ (check)")
    return '; '.join(hits) or '-'

def mdcell(s):
    return str(s).replace('|', '/').replace('\n', ' ')

L = []
L.append("# Campaign reference: d62f4efa-08f9-4ca0-a596-226919f47325")
L.append("")
L.append(f"Source: campaign crawl, `crawled_at` {d['crawled_at']}. Generated from the crawl JSON by scripts/build_campaign_table.py. Regenerate when a new crawl is uploaded.")
L.append("")
L.append("Armour column is derived from wargear text only. Verify against the rules before relying on it. Munda's save field is null in every record.")
L.append("")
L.append("| Gang | Owner | Type | Fighters |")
L.append("|---|---|---|---|")
for g in gangs.values():
    L.append(f"| {mdcell(g['name'])} | {mdcell(g['owner'])} | {mdcell(g['type'])} | {len(by[g['id']])} |")
L.append("")
for gid, g in gangs.items():
    L.append(f"## {g['name']} ({g['type']}, owner {g['owner']})")
    L.append("")
    L.append("Gang ID: `" + gid + "`")
    L.append("")
    L.append("| Fighter | Type | Status | Cost | XP / Kills | M | WS | BS | S | T | W | I | A | Ld | Cl | Wil | Int |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for f in by[gid]:
        s = f['stats']
        L.append("| " + " | ".join(mdcell(x) for x in [
            f['name'], f['type'], f['status'], f['cost'], f"{f['xp']} / {f['kills']}",
            s['movement'], s['weapon_skill'], s['ballistic_skill'], s['strength'], s['toughness'],
            s['wounds'], s['initiative'], s['attacks'], s['leadership'], s['cool'], s['willpower'], s['intelligence']]) + " |")
    L.append("")
    L.append("| Fighter | Wargear | Armour (derived) | Weapons | Skills | Special rules | Advancements | Injuries |")
    L.append("|---|---|---|---|---|---|---|---|")
    for f in by[gid]:
        L.append("| " + " | ".join(mdcell(x) for x in [
            f['name'],
            ', '.join(f['wargear']) or '-',
            armour(f['wargear']),
            wep(f['weapons']),
            ', '.join(f['skills']) or '-',
            ', '.join(f['special_rules']) or '-',
            ', '.join(f['advancements']) or '-',
            ', '.join(f['injuries']) or '-']) + " |")
    L.append("")
open(OUT, 'w').write('\n'.join(L) + '\n')
print('ok', len(L), 'lines')
