#!/usr/bin/env bash
# Read-only: lists what exists in the workspace
export DATABRICKS_CONFIG_PROFILE=fs2

echo "== Catalogs"
databricks catalogs list

echo "== SQL warehouses"
databricks warehouses list

echo "== Model serving endpoints"
databricks serving-endpoints list

echo "== Lakebase projects"
databricks postgres list-projects
