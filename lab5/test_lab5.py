import pytest
from unittest.mock import Mock

from account import Account
from atm_controller import ATMController
from customer import Customer
from customers import WithdrawAllCustomer, ReserveCustomer, PercentageCustomer
from interfaces import IObserver


class RecordingObserver(IObserver):
    def __init__(self):
        self.notifications = []

    def update(self, account, amount):
        self.notifications.append((amount, account.getBalance()))

def test_deposit():
    account = Account(100)
    account.deposit(200)
    assert account.getBalance() == 300


def test_withdraw():
    account = Account(500)
    account.withdraw(200)
    assert account.getBalance() == 300


def test_insufficient_funds():
    account = Account(100)
    with pytest.raises(ValueError):
        account.withdraw(200)
    assert account.getBalance() == 100


@pytest.mark.parametrize('amount', [0, -100])
def test_invalid_deposit(amount):
    account = Account(100)
    with pytest.raises(ValueError):
        account.deposit(amount)
    assert account.getBalance() == 100


@pytest.mark.parametrize('amount', [0, -100])
def test_invalid_withdrawal(amount):
    account = Account(100)
    with pytest.raises(ValueError):
        account.withdraw(amount)
    assert account.getBalance() == 100


def test_negative_initial_balance():
    with pytest.raises(ValueError):
        Account(-100)


def test_observer_notification():
    account = Account(100)
    observer = RecordingObserver()
    account.attach(observer)
    account.deposit(200)
    assert observer.notifications == [(200, 300)]


def test_duplicate_attach():
    account = Account()
    observer = RecordingObserver()
    account.attach(observer)
    account.attach(observer)
    account.deposit(100)
    assert observer.notifications == [(100, 100)]


def test_detach():
    account = Account()
    observer = RecordingObserver()
    account.attach(observer)
    account.detach(observer)
    account.deposit(100)
    assert observer.notifications == []


def test_detach_unknown_observer():
    account = Account()
    observer = RecordingObserver()
    account.attach(observer)
    account.detach(RecordingObserver())
    account.deposit(100)
    assert observer.notifications == [(100, 100)]


def test_detach_during_notification():
    account = Account()

    class SelfDetachingObserver(RecordingObserver):
        def update(self, account, amount):
            super().update(account, amount)
            account.detach(self)

    first = SelfDetachingObserver()
    second = RecordingObserver()
    account.attach(first)
    account.attach(second)
    account.deposit(100)
    account.deposit(50)
    assert first.notifications == [(100, 100)]
    assert second.notifications == [(100, 100), (50, 150)]


def test_withdrawal_does_not_notify():
    account = Account(500)
    observer = RecordingObserver()
    account.attach(observer)
    account.withdraw(100)
    assert observer.notifications == []
    assert account.getBalance() == 400


def test_only_authorized_customer_receives_notifications():
    account = Account()
    atm = ATMController(account, account)
    customer = WithdrawAllCustomer('Zakhar', atm)

    account.deposit(100)
    assert account.getBalance() == 100

    atm.authorize(customer)
    account.deposit(200)
    assert account.getBalance() == 0

    atm.logout()
    account.deposit(300)
    assert account.getBalance() == 300


def test_switch_customer():
    account = Account()
    atm = ATMController(account, account)
    first = WithdrawAllCustomer('Zakhar', atm)
    second = ReserveCustomer('Nastya', atm, 200)
    atm.authorize(first)
    atm.authorize(second)
    account.deposit(1000)
    assert atm.authorized_customer is second
    assert account.getBalance() == 200
    assert first not in account.observers


def test_withdraw_all_customer():
    account = Account(100)
    atm = ATMController(account, account)
    observer = RecordingObserver()
    account.attach(observer)
    atm.authorize(WithdrawAllCustomer('Zakhar', atm))
    account.deposit(900)
    assert account.getBalance() == 0
    assert observer.notifications == [(900, 1000)]


def test_reserve_customer():
    account = Account()
    atm = ATMController(account, account)
    atm.authorize(ReserveCustomer('Nastya', atm, 200))
    account.deposit(1000)
    assert account.getBalance() == 200


def test_balance_below_reserve():
    account = Account()
    atm = ATMController(account, account)
    atm.authorize(ReserveCustomer('Nastya', atm, 200))
    account.deposit(100)
    assert account.getBalance() == 100


def test_percentage_customer():
    account = Account(200)
    atm = ATMController(account, account)
    atm.authorize(PercentageCustomer('Alex', atm, 50))
    account.deposit(800)
    assert account.getBalance() == 500


def test_template_method_order():
    account = Account(500)
    steps = []
    atm = Mock(spec=ATMController)
    atm.handleWithdrawal.side_effect = lambda amount: steps.append(('withdraw', amount))

    class ExampleCustomer(Customer):
        def _should_withdraw(self, amount):
            steps.append(('should', amount))
            return True

        def _calc_withdraw_amount(self, balance):
            steps.append(('calculate', balance))
            return 200

        def _after_withdraw(self, withdrawn):
            steps.append(('after', withdrawn))

    customer = ExampleCustomer('Test', atm)
    customer.update(account, 100)
    assert steps == [('should', 100), ('calculate', 500),
                     ('withdraw', 200), ('after', 200)]
    atm.handleWithdrawal.assert_called_once_with(200)


def test_should_withdraw_hook():
    account = Account()
    atm = ATMController(account, account)

    class NoWithdrawalCustomer(Customer):
        def _should_withdraw(self, amount):
            return False

        def _calc_withdraw_amount(self, balance):
            pytest.fail('Calculation must not run when withdrawal is disabled.')

    atm.authorize(NoWithdrawalCustomer('Test', atm))
    account.deposit(100)
    assert account.getBalance() == 100
