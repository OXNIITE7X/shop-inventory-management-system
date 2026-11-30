class StockError(Exception):
    def __init__(self, message, field="quantity"):
        super().__init__(message)
        self.field = field


class StateConflictError(Exception):
    pass