#!/usr/bin/env python3
"""ultimate_decisionproof_nzk: judge a money decision by evidence, base rate,
economics, experiment integrity, downside and learning. Stdlib only.
Approval means the decision process is sound; it never guarantees sales."""
import json, math, sys
from pathlib import Path
from datetime import date

def num(x):
    return x if isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) else None
def wilson(x,n,z=1.959964):
    if n<=0: return (0.0,0.0)
    p=x/n; d=1+z*z/n; c=(p+z*z/(2*n))/d
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (max(0,c-h),min(1,c+h))
def dparse(s):
    try: return date.fromisoformat(str(s)[:10])
    except Exception: return None

def evaluate(data):
    if not isinstance(data,dict) or not data:
        return {"verdict":"REPROVOU","score":0,"fatal":["dossie vazio ou nao-objeto"],"warnings":[],"metrics":{},"recommendation":"evidencia insuficiente","meaning":"APROVA = processo solido; nao garante venda"}
    fatal=[]; warn=[]; score=0; metrics={}
    dec=data.get("decision") or {}; ev=data.get("evidence") or {}; ref=data.get("reference_class") or {}
    eco=data.get("economics") or {}; exp=data.get("experiment") or {}; res=data.get("results") or {}
    risk=data.get("risk") or {}; claim=data.get("claim") or {}; learn=data.get("learning") or {}

    # Evidence 18: behavior beats opinion
    lvl=num(ev.get("commitment_level")) or 0
    people=num(ev.get("qualified_people")) or 0; sources=num(ev.get("independent_sources")) or 0
    negatives=num(ev.get("negative_cases_sought")) or 0
    if people>=12: score+=5
    elif people>=8: score+=3
    elif people>=4: score+=1
    else: fatal.append("evidencia: menos de 4 pessoas qualificadas")
    if sources>=3: score+=4
    elif sources>=2: score+=2
    else: fatal.append("evidencia: fonte unica")
    if ev.get("recent_episode_and_cost"): score+=4
    else: warn.append("sem episodio recente com custo observado")
    if lvl>=5: score+=4
    elif lvl>=4: score+=3
    elif lvl>=2: score+=1
    else: fatal.append("evidencia so opiniao/curiosidade (nivel <2); nao prova demanda")
    if negatives>=2: score+=1
    else: warn.append("casos negativos nao buscados")
    if ev.get("friends_family_mixed_as_strangers"): fatal.append("amigos/familia misturados como estranhos")

    # Reference class 12
    rn=num(ref.get("n")) or 0
    if rn>=20: score+=5
    elif rn>=10: score+=4
    elif rn>=5: score+=2; warn.append("classe de referencia pequena")
    else: fatal.append("sem classe de referencia utilizavel (n<5)")
    if all(num(ref.get(k)) is not None for k in ("median","p25","p75")): score+=4
    else: warn.append("base rate sem mediana/p25/p75")
    if ref.get("source") and ref.get("period"): score+=2
    else: warn.append("base rate sem fonte/periodo")
    if ref.get("adjustment_evidence"): score+=1
    if ref.get("chosen_after_result"): fatal.append("classe escolhida depois do resultado")

    # Economics 18
    price=num(eco.get("price")); var=num(eco.get("variable_cost_per_customer"))
    cac=num(eco.get("cac_fully_loaded")); monthly=num(eco.get("monthly_contribution_per_customer"))
    life=num(eco.get("expected_life_months")); runway=num(eco.get("runway_months"))
    if price and price>0: score+=3
    else: fatal.append("sem preco: nao prova vontade de pagar")
    contribution=None
    if price is not None and var is not None:
        contribution=price-var; metrics["contribution_per_customer"]=round(contribution,2)
        if contribution>0: score+=5
        else: fatal.append("margem de contribuicao <= 0")
    else: fatal.append("custo variavel ausente")
    if cac is not None and cac>=0:
        score+=3
        if eco.get("cac_includes_time_and_creative"): score+=2
        else: warn.append("CAC pode omitir tempo/criativo")
    else: fatal.append("CAC ausente")
    if monthly and monthly>0 and cac is not None:
        payback=cac/monthly; metrics["payback_months"]=round(payback,2)
        if life and payback<=life: score+=2
        else: fatal.append("payback maior que vida esperada do cliente")
        if runway and payback>runway: fatal.append("payback maior que runway: caixa morre antes")
    if monthly and life and cac and cac>0:
        ltv=monthly*life; metrics["ltv_margin"]=round(ltv,2); metrics["ltv_cac"]=round(ltv/cac,2)
        if ltv/cac>=1: score+=2
        else: fatal.append("LTV de margem/CAC < 1")
    if eco.get("ltv_on_revenue"): fatal.append("LTV calculado sobre receita, nao margem")
    if eco.get("sensitivity_done"): score+=1
    else: warn.append("sem sensibilidade CAC/margem/conversao")

    # Experiment design 18
    reg=dparse(exp.get("registered_at")); start=dparse(exp.get("started_at"))
    if reg and start and reg<=start: score+=4
    else: fatal.append("plano nao registrado antes do teste")
    if exp.get("primary_metric") and num(exp.get("success_threshold")) is not None: score+=4
    else: fatal.append("sem metrica primaria/limiar previo")
    if exp.get("guardrails_with_margins"): score+=3
    else: warn.append("guardrail sem margem numerica")
    baseline=num(exp.get("baseline_rate")); mde=num(exp.get("mde_abs")); planned=num(exp.get("planned_n"))
    if baseline is not None and 0<baseline<1 and mde and mde>0:
        p2=min(.999,baseline+mde); req=math.ceil((1.959964+0.841621)**2*(baseline*(1-baseline)+p2*(1-p2))/(mde*mde))
        metrics["required_n_per_arm_approx"]=req
        if planned and planned>=req: score+=4
        elif planned: warn.append(f"amostra planejada abaixo do necessario aprox. ({planned:.0f} < {req})")
        else: warn.append("n planejado ausente")
    else: warn.append("baseline/MDE ausentes: poder desconhecido")
    if exp.get("stopping_rule") in ("fixed_n","obrien_fleming","msprt","bayesian_loss"): score+=2
    else: fatal.append("regra de parada ausente/invalida")
    if exp.get("one_variable_or_factorial"): score+=1
    else: warn.append("mais de uma variavel sem desenho fatorial")

    # Integrity/results 14
    n=num(res.get("eligible_n")) or 0; x=num(res.get("successes")) or 0
    threshold=num(exp.get("success_threshold"))
    lo=hi=rate=None
    if n>0 and 0<=x<=n:
        rate=x/n; lo,hi=wilson(x,n)
        metrics.update({"rate":round(rate,4),"wilson95":[round(lo,4),round(hi,4)],"x_n":f"{x:.0f}/{n:.0f}"})
        score+=4
    else: fatal.append("resultado sem denominador valido")
    if res.get("source_receipts_checked"): score+=3
    else: warn.append("numeros nao conferidos na fonte/checkout")
    if res.get("peeked_and_stopped_without_sequential"): fatal.append("peeking: parou no pico sem metodo sequencial")
    else: score+=2
    # SRM if arms supplied
    a=num(res.get("arm_a_n")); b=num(res.get("arm_b_n")); ratio=num(exp.get("assignment_ratio")) or .5
    if a and b and a+b>0:
        tot=a+b; ea=tot*ratio; eb=tot*(1-ratio); chi=(a-ea)**2/ea+(b-eb)**2/eb
        p=math.erfc(math.sqrt(chi/2)); metrics["srm_p"]=p
        if p<0.001: fatal.append("SRM: divisao dos bracos quebrada")
        else: score+=2
    else: score+=1
    if res.get("guardrail_breached"): fatal.append("guardrail violado")
    else: score+=2
    if res.get("refunds_counted_net"): score+=1
    else: warn.append("reembolso/chargeback nao descontado")

    # Decision/risk/claim 12
    action=str(dec.get("action") or "").lower()
    if num(risk.get("max_loss")) is not None and risk.get("kill_criteria"): score+=4
    else: fatal.append("sem perda maxima/kill criteria previos")
    if risk.get("ruin_possible") and not risk.get("explicit_ruin_decision"): fatal.append("perda pode encerrar o jogo")
    else: score+=2
    if risk.get("correlated_bets_declared"): score+=1
    # scenario EV
    scen=risk.get("scenarios") or []
    if isinstance(scen,list) and scen:
        ps=sum(num(s.get("probability")) or 0 for s in scen if isinstance(s,dict))
        evv=sum((num(s.get("probability")) or 0)*(num(s.get("payoff")) or 0) for s in scen if isinstance(s,dict))
        metrics["scenario_probability_sum"]=round(ps,4); metrics["expected_value"]=round(evv,2)
        if abs(ps-1)<=0.01: score+=2
        else: warn.append("probabilidades dos cenarios nao somam 1")
    # action consistency with interval
    if lo is not None and threshold is not None:
        if action in ("scale","escalar","ship") and lo<=threshold:
            fatal.append("escalar sem limite inferior do IC acima do limiar")
        elif action in ("kill","matar","stop","parar") and hi is not None and hi>=threshold and not dec.get("kill_reason"):
            warn.append("matar sem IC abaixo do limiar e sem motivo registrado")
        else: score+=2
    if claim.get("public_claim"):
        if claim.get("proof_before_publication") and not claim.get("guarantees_result") and not claim.get("unproven_superlative"): score+=1
        else: fatal.append("claim publico sem prova previa/garantia/superlativo nao provado")
    else: score+=1

    # Learning 8
    if learn.get("forecast_probability") is not None and learn.get("resolution_date"): score+=3
    else: warn.append("previsao nao registrada para calibracao")
    fp=num(learn.get("forecast_probability")); outcome=num(learn.get("outcome"))
    if fp is not None and outcome in (0,1):
        metrics["brier"]=round((fp-outcome)**2,4); score+=2
    if learn.get("next_cheapest_falsifier"): score+=2
    if learn.get("update_rule"): score+=1

    score=max(0,min(100,score))
    verdict="REPROVOU" if fatal else ("APROVA" if score>=80 else "AJUSTA")
    # recommended next action, separate from process verdict
    rec="inconclusivo: coletar sinal que muda a decisao"
    if lo is not None and threshold is not None:
        if lo>threshold and not fatal: rec="sinal forte para proximo passo/escala gradual com replicacao"
        elif hi<threshold: rec="hipotese reprovada neste segmento/oferta/canal: matar ou pivotar com nova hipotese"
        else: rec="inconclusivo: IC cruza o limiar; aumentar amostra ou testar mudanca maior"
    return {"verdict":verdict,"score":score,"fatal":fatal,"warnings":warn,"metrics":metrics,"recommendation":rec,
            "meaning":"APROVA = processo de decisao solido; nao garante venda"}

def main(argv):
    if len(argv)<2:
        print("uso: ultimate_decision_qc.py <dossie.json|pasta> [--json]"); return 1
    p=Path(argv[1])
    try:
        if p.is_dir():
            files=sorted(p.glob("*.json"))
            if not files: raise ValueError("pasta sem json")
            data=json.loads(files[0].read_text())
        else: data=json.loads(p.read_text())
    except Exception as e:
        out={"verdict":"REPROVOU","score":0,"fatal":[f"entrada invalida: {e}"],"warnings":[],"metrics":{}}
        print(json.dumps(out,ensure_ascii=False,indent=2) if "--json" in argv else f"REPROVOU 0/100 — {out['fatal'][0]}")
        return 1
    out=evaluate(data)
    if "--json" in argv: print(json.dumps(out,ensure_ascii=False,indent=2))
    else:
        print(f"{out['verdict']} {out['score']}/100 — {out['recommendation']}")
        for f in out["fatal"]: print("FATAL:",f)
        for w in out["warnings"]: print("AVISO:",w)
        print("METRICAS:",json.dumps(out["metrics"],ensure_ascii=False))
        print(out["meaning"])
    return 0 if out["verdict"]=="APROVA" else (2 if out["verdict"]=="AJUSTA" else 1)
if __name__=="__main__": raise SystemExit(main(sys.argv))
