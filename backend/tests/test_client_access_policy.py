from app.application.use_cases.assign_role import AssignRole
from app.application.use_cases.list_clients import ListClients
from app.domain.entities.client import Client
from app.domain.entities.user import User
from app.domain.services.client_access_policy import ClientAccessPolicy
from app.domain.value_objects.money import Money
from app.domain.value_objects.role import Role
from tests.fakes import InMemoryClientRepository, InMemoryUserRepository


def _make_users_and_client():
    users = InMemoryUserRepository()
    owner = users.save(User(id=None, telegram_id=1, role=Role.OWNER, display_name="Owner", email=None, phone=None))
    superadmin = users.save(
        User(id=None, telegram_id=2, role=Role.SUPERADMIN, display_name="Super", email=None, phone=None)
    )
    admin = users.save(User(id=None, telegram_id=3, role=Role.ADMIN, display_name="Admin", email=None, phone=None))
    other_admin = users.save(
        User(id=None, telegram_id=4, role=Role.ADMIN, display_name="Other Admin", email=None, phone=None)
    )
    AssignRole(users).execute(Role.OWNER, admin.id, Role.ADMIN, reports_to_user_id=superadmin.id)
    admin = users.get_by_id(admin.id)

    clients = InMemoryClientRepository()
    client = clients.save(
        Client(id=None, user_id=99, admin_id=admin.id, balance=Money.zero("EUR"), fee=Money.zero("EUR"), fee_paid=False)
    )
    return owner, superadmin, admin, other_admin, client, users, clients


def test_admin_can_only_manage_own_client():
    _, _, admin, other_admin, client, _, _ = _make_users_and_client()
    assert ClientAccessPolicy.can_manage(admin, client, admin) is True
    assert ClientAccessPolicy.can_manage(other_admin, client, admin) is False


def test_superadmin_can_manage_their_admins_client_only():
    owner, superadmin, admin, other_admin, client, users, _ = _make_users_and_client()
    assert ClientAccessPolicy.can_manage(superadmin, client, admin) is True

    unrelated_superadmin = users.save(
        User(id=None, telegram_id=5, role=Role.SUPERADMIN, display_name="Other Super", email=None, phone=None)
    )
    assert ClientAccessPolicy.can_manage(unrelated_superadmin, client, admin) is False


def test_owner_can_manage_any_client():
    owner, _, admin, _, client, _, _ = _make_users_and_client()
    assert ClientAccessPolicy.can_manage(owner, client, admin) is True


def test_list_clients_for_superadmin_includes_only_their_admins_clients():
    owner, superadmin, admin, other_admin, client, users, clients = _make_users_and_client()
    other_client = clients.save(
        Client(
            id=None,
            user_id=100,
            admin_id=other_admin.id,
            balance=Money.zero("EUR"),
            fee=Money.zero("EUR"),
            fee_paid=False,
        )
    )

    summaries = ListClients(clients, users).for_superadmin(superadmin.id)

    assert {summary.id for summary in summaries} == {client.id}
    assert other_client.id not in {summary.id for summary in summaries}
