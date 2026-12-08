# Databricks notebook source
# MAGIC %md
# MAGIC # Ingest funding calls from all sources into a Delta table

# COMMAND ----------

import os
from dataclasses import asdict
from pathlib import Path

from loguru import logger
from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import StringType, StructField, StructType

from funding_scout.config import load_config
from funding_scout.sources.bmftr import BMFTRSource
from funding_scout.sources.dfg import DFGSource
from funding_scout.sources.eu import EUSource

# COMMAND ----------
# Spark session: inside Databricks, or on the laptop with Databricks Connect

if "DATABRICKS_RUNTIME_VERSION" in os.environ:
    spark = SparkSession.builder.getOrCreate()
    config_path = "../project_config.yml"
else:
    from databricks.connect import DatabricksSession

    spark = DatabricksSession.builder.serverless().getOrCreate()
    config_path = str(Path(__file__).resolve().parent.parent / "project_config.yml")

cfg = load_config(config_path, "dev")
TABLE = f"{cfg.catalog}.{cfg.schema}.funding_calls"

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {cfg.catalog}.{cfg.schema}")
logger.info(f"Target table: {TABLE}")

# COMMAND ----------
# Fetch from every source (add DFG and BMFTR here later)

SOURCES = [EUSource(), DFGSource(), BMFTRSource()]

all_calls = []
for source in SOURCES:
    calls = source.fetch()
    logger.info(f"{source.name}: {len(calls)} calls")
    all_calls.extend(calls)

# COMMAND ----------
# Build the DataFrame and clean it

schema = StructType(
    [
        StructField("call_id", StringType(), True),
        StructField("title", StringType(), True),
        StructField("source", StringType(), True),
        StructField("description", StringType(), True),
        StructField("deadline", StringType(), True),
        StructField("status", StringType(), True),
        StructField("url", StringType(), True),
        StructField("language", StringType(), True),
        StructField("search_term", StringType(), True),
        StructField("ingestion_timestamp", StringType(), True),
    ]
)

raw_df = spark.createDataFrame([asdict(c) for c in all_calls], schema=schema)

clean_df = (
    raw_df.withColumn("deadline", F.to_date("deadline"))
    # our own flag: the API status is not always up to date
    .withColumn("is_open", F.col("deadline") >= F.current_date())
)

# COMMAND ----------
# Write the Delta table

clean_df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    TABLE
)
logger.info(f"Saved {clean_df.count()} rows to {TABLE}")

# COMMAND ----------
# Verify

calls_df = spark.table(TABLE)
calls_df.printSchema()
calls_df.groupBy("source", "status", "is_open").count().show()
calls_df.select("call_id", "title", "deadline", "status").show(5, truncate=50)
