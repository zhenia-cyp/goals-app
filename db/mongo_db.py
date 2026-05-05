from pymongo import MongoClient

client = MongoClient("mongodb://mongo:27017")
db = client["goal_app"]
users_info = db["users_info"]