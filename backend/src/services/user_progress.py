from repos.database import UserProgressRepo

class UserProgressService:
    def __init__(self, upr: UserProgressRepo):
        self.upr = upr
