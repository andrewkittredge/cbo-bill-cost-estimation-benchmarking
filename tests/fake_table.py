from typing import Any


class FakeTable:
    """Stands in for the DynamoDB table of saved models, keeping the items in memory."""

    def __init__(self) -> None:
        """Start with no items."""
        self.items: dict[str, dict[str, Any]] = {}

    def __call__(self) -> "FakeTable":
        """Answer a call to `table()`, whose place this object takes, with itself."""
        return self

    def get_item(self, Key: dict[str, str]) -> dict[str, Any]:
        """Answer as DynamoDB does: the item under 'Item', or nothing."""
        item = self.items.get(Key["id"])
        return {"Item": item} if item else {}

    def put_item(self, Item: dict[str, Any]) -> None:
        """Keep an item under its id, replacing any earlier one."""
        self.items[Item["id"]] = Item

    def scan(self, **_: Any) -> dict[str, Any]:
        """Answer with every item that has a save time, in one page, each cut
        down to the attributes `recent` asks for."""
        listed = ("id", "question", "category", "saved_at")
        items: list[dict[str, Any]] = []
        for item in self.items.values():
            if "saved_at" in item:
                projected = {name: item[name] for name in listed}
                items.append(projected)
        return {"Items": items}
