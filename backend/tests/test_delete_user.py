import pytest

from app.application.use_cases.delete_user import DeleteUser
from app.domain.entities.client import Client
from app.domain.entities.user import User
from app.domain.exceptions import PermissionDeniedError
from app.domain.value_objects.money import Money
from app.domain.value_objects.role import Role
from tests.fakes import InMemoryClientRepository, InMemoryUserRepository


def _user(role: Role, superadmin_id: int | None = None) -> User:
    return User(
        id=None,
        telegram_id=role.value.__hash__() % 10_000_000,
        role=role,
        display_name=role.value,
        email=None,
        phone=None,
        superadmin_id=superadmin_id,
    )


def test_owner_can_delete_anyone_but_another_owner():
    users = InMemoryUserRepository()
    clients = InMemoryClientRepository()
    owner = users.save(_user(Role.OWNER))
    admin = users.save(_user(Role.ADMIN))
    other_owner = users.save(_user(Role.OWNER))

    DeleteUser(users, clients).execute(owner, admin.id)
    assert users.get_by_id(admin.id) is None

    with pytest.raises(PermissionDeniedError):
        DeleteUser(users, clients).execute(owner, other_owner.id)


def test_admin_can_delete_their_own_client():
    users = InMemoryUserRepository()
    clients = InMemoryClientRepository()
    admin = users.save(_user(Role.ADMIN))
    client_user = users.save(_user(Role.CLIENT))
    clients.save(Client(id=None, user_id=client_user.id, admin_id=admin.id, balance=Money.zero(), fee=Money.zero(), fee_paid=False))

    DeleteUser(users, clients).execute(admin, client_user.id)

    assert users.get_by_id(client_user.id) is None


def test_admin_cannot_delete_another_admins_client():
    users = InMemoryUserRepository()
    clients = InMemoryClientRepository()
    admin_a = users.save(_user(Role.ADMIN))
    admin_b = users.save(_user(Role.ADMIN))
    client_user = users.save(_user(Role.CLIENT))
    clients.save(Client(id=None, user_id=client_user.id, admin_id=admin_b.id, balance=Money.zero(), fee=Money.zero(), fee_paid=False))

    with pytest.raises(PermissionDeniedError):
        DeleteUser(users, clients).execute(admin_a, client_user.id)


def test_admin_cannot_delete_another_admin():
    users = InMemoryUserRepository()
    clients = InMemoryClientRepository()
    admin_a = users.save(_user(Role.ADMIN))
    admin_b = users.save(_user(Role.ADMIN))

    with pytest.raises(PermissionDeniedError):
        DeleteUser(users, clients).execute(admin_a, admin_b.id)


def test_superadmin_can_delete_a_client_of_an_admin_who_reports_to_them():
    users = InMemoryUserRepository()
    clients = InMemoryClientRepository()
    superadmin = users.save(_user(Role.SUPERADMIN))
    admin = users.save(_user(Role.ADMIN, superadmin_id=superadmin.id))
    client_user = users.save(_user(Role.CLIENT))
    clients.save(Client(id=None, user_id=client_user.id, admin_id=admin.id, balance=Money.zero(), fee=Money.zero(), fee_paid=False))

    DeleteUser(users, clients).execute(superadmin, client_user.id)

    assert users.get_by_id(client_user.id) is None
