from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, final

from interfaces import IObserver, IAcct

if TYPE_CHECKING:
    from atm_controller import ATMController


class Customer(IObserver, ABC):

    def __init__(self, name: str, atm: ATMController):
        self.name = name
        self.atm = atm

    @final
    def update(self, account: IAcct, amount: int) -> None:
        print(
            f"\n{self.name} received a notification "
            f"about a deposit of {amount}."
        )

        if not self._should_withdraw(amount):
            print("The customer decided not to withdraw money.")
            return

        withdraw_amount = self._calc_withdraw_amount(
            account.getBalance()
        )

        if withdraw_amount <= 0:
            print("There is no money available for withdrawal.")
            return

        self.withdraw(withdraw_amount)

        self._after_withdraw(withdraw_amount)

    def withdraw(self, amount: int) -> None:
        self.atm.handleWithdrawal(amount)

    def _should_withdraw(self, amount: int) -> bool:
        return True

    @abstractmethod
    def _calc_withdraw_amount(self, balance: int) -> int:
        pass

    def _after_withdraw(self, withdrawn: int) -> None:
        pass