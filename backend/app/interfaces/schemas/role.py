from pydantic import BaseModel

from app.domain.value_objects.role import Role


class AssignRoleRequest(BaseModel):
    target_user_id: int
    target_role: Role
