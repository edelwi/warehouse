from tests.factories.user import UserFactory


async def test_create_user_factory(
    set_async_session_in_base_sqlalchemy_factory,
):
    user = await UserFactory.create_async()

    assert user.id is not None
    assert user.email.endswith("@example.com")
    assert user.first_name == "John"
    assert user.last_name == "Doe"