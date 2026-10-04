#!/usr/bin/env python3
"""Does the splitter's `holds_both_phases` hint match the phases census1 READERS marked?

A round is two-phase in truth when its extracted calls carry both `phase: wheel` and
`phase: speed_up`. Every census1 result is the oracle; `mark_mixed_phases` is re-run on a
fresh copy of each structure round, so this measures the CURRENT detector, not the one the
task files were exported with. Prints caught / wrongly flagged / missed over rounds read.

    python3 math/check.py phase-flag
"""
import json,glob,re,sys,copy,importlib
import pathlib; BASE=pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0,str(BASE))
import recap_parse as rp


def main():
    d=str(BASE)+'/data/local/extraction/census1/'
    st={}
    for line in open(BASE/'data/local/andynwof/structure.ndjson'):
        x=json.loads(line); st[str(x['id'])]=x
    tp=fp=fn=tn=0; fps=[]
    for p in glob.glob(d+'results/*_task_*.json'):
        ep=re.search(r'_task_(\d+)',p).group(1)
        r=json.load(open(p)); sr={x['label']:x for x in st[ep]['rounds']}
        for rd in r.get('rounds',[]):
            s=sr.get(rd.get('label'))
            if s is None or s.get('type') not in ('wheel','speed_up'): continue
            c=copy.deepcopy(s); c.pop('wheel_phase',None); c.pop('speed_up_phase',None)
            rp.mark_mixed_phases([c]); flag=bool(c.get('wheel_phase'))
            truth={'wheel','speed_up'}<={x.get('phase') for x in rd.get('calls') or []}
            if flag and truth: tp+=1
            elif flag: fp+=1; fps.append((ep,rd['label']))
            elif truth: fn+=1
            else: tn+=1
    print('vs reader phase marks over %d rounds: flagged&two-phase %d, flagged&single %d, missed %d'%(tp+fp+fn+tn,tp,fp,fn))
    print('false positives sample:',fps[:8])


if __name__ == "__main__":
    main()
