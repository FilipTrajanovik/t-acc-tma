from app.application.use_cases.manage_deposit_addresses import ManageDepositAddresses
from app.domain.value_objects.crypto_currency import CryptoCurrency
from tests.fakes import InMemoryDepositAddressRepository


def test_set_address_creates_then_updates():
    use_case = ManageDepositAddresses(InMemoryDepositAddressRepository())

    created = use_case.set_address(1, CryptoCurrency.BTC, "bc1qoldaddress")
    assert created.address == "bc1qoldaddress"

    updated = use_case.set_address(1, CryptoCurrency.BTC, "bc1qnewaddress")
    assert updated.id == created.id
    assert updated.address == "bc1qnewaddress"

    addresses = use_case.list_for_client(1)
    assert len(addresses) == 1


def test_remove_address():
    use_case = ManageDepositAddresses(InMemoryDepositAddressRepository())
    use_case.set_address(1, CryptoCurrency.ETH, "0xabc")

    use_case.remove_address(1, CryptoCurrency.ETH)

    assert use_case.list_for_client(1) == []


def test_addresses_are_scoped_per_client_and_currency():
    use_case = ManageDepositAddresses(InMemoryDepositAddressRepository())
    use_case.set_address(1, CryptoCurrency.BTC, "address-a")
    use_case.set_address(1, CryptoCurrency.USDT, "address-b")
    use_case.set_address(2, CryptoCurrency.BTC, "address-c")

    client_1_addresses = {a.currency: a.address for a in use_case.list_for_client(1)}
    assert client_1_addresses == {CryptoCurrency.BTC: "address-a", CryptoCurrency.USDT: "address-b"}

    client_2_addresses = {a.currency: a.address for a in use_case.list_for_client(2)}
    assert client_2_addresses == {CryptoCurrency.BTC: "address-c"}
