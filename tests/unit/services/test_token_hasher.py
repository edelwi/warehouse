from app.services.token_hasher import TokenHasher


def test_hash_returns_hex_string():
    token_hash = TokenHasher.hash(
        "my-token",
    )

    assert isinstance(token_hash, str)
    assert len(token_hash) == 64


def test_hash_is_deterministic():
    token = "my-token"

    hash1 = TokenHasher.hash(token)
    hash2 = TokenHasher.hash(token)

    assert hash1 == hash2


def test_hash_differs_for_different_tokens():
    hash1 = TokenHasher.hash("token-1")
    hash2 = TokenHasher.hash("token-2")

    assert hash1 != hash2


def test_hash_is_not_equal_to_input():
    token = "my-token"

    assert TokenHasher.hash(token) != token


def test_hash_matches_sha256():
    assert (
        TokenHasher.hash("abc")
        == "ba7816bf8f01cfea414140de5dae2223"
           "b00361a396177a9cb410ff61f20015ad"
    )