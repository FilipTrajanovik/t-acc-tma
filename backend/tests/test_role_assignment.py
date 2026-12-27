import pytest

from app.application.use_cases.assign_role import AssignRole
from app.domain.entities.user import User
from app.domain.exceptions import PermissionDeniedError
from app.domain.value_objects.role import Role
from tests.fakes import InMemoryUserRepository


def test_owner_can_promote_user_to_superadmin():
    users = InMemoryUserRepository()
    target = users.save(User(id=None, telegram_id=1, role=Role.CLIENT, display_name="A", email=None, phone=None))
    AssignRole(users).execute(Role.OWNER, target.id, Role.SUPERADMIN)
    assert users.get_by_id(target.id).role is Role.SUPERADMIN


def test_superadmin_cannot_assign_superadmin():
    users = InMemoryUserRepository()
    target = users.save(User(id=None, telegram_id=1, role=Role.CLIENT, display_name="A", email=None, phone=None))
    with pytest.raises(PermissionDeniedError):
        AssignRole(users).execute(Role.SUPERADMIN, target.id, Role.SUPERADMIN)
