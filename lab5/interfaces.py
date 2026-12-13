from abc import ABC, abstractmethod

class IAcct(ABC):

    @abstractmethod
    def getBalance(self) -> int:
        pass

    @abstractmethod
    def withdraw(self, amount: int) -> None:
        pass

    @abstractmethod
    def deposit(self, amount: int) -> None:
        pass

class IObserver(ABC):

    @abstractmethod
    def update(self, account: IAcct, amount: int) -> None:
        pass

class ISubject(ABC):

    @abstractmethod
    def attach(self, observer: IObserver) -> None:
        pass

    @abstractmethod
    def detach(self, observer: IObserver) -> None:
        pass

    @abstractmethod
    def notify(self, amount: int) -> None:
        pass