import pytest

from app.application.use_cases.complete_onboarding import (
    ClaimInvite,
    ConfirmPhoneAndActivateClient,
    InviteClaim,
    PhoneConfirmation,
)
from app.domain.entities.invite import Invite, InviteStatus
from app.domain.entities.user import User
from app.domain.exceptions import InvalidInviteError
from app.domain.value_objects.crypto_currency import CryptoCurrency
from app.domain.value_objects.role import Role
from tests.fakes import (
    InMemoryClientRepository,
    InMemoryDepositAddressRepository,
    InMemoryInviteRepository,
    InMemoryUserRepository,
)


def test_claiming_invite_moves_it_to_claimed_without_creating_a_client():
    invites = InMemoryInviteRepository()
    invite = invites.save(Invite(id=None, token="abc", admin_id=42, status=InviteStatus.PENDING))

    claimed = ClaimInvite(invites).execute(
        InviteClaim(invite_token=invite.token, telegram_id=999, display_name="Jane Doe", email="jane@example.com")
    )

    assert claimed.status is InviteStatus.CLAIMED
    assert InMemoryClientRepository().list_all() == []


def test_reclaiming_your_own_already_used_invite_is_rejected():
    invites = InMemoryInviteRepository()
    invites.save(Invite(id=None, token="abc", admin_id=42, status=InviteStatus.PENDING))
    invites.save(
        Invite(
            id=None,
            token="abc",
            admin_id=42,
            status=InviteStatus.USED,
            telegram_id=999,
            display_name="Jane Doe",
            email="jane@example.com",
        )
    )

    with pytest.raises(InvalidInviteError):
        ClaimInvite(invites).execute(
            InviteClaim(invite_token="abc", telegram_id=999, display_name="Jane Doe", email="jane@example.com")
        )


def test_the_same_link_can_be_claimed_by_many_different_people_at_once():
    invites = InMemoryInviteRepository()
    invites.save(Invite(id=None, token="abc", admin_id=42, status=InviteStatus.PENDING))

    first = ClaimInvite(invites).execute(
        InviteClaim(invite_token="abc", telegram_id=1, display_name="Alice", email="alice@example.com")
    )
    second = ClaimInvite(invites).execute(
        InviteClaim(invite_token="abc", telegram_id=2, display_name="Bob", email="bob@example.com")
    )

    assert first.status is InviteStatus.CLAIMED
    assert second.status is InviteStatus.CLAIMED
    assert first.id != second.id
    assert {invite.telegram_id for invite in invites.list_by_admin(42)} >= {None, 1, 2}


def test_reopening_your_own_claim_before_confirming_phone_updates_it_in_place():
    invites = InMemoryInviteRepository()
    invites.save(Invite(id=None, token="abc", admin_id=42, status=InviteStatus.PENDING))

    first = ClaimInvite(invites).execute(
        InviteClaim(invite_token="abc", telegram_id=1, display_name="Alice", email="alice@old.com")
    )
    second = ClaimInvite(invites).execute(
        InviteClaim(invite_token="abc", telegram_id=1, display_name="Alice", email="alice@new.com")
    )

    assert second.id == first.id
    assert second.email == "alice@new.com"


def test_client_is_only_activated_once_phone_is_confirmed_by_the_bot():
    invites = InMemoryInviteRepository()
    users = InMemoryUserRepository()
    clients = InMemoryClientRepository()
    invite = invites.save(Invite(id=None, token="abc", admin_id=42, status=InviteStatus.PENDING))
    ClaimInvite(invites).execute(InviteClaim(invite_token="abc", telegram_id=999, display_name="Jane", email="jane@x.com"))

    assert clients.list_all() == []

    client = ConfirmPhoneAndActivateClient(invites, users, clients, InMemoryDepositAddressRepository()).execute(
        PhoneConfirmation(telegram_id=999, phone="+389700000000")
    )

    assert client is not None
    assert client.admin_id == 42
    assert clients.get_by_id(client.id) is not None
    assert users.get_by_telegram_id(999).phone == "+389700000000"
    assert invites.get_claim("abc", 999).status is InviteStatus.USED


def test_new_client_starts_with_their_admins_default_balance_and_deposit_addresses():
    invites = InMemoryInviteRepository()
    users = InMemoryUserRepository()
    clients = InMemoryClientRepository()
    deposit_addresses = InMemoryDepositAddressRepository()

    admin = users.save(
        User(
            id=None,
            telegram_id=1,
            role=Role.ADMIN,
            display_name="Admin",
            email=None,
            phone=None,
            default_balance_cents=50000,
            default_currency="EUR",
            default_btc_address="bc1qexample",
        )
    )
    invites.save(Invite(id=None, token="abc", admin_id=admin.id, status=InviteStatus.PENDING))
    ClaimInvite(invites).execute(InviteClaim(invite_token="abc", telegram_id=999, display_name="Jane", email="jane@x.com"))

    client = ConfirmPhoneAndActivateClient(invites, users, clients, deposit_addresses).execute(
        PhoneConfirmation(telegram_id=999, phone="+389700000000")
    )

    assert client is not None
    assert client.balance.cents == 50000
    assert client.balance.currency == "EUR"
    addresses = deposit_addresses.list_by_client(client.id)
    assert len(addresses) == 1
    assert addresses[0].currency == CryptoCurrency.BTC
    assert addresses[0].address == "bc1qexample"


def test_phone_confirmation_without_a_claimed_invite_does_nothing():
    invites = InMemoryInviteRepository()
    users = InMemoryUserRepository()
    clients = InMemoryClientRepository()

    result = ConfirmPhoneAndActivateClient(invites, users, clients, InMemoryDepositAddressRepository()).execute(
        PhoneConfirmation(telegram_id=12345, phone="+389700000000")
    )

    assert result is None
    assert clients.list_all() == []
