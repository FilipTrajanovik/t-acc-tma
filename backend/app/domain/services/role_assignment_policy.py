from __future__ import annotations

from app.domain.exceptions import PermissionDeniedError
from app.domain.value_objects.role import Role


class RoleAssignmentPolicy:
    """Who may assign which role to whom."""

    _ASSIGNABLE_BY: dict[Role, set[Role]] = {
        Role.OWNER: {Role.SUPERADMIN, Role.ADMIN, Role.CLIENT},
        Role.SUPERADMIN: {Role.ADMIN},
    }

    @classmethod
    def assert_can_assign(cls, actor_role: Role, target_role: Role) -> None:
        allowed = cls._ASSIGNABLE_BY.get(actor_role, set())
        if target_role not in allowed:
            raise PermissionDeniedError(f"{actor_role} cannot assign role {target_role}")
