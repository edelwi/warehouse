import uuid


async def test_analyze_product_prompt(mcp_client):
    product_id = str(uuid.uuid4())

    result = await mcp_client.get_prompt(
        "analyze_product",
        arguments={
            "product_id": product_id,
        },
    )

    assert len(result.messages) == 1

    message = result.messages[0]

    assert message.role == "user"
    assert product_id in message.content.text
    assert "Analyze warehouse product" in message.content.text