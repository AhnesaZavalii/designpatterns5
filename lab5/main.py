from account import Account
from atm_controller import ATMController

from customers import (
    WithdrawAllCustomer,
    ReserveCustomer,
    PercentageCustomer,
)

def main():

    account = Account(1000)
    atm = ATMController(account, account)

    customer1 = WithdrawAllCustomer("Zakhar", atm)
    customer2 = ReserveCustomer("Nastya", atm, reserve=200)
    customer3 = PercentageCustomer("Alex", atm, percentage=50)

    print("\n--- First customer ---")

    atm.authorize(customer1)
    account.deposit(500)

    print("Current balance:", account.getBalance())

    atm.logout()

    print("\n--- Second customer ---")

    atm.authorize(customer2)
    account.deposit(500)

    print("Current balance:", account.getBalance())

    atm.logout()

    print("\n--- Third customer ---")

    atm.authorize(customer3)
    account.deposit(1000)

    print("Current balance:", account.getBalance())

    atm.logout()

    print("\nFinal balance:", account.getBalance())


if __name__ == "__main__":
    main()
