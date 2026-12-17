from src.helper import load_pdf, download_hugging_face_embeddings, text_split
from langchain_community.vectorstores import Pinecone as PineconeVectorStore
import pinecone
from dotenv import load_dotenv
import os

load_dotenv()

PINECONE_API_KEY = os.getenv('PINECONE_API_KEY')


# Load and process PDFs
extracted_data = load_pdf("./data")
text_chunks = text_split(extracted_data)  # Join list into string
embeddings = download_hugging_face_embeddings()

# Initialize Pinecone
pc = pinecone.Pinecone(api_key=PINECONE_API_KEY)

index_name = "medical-bot"

# Store documents in Pinecone
docsearch = PineconeVectorStore.from_texts(
    texts=[t.page_content for t in text_chunks], 
    embedding=embeddings,
    index_name=index_name,
)

print(" Successfully stored documents in Pinecone!")
