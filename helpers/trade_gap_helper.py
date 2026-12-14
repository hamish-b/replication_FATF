import pandas as pd
import numpy as np 

def classify_product(cmdCode):
    """
    Given the cmdCode aggregates up a level to product based on the first two letters of the cmdCode
    """
    try:
        product = int(str(cmdCode).zfill(6)[:2])
    except (ValueError, TypeError):
        product = pd.NA

    return product


def classify_sector(product):
    """
    Aims to classify the HS 2012 product into one of five sectors used in original paper.
    Sector 1 = Chemicals & Raw Materials
    Sector 2 = Food & Animal Products
    Sector 3 = Machinery & Transport
    Sector 4 = Manufactured Goods
    Sector 5 = Other
    """
    if 25 <= product <= 40 or 44 <= product <= 45 or product == 71:
        return 1
    elif 1 <= product <= 24 or product == 41:
        return 2
    elif 84 <= product <= 89 or product == 93:
        return 3
    elif (42 <= product <= 70) or (72<= product <= 83) or (90 <= product <= 92) or (94 <= product <= 96):
        return 4
    else:
        return 5

def gap_helper(reporter, partners, group):
    keys_r = ["reporterCode_reporter", "partnerCode_reporter", group, "period"]
    keys_p = ["partnerCode_partner", "reporterCode_partner", group, "period"]

    reporter_grouped = reporter.groupby(keys_r, as_index=False)["primaryValue_reporter"].sum()
    partners_grouped = partners.groupby(keys_p, as_index=False)["primaryValue_partner"].sum()

    df = reporter_grouped.merge(partners_grouped, left_on=keys_r, right_on=keys_p, how="inner")
    df["log_primaryValue_reporter"] = np.log(df["primaryValue_reporter"])
    df["log_primaryValue_partner"] = np.log(df["primaryValue_partner"])
    df["gap"] = df["log_primaryValue_reporter"] - df["log_primaryValue_partner"]
    df["gap_abs"] = df["gap"].abs()

    return df

def trade_gap(reporter, partners):

    major_partners = [842, 156, 699]  # USA, China, India

    reporter = reporter[(reporter["partnerCode"].isin(major_partners)) & (reporter["reporterCode"] != 0)].copy()
    partners = partners[(partners["reporterCode"].isin(major_partners)) & (partners["partnerCode"] != 0)].copy()

    # only need the exports from reporter to partner and imports from reporter to partner
    reporter = reporter[reporter["flowCode"] == "X"].copy()
    partners = partners[partners["flowCode"] == "M"].copy()

    reporter = reporter.rename(columns={col: f"{col}_reporter" for col in reporter.columns 
                                        if col not in ["cmdCode", "period"]})

    partners = partners.rename(columns={col: f"{col}_partner" for col in partners.columns
                                        if col not in ["cmdCode", "period"]})

    reporter["product"] = reporter["cmdCode"].apply(classify_product)
    partners["product"] = partners["cmdCode"].apply(classify_product)

    reporter["sector"] = reporter["product"].apply(classify_sector)
    partners["sector"] = partners["product"].apply(classify_sector)

    df_code = gap_helper(reporter, partners, "cmdCode")
    df_product = gap_helper(reporter, partners, "product")
    df_sector = gap_helper(reporter, partners, "sector")

    return df_code, df_product, df_sector