import uuid
from backend.utils import validate_amount


class Expense:

    def __init__(self,date,category,description,amount,expense_id=None):
        self.id = expense_id if expense_id is not None else str(uuid.uuid4())
        self.date= date
        self.category=category
        self.description=description
        self.amount = validate_amount(amount)


    
    def to_dict(self):

        return {
            "id": self.id,
            "date": self.date,
            "category": self.category,
            "description": self.description,
            "amount": self.amount
        }


    @classmethod
    def from_dict(cls, data):

        return cls(
            date=data["date"],
            category=data["category"],
            description=data["description"],
            amount=data["amount"],
            expense_id=data.get("id")
        )