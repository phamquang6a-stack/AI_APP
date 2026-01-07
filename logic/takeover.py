from logic.customer_state import customers

def takeover(uid):
    customers[uid]["mode"] = "human"

def resume(uid):
    customers[uid]["mode"] = "ai"
