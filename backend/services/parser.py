import pandas as pd
import io


def parse_csv(contents: bytes) -> list[dict]:

    df = pd.read_csv(io.BytesIO(contents))

    # Normalize column names
    df.columns = [col.strip().lower() for col in df.columns]

    ############################################
    # HANDLE DATASET 1 (BANK STATEMENT)
    ############################################

    if "transaction details" in df.columns:

        df["transaction_date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

        df["description"] = df["transaction details"]

        # Clean amounts
        if "withdrawal amt" in df.columns:
            df["withdrawal amt"] = (
                df["withdrawal amt"]
                .astype(str)
                .str.replace(",", "")
                .str.strip()
            )

        if "deposit amt" in df.columns:
            df["deposit amt"] = (
                df["deposit amt"]
                .astype(str)
                .str.replace(",", "")
                .str.strip()
            )

        def detect_amount(row):

            deposit = row.get("deposit amt", "")
            withdrawal = row.get("withdrawal amt", "")

            if deposit and deposit != "":
                return float(deposit), "credit"

            if withdrawal and withdrawal != "":
                return float(withdrawal), "debit"

            return 0, "debit"

        df[["amount", "transaction_type"]] = df.apply(
            lambda row: pd.Series(detect_amount(row)),
            axis=1
        )

    ############################################
    # HANDLE DATASET 2 (EXPENSE DATA)
    ############################################

    elif "income/expense" in df.columns:

        df["transaction_date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

        df["description"] = df["note"]

        df["amount"] = (
            df["amount"]
            .astype(str)
            .str.replace(",", "")
        )

        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        ).fillna(0)

        df["transaction_type"] = df[
            "income/expense"
        ].str.lower().apply(
            lambda x: "credit"
            if "income" in x
            else "debit"
        )

    ############################################
    # CLEAN FINAL OUTPUT
    ############################################

    df = df.dropna(
        subset=["transaction_date"]
    )

    df["transaction_date"] = df[
        "transaction_date"
    ].dt.strftime("%Y-%m-%d")

    df["description"] = df[
        "description"
    ].fillna("No description")

    keep = [
        "transaction_date",
        "description",
        "amount",
        "transaction_type"
    ]

    df = df[keep]

    return df.to_dict(orient="records")