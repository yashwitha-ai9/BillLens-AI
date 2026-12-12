def validate_bill(details):
    """Check whether extracted bill details are complete and consistent."""

    checks = []
    warnings = []

    # Check essential fields
    for field, label in [
        ("amount", "Total bill amount"),
        ("units", "Units consumed"),
    ]:
        if details.get(field) is None:
            warnings.append(f"{label} could not be identified.")
        else:
            checks.append(f"{label} extracted successfully.")

    # Check charge components against total amount
    charge_fields = [
        "energy_charges",
        "fixed_charges",
        "other_charges"
    ]

    available = [
        details.get(field) for field in charge_fields
    ]

    if details.get("amount") is not None and all(
        value is not None for value in available
    ):
        component_total = sum(available)
        difference = round(
            details["amount"] - component_total, 2
        )

        if abs(difference) <= 1:
            checks.append(
                "Identified charge components match the bill total."
            )
        else:
            warnings.append(
                f"Charge components differ from the bill total by "
                f"₹{difference:.2f}. Some charges may be missing."
            )
    else:
        warnings.append(
            "Charge reconciliation is incomplete because some "
            "values could not be extracted."
        )

    return {
        "checks": checks,
        "warnings": warnings,
        "status": "Needs review" if warnings else "Passed"
    }