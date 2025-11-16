from flask_pymongo import PyMongo

mongo = PyMongo()

# Collections:
def users():
    return mongo.db.users

def skills():
    return mongo.db.skills

def messages():
    return mongo.db.messages

def exchanges():
    return mongo.db.exchanges

def ratings():
    return mongo.db.ratings
