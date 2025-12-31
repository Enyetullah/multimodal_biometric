import os

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
DATABASE = os.environ.get("DATABASE_URL", "sqlite:///data/app.db")

# Fusion defaults (stricter than before; still overridable by env or per-user prefs)
ALPHA = float(os.environ.get("FUSION_ALPHA", 0.7))  # face weight
BETA  = float(os.environ.get("FUSION_BETA", 0.3))   # typing weight
THRESHOLD = float(os.environ.get("FUSION_THRESHOLD", 0.7))  # pass bar
