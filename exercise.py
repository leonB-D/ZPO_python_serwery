from typing import Optional, List
from abc import ABC, abstractmethod


class Product:
    def __init__(self, _name: str, _price: float):
        i = 0
        n = len(_name)
        has_letters = False
        while i < n and _name[i].isalpha():
            has_letters = True
            i += 1
        if i >= n or not _name[i:].isnumeric() or not has_letters:
            raise ValueError()

        self.name = _name
        self.price = _price

    def __eq__(self, other):
        return self.name == other.name and self.price == other.price

    def __hash__(self):
        return hash((self.name, self.price))


class TooManyProductsFoundError:
    # Reprezentuje wyjątek związany ze znalezieniem zbyt dużej liczby produktów.
    pass


# FIXME: Każada z poniższych klas serwerów powinna posiadać:
#   (1) metodę inicjalizacyjną przyjmującą listę obiektów typu `Product` i ustawiającą atrybut `products` zgodnie z typem reprezentacji produktów na danym serwerze,
#   (2) możliwość odwołania się do atrybutu klasowego `n_max_returned_entries` (typu int) wyrażający maksymalną dopuszczalną liczbę wyników wyszukiwania,
#   (3) możliwość odwołania się do metody `get_entries(self, n_letters)` zwracającą listę produktów spełniających kryterium wyszukiwania

class Server(ABC):
    def __init__(self):
        self.n_max_returned_entries = 5

    @abstractmethod
    def get_entries(self, n_letters):
        pass


class ListServer(Server):
    def __init__(self, _products: List[Product]):
        super().__init__()
        self.products = _products[:]

    def get_entries(self, n_letters) -> List[Product]:
        lst = []
        for p in self.products:
            letters = 0
            numbers = 0
            for c in p.name:
                if letters > n_letters or numbers > 3:
                    break
                if c.isalpha():
                    letters += 1
                else:
                    numbers += 1
            else:
                if (numbers == 2 or numbers == 3) and letters == n_letters:
                    lst.append(p)

        if len(lst) > self.n_max_returned_entries:
            raise TooManyProductsFoundError()

        return sorted(lst, key=lambda x: x.price)


class MapServer(Server):
    def __init__(self, _products: List[Product]):
        super().__init__()
        self.products = {p.name: p for p in _products}

    def get_entries(self, n_letters):
        lst = []
        for name in self.products.keys():
            letters = 0
            numbers = 0
            for c in name:
                if letters > n_letters or numbers > 3:
                    break
                if c.isalpha():
                    letters += 1
                else:
                    numbers += 1
            else:
                if (numbers == 2 or numbers == 3) and letters == n_letters:
                    lst.append(self.products[name])

        if len(lst) > self.n_max_returned_entries:
            raise TooManyProductsFoundError()

        return sorted(lst, key=lambda x: x.price)


class Client:
    def __init__(self, _server: Server):
        self.server = _server

    def get_total_price(self, n_letters: Optional[int]) -> Optional[float]:
        try:
            lst = self.server.get_entries(n_letters)
            if not lst:
                return None

            total = 0
            for p in lst:
                total += p.price
            return total
        except TooManyProductsFoundError:
            return None

