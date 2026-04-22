from app.utils.slug import slugify


def test_slugify_basic() -> None:
    assert slugify("Hello World") == "hello-world"


def test_slugify_empty_fallback() -> None:
    assert slugify("@@@") == "item"
