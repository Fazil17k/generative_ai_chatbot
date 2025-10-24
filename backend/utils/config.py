import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # generative_ai_chatbot/backend
load_dotenv(os.path.join(BASE_DIR, ".env"))

OPENAI_API_KEY = "your_openai_api_key_here"
EMBEDDINGS_PROVIDER = "openai"
DATASET_FILE = "data/your_dataset.csv"
VECTORSTORE_PATH = "vectorstore"

# dataset: try to find common dataset filename placed in backend/database
DATA_DIR = os.path.join(BASE_DIR, "database")
# The actual file name in your screenshot looks long; we will try to auto-find a CSV in DATA_DIR
DATASET_FILE = None
for fname in os.listdir(DATA_DIR):
    if fname.lower().endswith(".csv"):
        DATASET_FILE = os.path.join(DATA_DIR, fname)
        break

VECTORSTORE_PATH = os.path.join(BASE_DIR, "database", "vectorstore.faiss")
