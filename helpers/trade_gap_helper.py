import pandas as pd
import numpy as np 

def classify_product(cmdCode):
    """
    Given the cmdCode aggregates up a level to product based on the first two letters of the cmdCode
    """
    try:
        product = int(str(cmdCode).zfill(6)[:4])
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