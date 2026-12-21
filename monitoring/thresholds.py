DEFAULTS={"cpu":90.0,"memory":90.0,"storage":90.0}
def evaluate(metrics,thresholds=None):
    limits={**DEFAULTS,**(thresholds or {})};out=[]
    for key,limit in limits.items():
        value=metrics.get(key)
        if isinstance(value,(int,float)) and value>=limit:out.append({"metric":key,"value":value,"threshold":limit,"severity":"warning"})
    return out
