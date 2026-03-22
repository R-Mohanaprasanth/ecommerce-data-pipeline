import pandas as pd
import random
from datetime import datetime, timedelta
import os
import traceback



# BigQuery imports
from google.cloud import bigquery
from google.oauth2 import service_account

# ---------------- CONFIG ----------------
DATA_PATH = "./data"
PROJECT_ID = "onyx-yeti-490816-h0"
DATASET_ID = "ecommerce_data"
SERVICE_ACCOUNT_PATH = "config/service_account.json"

# Ensure data folder exists
os.makedirs(DATA_PATH, exist_ok=True)

# ---------------- USERS ----------------
users = []
cities = ["Chennai", "Bangalore", "Mumbai", "Delhi"]

for i in range(1, 101):
    users.append({
        "user_id": i,
        "name": f"user_{i}",
        "city": random.choice(cities),
        "signup_date": datetime.now() - timedelta(days=random.randint(1, 365))
    })

df_users = pd.DataFrame(users)
df_users.to_csv(f"{DATA_PATH}/users.csv", index=False)

# ---------------- PRODUCTS ----------------
products = []
categories = ["Electronics", "Clothing", "Home"]

for i in range(1, 51):
    products.append({
        "product_id": i,
        "product_name": f"product_{i}",
        "category": random.choice(categories),
        "price": random.randint(100, 5000)
    })

df_products = pd.DataFrame(products)
df_products.to_csv(f"{DATA_PATH}/products.csv", index=False)

# ---------------- ORDERS ----------------
orders = []

for i in range(1, 501):
    product_id = random.randint(1, 50)
    quantity = random.randint(1, 5)

    orders.append({
        "order_id": i,
        "user_id": random.randint(1, 100),
        "product_id": product_id,
        "quantity": quantity,
        "order_date": datetime.now() - timedelta(days=random.randint(1, 90))
    })

df_orders = pd.DataFrame(orders)
df_orders.to_csv(f"{DATA_PATH}/orders.csv", index=False)

print("✅ Data generated successfully")

# ---------------- BIGQUERY UPLOAD ----------------

# Load credentials
credentials = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_PATH
)

# Create client
client = bigquery.Client(credentials=credentials, project=PROJECT_ID)

# Function to upload dataframe
def upload_table(df, table_name):
    table_id = f"{PROJECT_ID}.{DATASET_ID}.{table_name}"
    
    job = client.load_table_from_dataframe(
        df, table_id
    )
    job.result()  # Wait for job to complete
    
    print(f"✅ Uploaded {table_name} to BigQuery")

# Upload data
upload_table(df_users, "raw_users")
upload_table(df_products, "raw_products")
upload_table(df_orders, "raw_orders")

print("🚀 Pipeline completed successfully!")
with open("logs.txt", "a") as f:
    f.write(f"Ran at {datetime.now()}\n")

try:
    print("Running pipeline...")
except Exception as e:
    with open("error_log.txt", "a") as f:
        f.write(str(e) + "\n")
        f.write(traceback.format_exc())


# ---------------- RUN SQL TRANSFORMATIONS ----------------

def run_query(query):
    query_job = client.query(query)
    query_job.result()
    print("✅ Query executed")

# Create dim_users
run_query("""
CREATE OR REPLACE TABLE ecommerce_data.dim_users AS
SELECT
    user_id,
    ANY_VALUE(name) AS name,
    ANY_VALUE(city) AS city,
    DATE(ANY_VALUE(signup_date)) AS signup_date
FROM ecommerce_data.raw_users
GROUP BY user_id
""")

# Create dim_products
run_query("""
CREATE OR REPLACE TABLE ecommerce_data.dim_products AS
SELECT
    product_id,
    ANY_VALUE(product_name) AS product_name,
    ANY_VALUE(category) AS category,
    ANY_VALUE(price) AS price
FROM ecommerce_data.raw_products
GROUP BY product_id
""")

# Create dim_date
run_query("""
CREATE OR REPLACE TABLE ecommerce_data.dim_date AS
SELECT DISTINCT
    DATE(order_date) AS date,
    EXTRACT(DAY FROM order_date) AS day,
    EXTRACT(MONTH FROM order_date) AS month,
    EXTRACT(YEAR FROM order_date) AS year
FROM ecommerce_data.raw_orders
""")

# Create fact_sales
run_query("""
CREATE OR REPLACE TABLE ecommerce_data.fact_sales AS
SELECT
    o.order_id,
    o.user_id,
    o.product_id,
    o.quantity,
    p.price,
    (o.quantity * p.price) AS total_price,
    DATE(o.order_date) AS order_date
FROM ecommerce_data.raw_orders o
JOIN ecommerce_data.raw_products p
ON o.product_id = p.product_id
""")

print("🚀 ELT transformation completed!")