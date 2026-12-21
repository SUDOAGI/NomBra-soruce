from __future__ import annotations
class AutomationEngine:
    ALLOWED={"create_alert","export_report"}
    def __init__(self,service):self.service=service;self.rules=[]
    def add_rule(self,rule):
        if rule.get("action") not in self.ALLOWED:raise ValueError("Only safe built-in actions are allowed")
        if not isinstance(rule.get("threshold"),(int,float)):raise ValueError("Numeric threshold required")
        self.rules.append(dict(rule))
    def evaluate_metrics(self,host_id,metrics):
        fired=[]
        for rule in self.rules:
            value=metrics.get(rule.get("metric"))
            if isinstance(value,(int,float)) and value>=rule["threshold"]:
                self.service.store.add_alert(host_id,"warning",rule.get("title","Automation alert"),f"{rule['metric']} reached {value}")
                fired.append(rule)
        return fired
