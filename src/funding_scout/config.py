"""Configuration for Funding Scout."""

from __future__ import annotations

import yaml
from pydantic import BaseModel, Field


class ProjectConfig(BaseModel):
    catalog: str = Field(..., description="Unity Catalog name")
    db_schema: str = Field(..., description="Schema name", alias="schema")
    volume: str = Field(..., description="Volume name")
    llm_endpoint: str = Field(..., description="LLM endpoint name")
    embedding_endpoint: str = Field(..., description="Embedding endpoint name")
    warehouse_id: str = Field(..., description="Warehouse ID")
    experiment_path: str = Field(..., description="MLflow experiment path")
    lakebase_project_id: str = Field(..., description="Lakebase project ID")
    lakebase_user: str | None = Field(None, description="Optional Lakebase role")
    genie_space_id: str | None = Field(None, description="Genie space ID")
    agent_app_name: str | None = Field(None, description="Databricks App name")
    system_prompt: str = Field(
        "You are a helpful assistant that answers questions about research funding calls.",
        description="Agent system prompt",
    )

    model_config = {"populate_by_name": True}

    @property
    def schema(self) -> str:
        return self.db_schema

    @property
    def full_schema_name(self) -> str:
        return f"{self.catalog}.{self.db_schema}"

    @classmethod
    def from_yaml(cls, config_path: str, env: str = "dev") -> ProjectConfig:
        if env not in ["dev", "acc", "prd"]:
            raise ValueError(f"Invalid environment: {env}")
        with open(config_path) as f:
            data = yaml.safe_load(f)
        if env not in data:
            raise ValueError(f"Environment '{env}' not found in config file")
        return cls(**data[env])


def load_config(config_path: str = "project_config.yml", env: str = "dev") -> ProjectConfig:
    return ProjectConfig.from_yaml(config_path, env)
