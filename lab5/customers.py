from __future__ import annotations
from typing import TYPE_CHECKING
from customer import Customer
8
if TYPE_CHECKING:
    from atm_controller import ATMController


class WithdrawAllCustomer(Customer):


    def _calc_withdraw_amount(self, balance: int) -> int:
        return balance

    def _after_withdraw(self, withdrawn: int) -> None:
        print(f"{self.name} withdrew all available money: {withdrawn}.")


class ReserveCustomer(Customer):

    def __init__(self, name: str, atm: ATMController, reserve: int):
        super().__init__(name, atm)
        self.reserve = reserve

    def _calc_withdraw_amount(self, balance: int) -> int:
        return max(0, balance - self.reserve)

    def _after_withdraw(self, withdrawn: int) -> None:
        print(f"{self.name} kept a reserve of {self.reserve}.")


class PercentageCustomer(Customer):

    def __init__(self, name: str, atm: ATMController, percentage: int):
        super().__init__(name, atm)
        self.percentage = percentage

    def _calc_withdraw_amount(self, balance: int) -> int:
        return balance * self.percentage // 100

    def _after_withdraw(self, withdrawn: int) -> None:
        print(f"{self.name} withdrew {self.percentage}% of the balance.")

