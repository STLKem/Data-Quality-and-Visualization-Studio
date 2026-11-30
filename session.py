import pandas as pd

df_original = pd.read_csv('data/04_duplicates.csv', sep=None) 

df = df_original.copy()

#print()
#print(df.dtypes[df.columns[0]])

def get_columns_types(df):
    arr = [];
    for column in df.columns:
        arr.append([column, str(df.dtypes[column])])
    return arr

#print(get_columns_types(df))

cols_types = [(col, str(dtype)) for col, dtype in df.dtypes.items()]
#print(cols_types)

print(df.describe(include="all"))

smt = [(col, str(dtype)) for col, dtype in df.describe(include="all").items()]
smt2 = df.describe(include="all")
#print(smt2.loc['count'])

#print(df.nunique())

print(df.shape)

print(((df.isna().sum())/df.shape[0]) * 100)

print(df.duplicated().sum())