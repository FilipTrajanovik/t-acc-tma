from app.domain.entities.client import Client
from app.domain.services.withdrawal_policy import WithdrawalPolicy
from app.domain.value_objects.money import Money


def _client(balance=1000, fee_paid=True) -> Client:
    return Client(id=1, user_id=1, admin_id=2, balance=Money(balance), fee=Money(100), fee_paid=fee_paid)


def test_withdrawal_blocked_when_fee_unpaid():
    decision = WithdrawalPolicy.evaluate(_client(fee_paid=False), Money(500))
    assert decision.allowed is False
    assert decision.reason == "fee_not_settled"


def test_withdrawal_blocked_when_amount_exceeds_balance():
    decision = WithdrawalPolicy.evaluate(_client(balance=100), Money(500))
    assert decision.allowed is False
    assert decision.reason == "insufficient_balance"


def test_withdrawal_allowed_when_fee_paid_and_balance_sufficient():
    decision = WithdrawalPolicy.evaluate(_client(balance=1000), Money(500))
    assert decision.allowed is True
