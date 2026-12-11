from kinfolk.contracts.items import Item


def test_same_link_gives_same_id():
    a = Item(title="A", link="https://x.com/1", source="s")
    b = Item(title="B", link="https://x.com/1", source="s")
    assert a.id == b.id
