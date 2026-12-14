"""Run python3 hill.py Design-Atlas-v2.json [candidate-table.json]. No third-party modules."""
import sys,json,math
def score(table):
    limits=table['limits']
    corners=table['corners']
    rows=table['candidates']
    if not limits or not rows or not corners or len(set(corners))!=len(corners):
        raise ValueError('Require limits, candidates and distinct corners')
    def number(x):
        if type(x) not in (int,float) or not math.isfinite(x):
            raise ValueError('Non-finite or missing measurement')
        return x
    result={}
    for r in rows:
        name=r['id']
        if name in result or set(r['measurements'])!=set(corners):
            raise ValueError('Duplicate candidate or corner mismatch')
        cost=number(r['cost'])
        if cost<0 or type(r['checks_passed']) is not bool:
            raise ValueError('Invalid cost or gate')
        margins=[]
        for corner in corners:
            for key,(direction,bound,scale) in limits.items():
                if direction not in ('max','min') or number(scale)<=0:
                    raise ValueError('Bad limit')
                value=number(r['measurements'][corner][key])
                slack=(number(bound)-value if direction=='max' else value-number(bound))/scale
                margins.append((number(slack),corner,key))
        m,c,k=min(margins)
        result[name]=dict(feasible=r['checks_passed'] and m>=0,margin=m,limiting_corner=c,limiting_metric=k,cost=cost,failures=[[c,k] for s,c,k in margins if s<0]+([] if r['checks_passed'] else [['all','checks_passed']]))
    ok=[k for k,r in result.items() if r['feasible']]
    def dominates(i,j):
        x,y=result[i],result[j]
        return x['margin']>=y['margin'] and x['cost']<=y['cost'] and (x['margin']>y['margin'] or x['cost']<y['cost'])
    front=sorted(i for i in ok if not any(dominates(j,i) for j in ok))
    return result,front
def climb(table):
    scores,front=score(table)
    adj={r['id']:r['neighbors'] for r in table['candidates']}
    if any(j not in scores for v in adj.values() for j in v):
        raise ValueError('Unknown neighbor')
    eps=table['min_gain']
    if type(eps) not in (int,float) or not math.isfinite(eps) or eps<0:
        raise ValueError('Bad noise floor')
    paths=[]
    for start in table['starts']:
        if not scores[start]['feasible']:
            raise ValueError('Start must be feasible')
        path=[start]
        while True:
            i=path[-1]
            choices=[j for j in adj[i] if scores[j]['feasible'] and scores[j]['margin']>scores[i]['margin']+eps]
            if not choices:break
            path.append(min(choices,key=lambda j:(-scores[j]['margin'],scores[j]['cost'],j)))
        paths.append(path)
    return dict(scores=scores,pareto_ids=front,climbs=paths)
if __name__=='__main__':
    with open(sys.argv[1],encoding='utf8') as f: atlas=json.load(f)
    if len(sys.argv)>2:
        with open(sys.argv[2],encoding='utf8') as f: table=json.load(f)
    else:table=atlas['engineering']['example']['table']
    print(json.dumps(climb(table),indent=2,allow_nan=False))
