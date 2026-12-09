from ai_lab.hub import Hub,Task

def billing(task):
    return {"finding":"Review duplicate usage events","source":"synthetic billing fixture"}
def security(task):
    return {"finding":"Require tenant-scoped authorization","source":"synthetic policy fixture"}
def reliability(task):
    return {"finding":"Use bounded retries and reconciliation","source":"synthetic operations fixture"}

def main():
    hub=Hub({"billing":billing,"security":security,"reliability":reliability},{("demo","telecom"):{"billing","security","reliability"}})
    print(hub.run(Task("demo","telecom","Investigate billing discrepancy"),["billing","security","reliability"]))
if __name__=="__main__": main()
