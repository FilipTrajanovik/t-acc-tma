from app.application.use_cases.request_withdrawal import RequestWithdrawal
from app.domain.entities.client import Client
from app.domain.value_objects.money import Money
from tests.fakes import InMemoryClientRepository, InMemoryWithdrawalRepository


def test_request_withdrawal_denied_with_message_when_fee_unpaid():
    clients = InMemoryClientRepository()
    client = clients.save(Client(id=None, user_id=1, admin_id=2, balance=Money(1000), fee=Money(100), fee_paid=False))
    use_case = RequestWithdrawal(clients, InMemoryWithdrawalRepository())

    result = use_case.execute(client.id, Money(500))

    assert result.allowed is False
    assert result.reason == "fee_not_settled"
    assert "fee" in result.message.lower()


def test_request_withdrawal_creates_record_when_allowed():
    clients = InMemoryClientRepository()
    client = clients.save(Client(id=None, user_id=1, admin_id=2, balance=Money(1000), fee=Money(100), fee_paid=True))
    withdrawals = InMemoryWithdrawalRepository()
    use_case = RequestWithdrawal(clients, withdrawals)

    result = use_case.execute(client.id, Money(500))

    assert result.allowed is True
    assert result.withdrawal_id is not None
    assert len(withdrawals.list_by_client(client.id)) == 1
