# Databricks notebook source
# MAGIC %md
# MAGIC # Create schema and volume

# COMMAND ----------

import yaml

with open("../project_config.yml") as f:
    cfg = yaml.safe_load(f)["dev"]

CATALOG = cfg["catalog"]
SCHEMA = cfg["schema"]
VOLUME = cfg["volume"]

# COMMAND ----------

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA}")
spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOG}.{SCHEMA}.{VOLUME}")

# COMMAND ----------

display(spark.sql(f"SHOW SCHEMAS IN {CATALOG}"))
display(spark.sql(f"SHOW VOLUMES IN {CATALOG}.{SCHEMA}"))
