from typing import Optional
from db.mongo_db import users_info
from schemas.step import GetGoalSchema, GetDaySchema, SelectedDays


class CollectorService:

    def find_one_document(self, user_id: int):
        document = users_info.find_one(
            {"user_id": user_id, "goal": {"$exists": True}}
        )
        print('Mongo records:', list(users_info.find({}, {"_id": 0})))
        return document or None


    def collect_goal(self, user_id: int, data: GetGoalSchema):
        return users_info.update_one(
            {"user_id": user_id},
            {"$set": {"goal": data.goal}},
            upsert=True
        )


    def collect_day(self, user_id: int, data: GetDaySchema, document=None):
        if document:
            return users_info.update_one(
                {"_id": document["_id"]},
                {"$set": {"day": data.day}},
                upsert=True
            )
        return users_info.update_one(
            {"user_id": user_id},
            {"$set": {"day": data.day}},
            upsert=True
        )


    def collect_weekdays(self, user_id: int, data: SelectedDays, document=None):
        days = data.days
        schedule = document.get("schedule", {}) if document else {}
        for day in days:
            if day not in schedule:
                schedule[day] = {"from_time": "", "to_time": ""}

        update_data = {
            "days": days,
            "schedule": schedule
        }
        if document:
            return users_info.update_one(
                {"_id": document["_id"]},
                {"$set": update_data},
                upsert=True
            )
        return users_info.update_one(
            {"user_id": user_id},
            {"$set": update_data},
            upsert=True
        )


    def update_schedule(self,user_id: int, schedule: dict, document=None):
        if document:
            return users_info.update_one(
                {"_id": document["_id"]},
                {"$set": {"schedule": schedule}},
                upsert=True
            )
        return users_info.update_one(
            {"user_id": user_id},
            {"$set": {"schedule": schedule}},
            upsert=True
        )

    def delete(self, user_id: int):
        return users_info.delete_one({"user_id": user_id})


def get_collector_service() -> CollectorService:
    return CollectorService()