from __future__ import annotations

from typing import TYPE_CHECKING

from interfaces import IAcct, ISubject

if TYPE_CHECKING:
    from customers import Customer

class ATMController:

    def __init__(self, account: IAcct, subject: ISubject):
        self.account = account
        self.subject = subject
        self.authorized_customer: Customer | None = None

    def authorize(self, customer: Customer) -> None:
        if self.authorized_customer is not None:
            self.logout()

        self.authorized_customer = customer
        self.subject.attach(customer)

        print(f"{customer.name} is now authorized.")

    def logout(self) -> None:
        if self.authorized_customer is not None:
            self.subject.detach(self.authorized_customer)

            print(f"{self.authorized_customer.name} has logged out.")

            self.authorized_customer = None

    def handleWithdrawal(self, amount: int) -> None:
        if amount > 0:
            self.account.withdraw(amount)