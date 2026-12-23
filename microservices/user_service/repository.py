"""In-memory user repository for the demo environment."""

from microservices.user_service.schemas import (
    UserResponse,
    UserStatus,
)


class UserRepository:
    def __init__(self) -> None:
        self._users: dict[int, UserResponse] = {
            1: UserResponse(
                id=1,
                username="alex",
                email="alex@example.com",
                status=UserStatus.ACTIVE,
            ),
            2: UserResponse(
                id=2,
                username="sarah",
                email="sarah@example.com",
                status=UserStatus.ACTIVE,
            ),
            3: UserResponse(
                id=3,
                username="james",
                email="james@example.com",
                status=UserStatus.INACTIVE,
            ),
            4: UserResponse(
                id=4,
                username="emma",
                email="emma@example.com",
                status=UserStatus.SUSPENDED,
            ),
        }

    def get_all(self) -> list[UserResponse]:
        return list(self._users.values())

    def get_by_id(
        self,
        user_id: int,
    ) -> UserResponse | None:
        return self._users.get(user_id)
