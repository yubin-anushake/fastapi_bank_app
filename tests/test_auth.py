from unittest.mock import MagicMock, patch
from services.transaction_services import deposit_money

class FakeAccount:

    def __init__(self):

        self.id = 1
        self.user_id = 100
        self.balance = 500

@patch("services.transaction_services.get_account")
def test_deposit_money_success(mock_get_account):

    fake_db = MagicMock()

    fake_account = FakeAccount()

    mock_get_account.return_value = fake_account

    amount = 200

    result = deposit_money(
        db=fake_db,
        account_id=1,
        user_id=100,
        amount=amount
    )

    assert fake_account.balance == 700