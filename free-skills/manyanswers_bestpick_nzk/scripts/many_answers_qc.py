#!/usr/bin/env python3
"""manyanswers_bestpick_nzk: compara respostas de modelos diferentes
com nome, tempo, custo e nota na mesma regua. Stdlib, sem chave."""
import json,sys,hashlib
def main():
    if len(sys.argv)<2: print("REPROVOU: sem arquivo"); return 1
    try: d=json.load(open(sys.argv[1],encoding='utf-8'))
    except Exception as e: print(f"REPROVOU limpo: arquivo invalido ({e})"); return 1
    if not isinstance(d,dict) or not d.get('prompt') or not isinstance(d.get('answers'),list):
        print("REPROVOU limpo: falta prompt ou lista de respostas"); return 1
    crit=d.get('criteria') or [{'name':'qualidade','weight':1}]
    try: weights={c['name']:float(c['weight']) for c in crit}
    except Exception: print("REPROVOU limpo: criterios invalidos"); return 1
    if not weights or any(w<=0 for w in weights.values()):
        print("REPROVOU limpo: peso de criterio invalido"); return 1
    ans=d['answers']; fatais=[]; vistos=set(); textos={}
    if len(ans)<2: fatais.append("menos de 2 modelos: nao ha competicao")
    ph=hashlib.sha256(d['prompt'].encode()).hexdigest()[:12]
    rows=[]
    for i,a in enumerate(ans):
        if not isinstance(a,dict): fatais.append(f"resposta {i} invalida"); continue
        nome=(a.get('model') or '').strip()
        if not nome: fatais.append(f"resposta {i} sem nome do modelo")
        elif nome.lower() in vistos: fatais.append(f"modelo repetido: {nome}")
        vistos.add(nome.lower())
        texto=(a.get('text') or '').strip()
        if len(texto)<10: fatais.append(f"{nome or i}: resposta vazia/curta demais")
        h=hashlib.sha256(texto.lower().encode()).hexdigest()[:12]
        if h in textos and texto: fatais.append(f"resposta identica entre {textos[h]} e {nome}: competicao falsa")
        textos[h]=nome
        if a.get('prompt_hash') and a['prompt_hash']!=ph:
            fatais.append(f"{nome}: recebeu pergunta diferente dos outros")
        lat=a.get('latency_s'); custo=a.get('cost_usd')
        if not isinstance(lat,(int,float)) or lat<0: fatais.append(f"{nome}: tempo ausente/invalido")
        if not isinstance(custo,(int,float)) or custo<0: fatais.append(f"{nome}: custo ausente/invalido")
        acesso=a.get('access')
        if acesso not in ('free','own_key','paid'): fatais.append(f"{nome}: acesso nao declarado (free/own_key/paid)")
        if d.get('claims_all_free') and (acesso!='free' or (isinstance(custo,(int,float)) and custo>0)):
            fatais.append(f"{nome}: anunciado gratis mas exige chave/custa")
        scores=a.get('scores') or {}
        q=0; tw=sum(weights.values())
        for cn,w in weights.items():
            s=scores.get(cn)
            if not isinstance(s,(int,float)) or not 0<=s<=10:
                fatais.append(f"{nome}: nota ausente/fora de 0-10 em {cn}"); s=0
            q+=s*w/tw
        qualidade=q*10
        # penalidade leve e visivel: tempo e custo nao apagam qualidade
        pen_t=min(5,(lat or 0)/30) if isinstance(lat,(int,float)) else 5
        pen_c=min(5,(custo or 0)*50) if isinstance(custo,(int,float)) else 5
        rows.append({'model':nome,'quality':round(qualidade,1),'latency_s':lat,
                     'cost_usd':custo,'access':acesso,'final':round(qualidade-pen_t-pen_c,1)})
    rows.sort(key=lambda r:-r['final'])
    for r in rows:
        print(f"{r['model']}: nota final {r['final']}/100 (qualidade {r['quality']}), "
              f"tempo {r['latency_s']}s, custo US$ {r['cost_usd']}, acesso {r['access']}")
    if fatais:
        print("REPROVOU:"); [print(" -",f) for f in fatais]; return 1
    if len(rows)>=2 and rows[0]['final']-rows[1]['final']<2:
        print(f"AJUSTA: empate tecnico entre {rows[0]['model']} e {rows[1]['model']} "
              f"({rows[0]['final']} x {rows[1]['final']}); rodar outra pergunta antes de declarar vencedor")
        return 2
    print(f"APROVA: vencedor {rows[0]['model']} com {rows[0]['final']}/100, "
          f"tempo {rows[0]['latency_s']}s, custo US$ {rows[0]['cost_usd']}")
    return 0
if __name__=='__main__': sys.exit(main())
