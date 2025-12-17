"""
RAG Pipeline for ITSM Support with Azure OpenAI rate limiting

This module provides a RAG (Retrieval-Augmented Generation) pipeline specifically designed 
for the ITSM-CoPilot application. It uses the RAG_CSV file from config and implements
rate limiting to respect Azure OpenAI's limits (6000 RPM, 1M TPM).

Usage:
    # Initialize the pipeline
    pipeline = RAGPipeline()
    
    # Set up the pipeline (creates or loads embeddings)
    pipeline.setup()
    
    # Ask questions
    answer = pipeline.ask(question="How do I reset my password?")
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import client, embeddings, RAG_CSV
import hashlib
import json
import pandas as pd
import chardet
import time
from pathlib import Path
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain.chains import create_retrieval_chain, create_history_aware_retriever
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.documents import Document
from tqdm import tqdm


def save_vectorstore(vectorstore, cache_dir, cache_name):
    """
    Save the vectorstore to a local directory.
    Note: When loading this vectorstore later, you'll need to set allow_dangerous_deserialization=True
    due to LangChain's security measures.
    """
    path = os.path.join(cache_dir, cache_name)
    vectorstore.save_local(path)
    print(f"✅ Vectorstore saved to {path}")
    return path


def load_vectorstore(cache_dir, cache_name, embeddings):
    path = os.path.join(cache_dir, cache_name)
    if os.path.exists(path):
        print(f"📂 Loading vectorstore from cache: {path}")
        # Allow deserialization since these are our own files
        return FAISS.load_local(path, embeddings, allow_dangerous_deserialization=True)
    else:
        print(f"🚫 No cached vectorstore found at: {path}")
        return None


def load_chat_history(history_dir):
    """Load chat history from the history directory."""
    history_path = os.path.join(history_dir, "chat_history.json")
    if os.path.exists(history_path):
        try:
            with open(history_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ Error loading chat history: {e}")
            return []
    else:
        return []


def detect_encoding(file_path):
    try:
        with open(file_path, 'rb') as f:
            raw_data = f.read(10000)
        result = chardet.detect(raw_data)
        return result['encoding']
    except (ImportError, NameError):
        print("⚠️ chardet package not found. Defaulting to UTF-8.")
        return 'utf-8'
    except Exception as e:
        print(f"⚠️ Error detecting file encoding: {e}")
        return 'utf-8'


def load_csv_with_incident_number(file_path):
    docs = []
    try:
        # Try multiple encoding strategies
        encoding = detect_encoding(file_path)
        
        # List of encodings to try in order
        encodings_to_try = [
            encoding,  # First try detected encoding
            'utf-8-sig',  # UTF-8 with BOM
            'utf-8',
            'latin-1',
            'cp1252',
            'iso-8859-1'
        ]
        
        df = None
        last_error = None
        
        for enc in encodings_to_try:
            if enc is None:
                continue
            try:
                df = pd.read_csv(file_path, encoding=enc)
                print(f"✅ Successfully read CSV with encoding: {enc}")
                break
            except (UnicodeDecodeError, UnicodeError) as e:
                last_error = e
                print(f"⚠️ Failed to read with encoding {enc}: {e}")
                continue
        
        if df is None:
            raise ValueError(f"Could not read CSV with any encoding. Last error: {last_error}")

        if df.empty:
            print(f"⚠️ CSV file '{file_path}' is empty. Skipping.")
            return []

        if "Number_inc" not in df.columns:
            raise ValueError("🚫 'Number' column is missing in the CSV file.")

        for idx, row in df.iterrows():
            text = " | ".join([f"{col}: {row[col]}" for col in df.columns if pd.notna(row[col])])
            metadata = {
                "source": file_path,
                "incident_number": str(row["Number_inc"]),
                "row_index": idx
            }
            docs.append(Document(page_content=text, metadata=metadata))

    except Exception as e:
        print(f"❌ Failed to process CSV '{file_path}': {e}")

    return docs

class RAGPipeline:
    def __init__(self):
        self.llm = client
        self.embeddings = embeddings
        self.cache_dir = "backend/cache"
        self.history_dir = "backend/history"
        self.vectorstore = None
        self.rag_chain = None
        self.rag_csv_path = RAG_CSV
        
        # Rate limits - Azure OpenAI
        self.rpm_limit = 6000  # 6000 requests per minute
        self.tpm_limit = 1000000  # 1M tokens per minute
        
        # Ensure directories exist, including nested cache directory
        os.makedirs("backend/cache", exist_ok=True)
        os.makedirs("backend/cache/cache", exist_ok=True)  # Create the nested cache directory
        os.makedirs(self.history_dir, exist_ok=True)
        
        # Print actual directory paths for debugging
        print(f"Cache directory: {os.path.abspath('backend/cache')}")
        print(f"Cache/cache directory: {os.path.abspath('backend/cache/cache')}")
        
    # Removed hash_file method as we're using a hardcoded cache name now
    
    def rate_limited_embedding(self, chunks):
        """Create embeddings with rate limiting to respect Azure OpenAI limits"""
        # Calculate approximately how many tokens we might be using
        # This is a rough estimate: assume average 4 tokens per word, 5 words per chunk
        results = []
        
        # Process in batches to respect rate limits
        batch_size = 100  # Adjust based on your average document size
        batches = [chunks[i:i + batch_size] for i in range(0, len(chunks), batch_size)]
        
        print(f"Processing {len(chunks)} documents in {len(batches)} batches")
        
        for i, batch in enumerate(tqdm(batches)):
            start_time = time.time()
            
            # Create a FAISS index for this batch
            batch_vectorstore = FAISS.from_documents(batch, self.embeddings)
            
            if i == 0:
                vectorstore = batch_vectorstore
            else:
                vectorstore.merge_from(batch_vectorstore)
            
            # Calculate time to wait to respect rate limits
            elapsed = time.time() - start_time
            
            # Estimate tokens processed (very rough estimate)
            # Assume average document is about 200 tokens
            est_tokens = len(batch) * 200
            
            # Calculate time to wait to respect RPM and TPM
            wait_for_rpm = (60 / self.rpm_limit) * len(batch) - elapsed
            wait_for_tpm = (60 / self.tpm_limit) * est_tokens - elapsed
            wait_time = max(wait_for_rpm, wait_for_tpm, 0)
            
            if wait_time > 0:
                print(f"Rate limiting: waiting {wait_time:.2f}s to respect OpenAI limits")
                time.sleep(wait_time)
        
        return vectorstore

    def check_index_files(self, directory, name):
        """Check if the index files exist in the directory and print their paths."""
        path = os.path.join(directory, name)
        faiss_path = os.path.join(path, "index.faiss")
        pkl_path = os.path.join(path, "index.pkl")
        
        print(f"Checking for index files at:")
        print(f"  FAISS: {os.path.abspath(faiss_path)}")
        print(f"  PKL: {os.path.abspath(pkl_path)}")
        
        faiss_exists = os.path.exists(faiss_path)
        pkl_exists = os.path.exists(pkl_path)
        
        print(f"  FAISS file exists: {faiss_exists}")
        print(f"  PKL file exists: {pkl_exists}")
        
        return faiss_exists and pkl_exists
    
    def setup(self):
        """Set up the RAG pipeline with the RAG CSV file"""
        # Use the provided RAG CSV path or fall back to the one from config
        file_path = self.rag_csv_path
        
        if not file_path or not os.path.exists(file_path):
            try:
                # Try to import from config if the file path wasn't provided
                from config import RAG_CSV
                file_path = RAG_CSV
                print(f"Using RAG CSV from config: {file_path}")
            except (ImportError, AttributeError):
                raise ValueError("RAG CSV file path not provided and couldn't be loaded from config.")
            
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"RAG CSV file not found at: {file_path}")
            
        # Use a hardcoded cache name instead of generating it based on file hash
        cache_name = "cache"
        
        # Check if the index files exist
        print("Checking if index files exist...")
        self.check_index_files("backend/cache", cache_name)
        
        # Try loading vectorstore from correct path based on actual file location
        self.vectorstore = load_vectorstore("backend/cache", cache_name, self.embeddings)

        if not self.vectorstore:
            print(f"Creating new vectorstore for {file_path}")
            docs = load_csv_with_incident_number(file_path)
            if not docs:
                raise ValueError("🚫 No documents loaded from RAG CSV.")

            print(f"Loaded {len(docs)} documents from RAG CSV")
            splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
            chunks = splitter.split_documents(docs)
            print(f"Split into {len(chunks)} chunks")
            
            # Use rate-limited embedding creation
            self.vectorstore = self.rate_limited_embedding(chunks)
            
            # Save the vectorstore permanently with hardcoded name
            save_vectorstore(self.vectorstore, "backend/cache", "cache")
            print("Vectorstore saved permanently as cache")

        base_retriever = self.vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 100})
        
        # Set up the RAG chain with the retriever

        contextualize_prompt = ChatPromptTemplate.from_messages([
            ("system", """Given chat history and latest user question, formulate a comprehensive standalone question 
            that captures all relevant details for searching IT service management tickets.
            
            Pay special attention to:
            1. Names of people who are assigned, requested, or created tickets (e.g., "Ankit Babbar", "John Smith")
            2. Ticket status references (e.g., "open tickets", "closed incidents")
            3. Date ranges or time periods
            4. System names or application references
            5. Issue types or categories

            If the user asks about tickets assigned to someone, explicitly include the assignee's name
            in your reformulation. When reformulating questions about ticket creators, use formats like:
            - "Find tickets assigned to [name]"
            - "Show incidents where [name] is the assignee"
            - "List all tickets submitted by [name]"
            
            Do not answer the question, just reformulate it to ensure optimal search results. 
            Include ALL specific details from the original question, especially names, dates, and systems.
            
            If the original question is already clear and specific, return it as is."""),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}")
        ])

        retriever = create_history_aware_retriever(self.llm, base_retriever, contextualize_prompt)

        qa_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an ITSM Support Assistant that helps with IT Service Management questions. 
            
            The data you have access to contains IT incident records with these key columns:
            - Number_inc: Incident ticket ID
            - Short description_inc: Brief description of the incident
            - Priority_inc: Priority level (1-High to 4-Low)
            - Assigned to_inc: Person assigned to the incident
            - State_inc: Current status (e.g., Closed, In Progress)
            - Assignment group_inc: Team assigned to the incident
            - Configuration item: Related system or application
            - Created Date: When the ticket was opened
            - Resolved Date: When the ticket was resolved
            - Close notes_inc: Resolution details
            - Additional comments_inc: Communication history (may contain who created or requested the ticket)
            - Work notes: Internal technical notes
            - Category/Subcategory: Issue classification
            - Linked Problem No.: Related problem record if any
            - Requested By: The person who requested the ticket
            
            IMPORTANT: When looking for who created or requested a ticket:
            1. Check the "Assigned to_inc" field first
            2. Also look in "Additional comments_inc" which often has creator information
            3. Look for mentions of names followed by "(Additional comments)" in the text
            4. Names may appear in formats like "Firstname Lastname" or "Firstname.Lastname@CN1.com"
            5. If asked about tickets from a specific creator, THOROUGHLY examine all retrieved context
            
            When answering:
            1. Provide clear, concise answers based on the relevant incident data
            2. Always include the incident number (Number_inc) when referencing specific tickets
            3. If asked about common issues, look for patterns in the data
            4. If asked about resolution steps, extract information from Close notes_inc and Work notes
            5. For status inquiries, mention the State_inc and relevant dates
            6. For questions about ticket creators, be thorough in your search through all fields
            
            You're a helpful ITSM assistant. Use the context to provide accurate and relevant answers."""),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
            ("system", "Context: {context}")
        ])

        qa_chain = create_stuff_documents_chain(self.llm, qa_prompt)
        self.rag_chain = create_retrieval_chain(retriever, qa_chain)
    

    def ask(self, question, chat_history=None):
        if chat_history is None:
            chat_history_raw = load_chat_history(self.history_dir)
            chat_history = []

            for msg in chat_history_raw:
                if msg["role"] == "user":
                    chat_history.append(HumanMessage(content=msg["message"]))
                elif msg["role"] == "ai":
                    chat_history.append(AIMessage(content=msg["message"]))

        if self.rag_chain is None:
            raise RuntimeError("RAG pipeline is not set up. Call setup() before ask().")
        
        # Apply rate limiting for the query as well
        start_time = time.time()
        
        response = self.rag_chain.invoke({
            "input": question,
            "chat_history": chat_history
        })

        # Respect rate limits for the query
        elapsed = time.time() - start_time
        est_tokens = len(question) * 2  # Rough estimate
        wait_time = max((60 / self.rpm_limit) - elapsed, 0)
        
        if wait_time > 0:
            time.sleep(wait_time)
            
        answer = response["answer"]
        return answer