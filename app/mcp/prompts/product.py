from fastmcp import FastMCP


def register_product_prompts(mcp: FastMCP) -> None:

    @mcp.prompt()
    def analyze_product(product_id: str) -> str:
        return f"""
        Analyze warehouse product {product_id}.
    
        First inspect the product information and current inventory.
        Then analyze recent stock movements.
    
        Determine whether the product appears to require replenishment.
        Explain the reasoning based on the available warehouse data.
        """