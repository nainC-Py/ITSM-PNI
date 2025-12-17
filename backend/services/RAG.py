import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import client, embeddings, CSV_FILE_PATH, Problem_CSV_FILE_PATH, CHROMA_PERSIST_DIRECTORY
import time
from tqdm import tqdm
# --- MODIFICATION: Import the official CSVLoader ---
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
# Removed: MessagesPlaceholder, HumanMessage, AIMessage - not needed without chat history
from langchain.chains import create_retrieval_chain
# Removed: create_history_aware_retriever - not needed without chat history
from langchain.chains.combine_documents import create_stuff_documents_chain


class ChatHistoryModel:
    """
    RAG model for question-answering using FAISS vector store.
    
    Note: Chat history is NOT persisted due to Pydantic v2 serialization issues.
    The KeyError: '__fields_set__' occurs when LangChain tries to serialize 
    HumanMessage/AIMessage (Pydantic v2 models) in the chat history.
    Each query is treated independently to avoid this issue.
    """
    def __init__(self):
        self.chat_history = []  # Not used in get_data() - kept for backward compatibility
        self.vector_store = None
        self.llm = client
        self.embeddings = embeddings
        self.rag_chain = None

    # --- MODIFICATION: Swapped out the pandas loader for the simpler CSVLoader ---
    def _load_csv_as_documents(self, file_path):
        """Loads a CSV file using the official LangChain CSVLoader."""
        print("Using official CSVLoader...")
        # You can customize this loader with arguments like source_column
        # or csv_args if needed.
        loader = CSVLoader(file_path=file_path, encoding="utf-8")
        return loader.load()
    # --- END OF MODIFICATION ---

    # NOTE: This entire method for batching and RAG setup remains UNCHANGED.
    # It works perfectly with the documents produced by CSVLoader.
    def setup_rag_chain_from_csv(self, file_path, index_path="faiss_index", batch_size=100, delay_seconds=1):
        """
        Loads or creates a vector store, handling large files by batching to avoid API rate limits.
        Also handles Pydantic v1 to v2 migration by rebuilding the index if needed.
        """
        should_rebuild = False
        
        if os.path.exists(index_path):
            print(f"✅ Loading existing vector store from '{index_path}'...")
            try:
                self.vector_store = FAISS.load_local(
                    index_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            except (KeyError, AttributeError) as e:
                # Handle Pydantic v1 to v2 migration issues
                if "__fields_set__" in str(e) or "__pydantic_fields_set__" in str(e):
                    print(f"⚠️ FAISS index was created with older Pydantic version. Rebuilding...")
                    import shutil
                    shutil.rmtree(index_path)
                    should_rebuild = True
                else:
                    raise
        else:
            should_rebuild = True
            
        if should_rebuild or not os.path.exists(index_path):
            print(f"🚫 No existing vector store found. Creating a new one...")
            
            # This call now uses the new _load_csv_as_documents method
            docs = self._load_csv_as_documents(file_path)
            
            if not docs:
                raise ValueError("CSV processing resulted in no documents.")
            
            print(f"🧠 Creating embeddings in batches to respect API limits...")
            
            # --- BATCHING LOGIC (STAYS THE SAME) ---
            first_batch = docs[:batch_size]
            self.vector_store = FAISS.from_documents(first_batch, self.embeddings)
            
            remaining_docs = docs[batch_size:]
            num_batches = len(remaining_docs) // batch_size + (1 if len(remaining_docs) % batch_size else 0)
            
            for i in tqdm(range(num_batches), desc="Embedding Batches"):
                start_index = i * batch_size
                end_index = start_index + batch_size
                batch = remaining_docs[start_index:end_index]
                
                if batch:
                    self.vector_store.add_documents(batch)
                    time.sleep(delay_seconds)
            
            print(f"💾 Saving vector store to '{index_path}' for future use...")
            self.vector_store.save_local(index_path)

        self._build_rag_chain()
        print("\n✅ RAG chain is ready.")

    def _build_rag_chain(self):
        """
        Build the RAG chain WITHOUT chat history to avoid Pydantic v2 serialization issues.
        The MessagesPlaceholder for chat_history causes KeyError: '__fields_set__' errors.
        """
        base_retriever = self.vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 5})
        
        # Simplified prompt without chat history context
        qa_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an IT Ticket assistant for question-answering tasks. Use the following pieces of retrieved context to answer the question. If you don't know the answer, just say that you don't know. If data not available try to Answer from the web solutions precisely.\n\nContext: {context}"),
            ("human", "{input}"),
        ])
        
        # Create chain without history-aware retriever
        document_chain = create_stuff_documents_chain(self.llm, qa_prompt)
        self.rag_chain = create_retrieval_chain(base_retriever, document_chain)

    def get_data(self, question):
        if not self.rag_chain:
            return "Please load documents first using `set_documents()`."
        try:
            # CRITICAL FIX: Don't pass chat_history at all since we removed MessagesPlaceholder
            # The KeyError: '__fields_set__' was caused by MessagesPlaceholder trying to serialize Pydantic v2 models
            response = self.rag_chain.invoke({"input": question})
            
            # Safely extract answer from response
            if isinstance(response, dict):
                answer = response.get("answer", "No answer generated")
            else:
                # If response is not a dict, try to get answer attribute
                answer = getattr(response, "answer", str(response))
            
            # Ensure answer is a string
            if not isinstance(answer, str):
                answer = str(answer)
            
            return answer
        except (AttributeError, KeyError) as e:
            # Handle Pydantic __fields_set__ or dict access errors
            import logging
            logging.error(f"Error accessing response data: {type(e).__name__}: {e}", exc_info=True)
            # Return a user-friendly message
            return "I encountered a technical issue processing your question. Please try again or rephrase your query."
        except Exception as e:
            import logging
            logging.error(f"Error in RAG get_data: {type(e).__name__}: {e}", exc_info=True)
            return f"An error occurred while processing your question: {type(e).__name__}"
    
    # Chat history methods kept for backward compatibility but not used
    def get_chat_history(self):
        """Returns empty list - chat history is not maintained to avoid Pydantic issues"""
        return []
    
    def delete_chat_history(self):
        """No-op - chat history is not maintained"""
        pass
    
if __name__ == "__main__":
    rag_model = ChatHistoryModel()
    rag_model.setup_rag_chain_from_csv(CSV_FILE_PATH, index_path="faiss_index")

    question = "Tickets having PLC Issue"

    # --- START DEBUGGING ---
    print("\n--- DEBUGGING RETRIEVER ---")
    retriever = rag_model.vector_store.as_retriever()
    retrieved_docs = retriever.invoke(question) # Use the full, original question
    
    print(f"Found {len(retrieved_docs)} documents for the query.")
    if not retrieved_docs:
        print("The retriever found NO documents. This is the source of the problem.")
    else:
        # Print the content of each retrieved document
        for i, doc in enumerate(retrieved_docs):
            print(f"\n--- Document {i+1} ---")
            print(doc.page_content)
            print("-" * 20)
    print("--- END DEBUGGING ---\n")
    # --- END DEBUGGING ---

    # Now, run the actual chain
    answer = rag_model.get_data(question)
    print(f"Final Answer: {answer}")