import pandas as pd

cubes = pd.read_csv("data/cubes.csv")
print(cubes.dtypes)
print(cubes[cubes["price_usd"] <= 30])

