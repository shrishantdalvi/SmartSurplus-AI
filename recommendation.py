

def recommend_waste_management(
    food_type,
    food_safe,
    days_to_expiry,
    unit=None,
    cost_per_unit=None,
    selling_price_per_unit=None,
    storage_safe=None,
    hours_since_preparation=None,
   
):

    recommendations = []

    # 1. Food safety check
    if food_safe is False:
        return {
            "status": "critical",
            "recommendations": [
                "Do not sell, donate or redistribute this food.",
                "Follow appropriate food disposal procedures."
            ]
        }

    # 2. Cooked food safety check
    if food_type == "Cooked Food":

        if storage_safe is None or hours_since_preparation is None:
            return {
                "status": "needs_information",
                "missing_fields": [
                    "storage_safe",
                    "hours_since_preparation"
                ],
                "recommendations": []
            }

        if not storage_safe:
            return {
                "status": "critical",
                "recommendations": [
                    "Cooked food storage conditions are unsafe.",
                    "Do not sell, donate or redistribute this food."
                ]
            }

    # 3. Expiry check
    if days_to_expiry is None:
        return {
            "status": "needs_information",
            "missing_fields": ["days_to_expiry"],
            "recommendations": []
        }

    if days_to_expiry <= 0:
        return {
            "status": "critical",
            "recommendations": [
                "Food is expired. Do not sell or donate it.",
                "Follow safe disposal procedures."
            ]
        }

    # 4. Pricing information check
    if (
        cost_per_unit is None
        or selling_price_per_unit is None
        or unit is None
    ):
        return {
            "status": "needs_information",
            "missing_fields": [
                "unit",
                "cost_per_unit",
                "selling_price_per_unit"
            ],
            "recommendations": []
        }

    if cost_per_unit <= 0 or selling_price_per_unit <= 0:
        return {
            "status": "invalid_pricing",
            "recommendations": [
                "Please enter valid positive cost and selling prices."
            ]
        }

    if cost_per_unit >= selling_price_per_unit:
        recommendations.append(
            "Your normal selling price is not generating a positive "
            "gross profit. Review your pricing before offering discounts."
        )

    # 5. Dynamic discount rules
    if days_to_expiry == 1:
        discount = 0.30
        minimum_margin = 0.05

    elif days_to_expiry == 2:
        discount = 0.20
        minimum_margin = 0.10

    elif days_to_expiry == 3:
        discount = 0.10
        minimum_margin = 0.15

    else:
        discount = 0.0
        minimum_margin = 0.15

    # 6. Calculate discounted price
    normal_price = selling_price_per_unit

    discounted_price = normal_price * (1 - discount)

    # Minimum price to maintain target gross margin
    minimum_price = cost_per_unit / (1 - minimum_margin)

    # Do not sell below normal price or below cost
    suggested_price = min(
        normal_price,
        max(discounted_price, minimum_price)
    )

    # 7. Calculate actual results
    actual_discount = (
        (normal_price - suggested_price) / normal_price
    ) * 100

    profit = suggested_price - cost_per_unit

    profit_margin = (
        (profit / suggested_price) * 100
    )

    # 8. Generate recommendations
    if days_to_expiry <= 2:
        recommendations.append(
            "Prioritize selling this food before its expiry."
        )

    if actual_discount > 0:
        recommendations.append(
            f"Offer approximately {actual_discount:.2f}% discount "
            "to encourage faster sales."
        )

    else:
        recommendations.append(
            "Maintain the current selling price."
        )

    if minimum_price > normal_price:
        recommendations.append(
            "The desired minimum profit margin cannot be achieved "
            "at the current normal selling price. Avoid further discounts."
        )

    if days_to_expiry >= 4:
        recommendations.append(
            "Monitor demand and stock to prevent future surplus."
        )


    # Alternative waste management strategies

    if days_to_expiry <= 1:

        recommendations.append(
            "Explore immediate donation through eligible NGOs "
            "or food banks, provided food safety requirements are met."
        )

    elif days_to_expiry <= 2:

        recommendations.append(
            "Explore redistribution to nearby outlets or "
            "organizations where demand exists."
        )

    elif days_to_expiry <= 3:

        recommendations.append(
            "Monitor sales and consider promotional offers "
            "to reduce surplus."
        )

    return {
        "status": "success",
        "unit": unit,
        "normal_price": round(normal_price, 2),
        "suggested_price": round(suggested_price, 2),
        "discount_percentage": round(actual_discount, 2),
        "profit_per_unit": round(profit, 2),
        "profit_margin_percentage": round(profit_margin, 2),
        "recommendations": recommendations
    }
