from __future__ import annotations

from app.domain.exceptions import NotFoundError
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.role_assignment_policy import RoleAssignmentPolicy
from app.domain.value_objects.role import Role


class AssignRole:
    """Owner assigns superadmin/admin; superadmin assigns admin only."""

    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    def execute(
        self, actor_role: Role, target_user_id: int, target_role: Role, reports_to_user_id: int | None = None
    ) -> None:
        RoleAssignmentPolicy.assert_can_assign(actor_role, target_role)

        user = self._users.get_by_id(target_user_id)
        if user is None:
            raise NotFoundError(f"User {target_user_id} not found")

        user.role = target_role
        user.superadmin_id = reports_to_user_id if target_role == Role.ADMIN else None
        self._users.save(user)
