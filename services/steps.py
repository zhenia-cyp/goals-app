from fastapi import Depends

from models import Step
from repositories.goals import StepRepository, get_step_repository


class StepService:
    """service class responsible for managing user-related operations"""
    def __init__(self, repository: StepRepository = Depends(get_step_repository) ):
        self.repository = repository


    def get_by_id(self, step_id):
        step = self.repository.get_by_id(step_id)
        if step:
            return step
        return None


    def update_status(self, step_id: int, step_update):
        return self.repository.update_status(step_id, step_update)


    def update(self, step_id: int, data: dict) -> Step | None:
        """this method updates an existing user in the database."""
        step = self.repository.get_by_id(step_id)
        if not step:
            return None
        return self.repository.update(step_id, data)




