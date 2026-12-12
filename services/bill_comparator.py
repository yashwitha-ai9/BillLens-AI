
def compare_bill_details(previous, current):
    """Compare extracted details from two electricity bills."""

    result = {}

    fields = ["amount", "units", "billing_days"]

    for field in fields:
        old_value = previous.get(field)
        new_value = current.get(field)

        if old_value is None or new_value is None:
            result[field] = {
                "previous": old_value,
                "current": new_value,
                "difference": None,
                "status": "Insufficient data"
            }
            continue

        difference = round(new_value - old_value, 2)

        if difference > 0:
            status = "Increased"
        elif difference < 0:
            status = "Decreased"
        else:
            status = "Unchanged"

        result[field] = {
            "previous": old_value,
            "current": new_value,
            "difference": difference,
            "status": status
        }

        if field == "amount" and old_value > 0:
            result[field]["percentage_change"] = round(
                (difference / old_value) * 100, 2
            )

    return result


def generate_explanation(comparison):
    """Generate a transparent explanation of the bill changes."""

    amount = comparison["amount"]
    units = comparison["units"]
    days = comparison["billing_days"]

    if amount["difference"] is None:
        return "The bill amounts could not both be identified. Please verify the uploaded bills."

    difference = amount["difference"]

    if difference > 0:
        message = f"Your bill increased by ₹{difference:.2f}."
    elif difference < 0:
        message = f"Your bill decreased by ₹{abs(difference):.2f}."
    else:
        message = "Your bill amount remained unchanged."

    if units["difference"] is not None:
        if units["difference"] > 0:
            message += f" Electricity consumption increased by {units['difference']:.2f} units."
        elif units["difference"] < 0:
            message += f" Electricity consumption decreased by {abs(units['difference']):.2f} units."
        else:
            message += " Electricity consumption remained unchanged."

    if days["difference"] is not None and days["difference"] != 0:
        message += (
            f" The billing period changed by "
            f"{days['difference']:.0f} days."
        )

    message += (
        " These figures show what changed, but do not establish "
        "the exact reason for the bill difference. Tariffs, fixed "
        "charges, taxes and adjustments may also affect the amount."
    )

    return message
