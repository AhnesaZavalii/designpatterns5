from interfaces import IAcct, ISubject, IObserver

class Account(IAcct, ISubject):

    def __init__(self, balance: int = 0):
        if balance < 0:
            raise ValueError("The initial balance cannot be negative.")

        self.balance = balance
        self.observers: list[IObserver] = []

    def getBalance(self) -> int:
        return self.balance

    def deposit(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("The deposit amount must be positive.")

        self.balance += amount
        print(f"Money deposited: {amount}")

        self.notify(amount)

    def withdraw(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("The withdrawal amount must be positive.")

        if amount > self.balance:
            raise ValueError("Insufficient funds.")

        self.balance -= amount
        print(f"Money withdrawn: {amount}")

    def attach(self, observer: IObserver) -> None:
        if observer not in self.observers:
            self.observers.append(observer)
            print("Observer subscribed.")

    def detach(self, observer: IObserver) -> None:
        if observer in self.observers:
            self.observers.remove(observer)
            print("Observer unsubscribed.")

    def notify(self, amount: int) -> None:
        for observer in self.observers.copy():
            observer.update(self, amount)