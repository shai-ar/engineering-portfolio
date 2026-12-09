"""Normalize and prioritize SARIF findings without claiming CVSS scores."""
import hashlib
def normalize(report):
    findings={}
    for run in report.get("runs",[]):
        tool=run.get("tool",{}).get("driver",{}).get("name","unknown")
        for result in run.get("results",[]):
            rule=result.get("ruleId","unknown")
            for loc in result.get("locations",[]) or [{}]:
                p=loc.get("physicalLocation",{})
                uri=p.get("artifactLocation",{}).get("uri","")
                line=p.get("region",{}).get("startLine",0)
                key=hashlib.sha256(repr((tool,rule,uri,line)).encode()).hexdigest()
                level=result.get("level","warning")
                findings[key]={"id":key,"tool":tool,"rule":rule,"file":uri,"line":line,"priority":{"error":"high","warning":"medium","note":"low"}.get(level,"review")}
    return sorted(findings.values(),key=lambda f:({"high":0,"medium":1,"low":2,"review":3}[f["priority"]],f["id"]))
