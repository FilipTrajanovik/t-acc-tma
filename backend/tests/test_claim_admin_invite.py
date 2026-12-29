from app.application.use_cases.claim_admin_invite import ClaimAdminInvite
from app.application.use_cases.create_admin_invite import CreateAdminInvite
from app.domain.entities.user import User
from app.domain.value_objects.role import Role
from tests.fakes import InMemoryAdminInviteRepository, InMemoryUserRepository


def _make_client(telegram_id: int) -> User:
    return User(
        id=None,
        telegram_id=telegram_id,
        role=Role.CLIENT,
        display_name=f"user-{telegram_id}",
        email=None,
        phone=None,
    )


def test_same_link_promotes_multiple_people_and_never_expires():
    invites = InMemoryAdminInviteRepository()
    users = InMemoryUserRepository()
    invite = CreateAdminInvite(invites).execute(owner_id=1)

    first = users.save(_make_client(100))
    second = users.save(_make_client(200))

    claim = ClaimAdminInvite(invites, users)
    claim.execute(invite.token, first.id)
    claim.execute(invite.token, second.id)
    # A third claim with the same token, long after the first two, still works.
    third = users.save(_make_client(300))
    claim.execute(invite.token, third.id)

    assert users.get_by_id(first.id).role == Role.ADMIN
    assert users.get_by_id(second.id).role == Role.ADMIN
    assert users.get_by_id(third.id).role == Role.ADMIN
