from fastapi import Depends

from repositories.admins import get_admin_repository, AdminRepository


class AdminService:
    """service class responsible for managing user-related operations"""
    def __init__(self, repository: AdminRepository = Depends(get_admin_repository) ):
        self.repository = repository

    def get_admin_by_username(self, username: str):
        """this method returns admin by username"""
        user = self.repository.get_by_username(username)
        if user:
            return user
        return None

