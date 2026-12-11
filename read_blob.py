from io import BytesIO
import pandas as pd
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient
import struct
import pyodbc
from azure.identity import AzureCliCredential
from sqlalchemy import create_engine, text

account_name = "mateusz"
container_name = "raw-data"
blob_name = "produkty.csv"

credential = DefaultAzureCredential()
service = BlobServiceClient(
    account_url=f"https://{account_name}.blob.core.windows.net",
    credential=credential,
)

blob = service.get_blob_client(container=container_name, blob=blob_name)
content = blob.download_blob().readall()
df = pd.read_csv(BytesIO(content), sep=";")
new = {
    "sale_id": 6,
    "product": "Headphones",
    "quantity": 2,
    "price": 120.00,
    "sale_date": "15.01.2025",
}
df = pd.concat([df, pd.DataFrame([new])], ignore_index=True)
print("Pobrane dane:")
print(df)

required_columns = {"sale_id", "product", "quantity", "price", "sale_date"}
missing = required_columns - set(df.columns)

if missing:
    raise ValueError(f"Brakuje kolumn: {sorted(missing)}")

df["sale_id"] = pd.to_numeric(df["sale_id"], errors="coerce")
df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
df["price"] = pd.to_numeric(df["price"], errors="coerce")
df["sale_date"] = pd.to_datetime(df["sale_date"], format= "%d.%m.%Y", errors="coerce")
df["product"] = df["product"].astype("string").str.strip()

clean = df.dropna(subset=list(required_columns))
clean = clean.drop_duplicates(subset=["sale_id"], keep="first")

print("\nDane po oczyszczeniu:")
print(clean)
sql_credential = AzureCliCredential()

def connect_sql():
    token = sql_credential.get_token("https://database.windows.net/.default").token
    token_bytes = token.encode("utf-16-le")
    token_struct = struct.pack(f"<I{len(token_bytes)}s", len(token_bytes), token_bytes)
    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=tcp:projektmateusz.database.windows.net,1433;"
        "DATABASE=etl_sales;"
        "Encrypt=yes;"
        "TrustServerCertificate=no;"
        "Connection Timeout=30;"
    )
    return pyodbc.connect(connection_string, attrs_before={1256: token_struct})


engine = create_engine("mssql+pyodbc://", creator=connect_sql)

try:
    with engine.begin() as conn:
        clean.to_sql(
            "sprzedaz", conn, schema="dbo", if_exists="fail", index=False
        )
        wynik = pd.read_sql_query(text("SELECT * FROM dbo.sprzedaz"), conn)

    print("\nDane zapisane w Azure SQL (etl_sales, dbo.sprzedaz):")
    print(wynik)
finally:
    engine.dispose()