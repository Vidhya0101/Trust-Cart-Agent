import pandas as pd

# Load the product dataset
df = pd.read_csv("data/products.csv")


def search_products(query, max_price=None, brand=None):
    """
    Search products by name and optionally filter by maximum price.
    """

    query = query.lower()

    # Search by product name
    results = df[
        df["product_name"]
        .str.lower()
        .str.contains(query, na=False)
    ].copy()

    # If user gives a budget, filter by discounted price
    if max_price is not None:
        results = results[
            results["discounted_price"] <= max_price
        ].copy()
            # Filter by preferred brand
    if brand and brand.lower() != "none":
        results = results[
            results["brand"]
            .fillna("")
            .str.lower()
            .str.contains(brand.lower(), na=False)
        ].copy()
        # Convert rating and price into numbers
    results["product_rating"] = pd.to_numeric(
        results["product_rating"],
        errors="coerce"
    )

    results["discounted_price"] = pd.to_numeric(
        results["discounted_price"],
        errors="coerce"
    )

    # Remove products without a valid price
    results = results.dropna(subset=["discounted_price"])

    # Replace missing ratings with 0
    results["product_rating"] = results["product_rating"].fillna(0)

    # Calculate a simple TrustCart score
    results["trustcart_score"] = (
        results["product_rating"] * 0.7
        + (1 / (results["discounted_price"] + 1)) * 1000 * 0.3
    )

    # Put highest-scoring products first
    results = results.sort_values(
        by="trustcart_score",
        ascending=False
    )

    return results


# Test the search
if __name__ == "__main__":

    search_word = input("What product are you looking for? ")

    budget = input("What is your maximum budget? ")
    brand = input("Do you have a preferred brand? (type none if no preference) ")

    # Convert budget from text to number
    budget = float(budget)

    results = search_products(search_word, budget, brand)

    print("\nProducts found:", len(results))

    print("\nTop 3 recommended products:")

    print(
        results[
            [
                "product_name",
                "brand",
                "retail_price",
                "discounted_price",
                "product_rating",
                "trustcart_score"
            ]
        ].head(3).to_string(index=False)
    )

    if len(results) > 0:

        best = results.iloc[0]

        print("\nTRUSTCART RECOMMENDATION")
        print("-----------------------------")
        print("Product:", best["product_name"])
        print("Brand:", best["brand"])  
        print("Price: ₹", best["discounted_price"])
        print("Rating:", best["product_rating"])
        print("TrustCart Score:", round(best["trustcart_score"], 2))
        # Calculate recommendation confidence
        confidence = min(100, max(0, best["product_rating"] / 5 * 100))

        print(f"Confidence: {confidence:.0f}%")

        print("\nWhy this product?")
        print(
            f"✓ It matches your search for '{search_word}'."
        )
        print(
            f"✓ It costs ₹{best['discounted_price']:.0f}, "
            f"which is within your ₹{budget:.0f} budget."
        )

        if best["product_rating"] > 0:
            print(
                f"✓ It has a {best['product_rating']:.1f}/5 rating."
            )

            print(
            "✓ It received the highest TrustCart score "
            "among the matching products."
            )

        else:
            print("\nNo matching products found.")
            print("Try increasing your budget or changing the brand.")
