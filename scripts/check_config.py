from funding_scout.config import load_config

config = load_config()
print(config.catalog)
print(config.full_schema_name)
