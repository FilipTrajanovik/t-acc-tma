from pydantic import BaseModel

from app.domain.value_objects.role import Role


class AssignRoleRequest(BaseModel):
    target_user_id: int
    target_role: Role
    reports_to_user_id: int | None = None


class ClaimAdminInviteResponse(BaseModel):
    role: str
