from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
import os
from dotenv import load_dotenv

EMBEDDING_MODEL = "all-MiniLM-L6-v2" #'NV-Embed-v2', all-MiniLM-L6-v2, paraphrase-mpnet-base-v2

# Fix paths to work regardless of the current working directory
# Get the directory where the config.py file is located (backend dir)
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)

# Construct absolute paths from the backend directory
CSV_FILE_PATH = os.path.join(BACKEND_DIR, "data", "full_data.csv")
Problem_CSV_FILE_PATH = os.path.join(BACKEND_DIR, "data", "Problem_Data.csv")
RAG_CSV = os.path.join(BACKEND_DIR, "data", "RAG.csv")
SIMILARITY_THRESHOLD = 0.75
CHROMA_COLLECTION_NAME = "it_tickets"
PROBLEM_CHROMA_COLLECTION_NAME = "it_problems"
CHROMA_PERSIST_DIRECTORY = os.path.join(BACKEND_DIR, "data", "chromadb")

load_dotenv()

client = AzureChatOpenAI(
        azure_deployment= os.environ.get("AZURE_DEPLOYMENT_NAME",""),
        api_key= os.environ.get("AZURE_API_KEY",""), # type: ignore
        api_version= os.environ.get("AZURE_API_VERSION",""),
        azure_endpoint= os.environ.get("AZURE_ENDPOINT",""),
        temperature=0.1,
        model= os.environ.get("AZURE_DEPLOYMENT_NAME",""),
        streaming=True,
        )

embeddings = AzureOpenAIEmbeddings(
        azure_deployment= os.environ.get("AZURE_OPENAI_EMBEDDING_DEPLOYMENT",""),
        api_key= os.environ.get("AZURE_API_KEY",""), # type: ignore
        api_version= os.environ.get("AZURE_OPENAI_EMBEDDING_API_VERSION",""),
        azure_endpoint= os.environ.get("AZURE_ENDPOINT",""),
        model= os.environ.get("AZURE_EMBEDDING_DEPLOYMENT_NAME",""),
)
