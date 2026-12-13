import pandas as pd
import numpy as np 

def trade_gap(country, partners):

    country = country[(country["partnerCode"] != 0) & (country["reporterCode"] != 0)].copy()
    partners = partners[(partners["partnerCode"] != 0) & (partners["reporterCode"] != 0)].copy()

    df = pd.concat([country, partners], ignore_index=True)

    # Exports reported by the exporting country
    exports = df[df["flowCode"] == "X"][
        ["reporterCode", "partnerCode", "cmdCode", "period", "primaryValue"]
    ].rename(columns={
        "reporterCode": "exporter",
        "partnerCode": "importer",
        "primaryValue": "reported_exports"
    })

    # Imports reported by the importing country
    imports = df[df["flowCode"] == "M"][
        ["reporterCode", "partnerCode", "cmdCode", "period", "primaryValue"]
        ].rename(columns={
        "partnerCode": "exporter",
        "reporterCode": "importer",
        "primaryValue": "reported_imports"
    })


    # Match the two reports for each direction, product and year
    trade = exports.merge(imports, on=["exporter", "importer", "cmdCode", "period"], how="outer")

    trade["gap"] = np.log(trade["reported_exports"]) - np.log(trade["reported_imports"])
    trade["gap_abs"] = np.abs(trade["gap"])

    return trade

def trade_gap_majors(country, partners):

    major_partners = [842, 156, 356]  # USA, China, India

    country = country[
        (country["partnerCode"].isin(major_partners)) &
        (country["reporterCode"] != 0)
    ].copy()

    partners = partners[
        (partners["reporterCode"].isin(major_partners)) &
        (partners["partnerCode"] != 0)
    ].copy()

    df = pd.concat([country, partners], ignore_index=True)

    # Exports reported by the exporting country
    exports = df[df["flowCode"] == "X"][
        ["reporterCode", "partnerCode", "cmdCode", "period", "primaryValue"]
    ].rename(columns={
        "reporterCode": "exporter",
        "partnerCode": "importer",
        "primaryValue": "reported_exports"
    })

    # Imports reported by the importing country
    imports = df[df["flowCode"] == "M"][
        ["reporterCode", "partnerCode", "cmdCode", "period", "primaryValue"]
    ].rename(columns={
        "partnerCode": "exporter",
        "reporterCode": "importer",
        "primaryValue": "reported_imports"
    })

    # Match reports by direction, product and year
    trade = exports.merge(
        imports,
        on=["exporter", "importer", "cmdCode", "period"],
        how="outer"
    )

    trade["gap"] = (
        np.log(trade["reported_exports"]) -
        np.log(trade["reported_imports"])
    )

    trade["gap_abs"] = np.abs(trade["gap"])

    return trade