# storage/customers.py

_customers = {}

def get_customer(user_id):
    return _customers.get(user_id)

def save_customer(user_id, data):
    _customers[user_id] = data
