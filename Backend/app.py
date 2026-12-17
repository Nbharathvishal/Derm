import os
from dotenv import load_dotenv
from langchain_community.llms import CTransformers
from langchain.prompts import PromptTemplate
from langchain_core.documents import Document
from src.helper import download_hugging_face_embeddings
from src.prompt import prompt_template
import pinecone

def get_answer_from_medical_bot(user_question):
    # Load environment and initialize components
    load_dotenv()
    PINECONE_API_KEY = os.environ.get("PINECONE_API_KEY")
    
    # Initialize embeddings and Pinecone
    embeddings = download_hugging_face_embeddings()
    query_vector = embeddings.embed_query(user_question)
    
    # Pinecone query
    pc = pinecone.Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index("medical-bot")
    
    query_response = index.query(
        vector=query_vector,
        top_k=2,
        include_metadata=True
    )
    
    # Process documents
    docs = [
        Document(page_content=match['metadata'].get("text", ""))
        for match in query_response['matches']
    ]
    
    # Prepare LLM
    PROMPT = PromptTemplate(
        template=prompt_template,
        input_variables=["context", "question"]
    )
    
    llm = CTransformers(
        model="./model/mistral-7b-instruct-v0.1.Q4_K_M.gguf",
        model_type="mistral",
        config={
            'max_new_tokens': 512,
            'temperature': 0.7,
            'top_p': 0.9,
            'repetition_penalty': 1.1,
            'context_length': 2048
        }
    )
    
    # Generate response
    context = "\n\n".join([doc.page_content for doc in docs])
    prompt = PROMPT.format(context=context, question=user_question)
    return llm(prompt)