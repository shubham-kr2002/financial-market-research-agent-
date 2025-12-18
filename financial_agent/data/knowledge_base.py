"""
Knowledge Base System for Financial Market Research Agent.
Implements Retrieval-Augmented Generation (RAG) using vector databases.
"""

import os
import hashlib
from typing import List, Dict, Optional, Any, Union
from datetime import datetime
from enum import Enum

try:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain.schema import Document
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    print("Warning: langchain not installed. Install with: pip install langchain")

try:
    from langchain_google_genai import GoogleGenerativeAIEmbeddings
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False
    print("Warning: langchain-google-genai not installed. Install with: pip install langchain-google-genai")

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("Warning: chromadb not installed. Install with: pip install chromadb")

try:
    from pinecone import Pinecone, ServerlessSpec
    PINECONE_AVAILABLE = True
except ImportError:
    PINECONE_AVAILABLE = False
    print("Warning: pinecone not installed. Install with: pip install pinecone-client")

from financial_agent.config import Config


class VectorDBType(Enum):
    """Supported vector database types."""
    CHROMADB = "chromadb"
    PINECONE = "pinecone"


class KnowledgeBaseError(Exception):
    """Custom exception for knowledge base errors."""
    pass


class FinancialKnowledgeBase:
    """
    Knowledge base system using vector databases for RAG.
    Supports ChromaDB (local) and Pinecone (cloud).
    """
    
    def __init__(
        self,
        db_type: VectorDBType = VectorDBType.CHROMADB,
        collection_name: str = "financial_documents",
        embedding_model: str = "models/text-embedding-004",
        persist_directory: str = "./data/chromadb"
    ):
        """
        Initialize the knowledge base.
        
        Args:
            db_type: Type of vector database to use
            collection_name: Name of the collection/index
            embedding_model: Google Gemini embedding model to use
            persist_directory: Directory for ChromaDB persistence
        """
        self.db_type = db_type
        self.collection_name = collection_name
        self.embedding_model = embedding_model
        self.persist_directory = persist_directory
        
        # Initialize embeddings
        if not LANGCHAIN_AVAILABLE:
            raise ImportError(
                "langchain is required. Install with: pip install langchain"
            )
        
        if not GENAI_AVAILABLE:
            raise ImportError(
                "langchain-google-genai is required. Install with: pip install langchain-google-genai"
            )
        
        if not Config.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is required for embeddings")
        
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model=embedding_model,
            google_api_key=Config.GOOGLE_API_KEY
        )
        
        # Initialize vector database
        if db_type == VectorDBType.CHROMADB:
            self._init_chromadb()
        elif db_type == VectorDBType.PINECONE:
            self._init_pinecone()
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""]
        )
    
    def _init_chromadb(self):
        """Initialize ChromaDB client and collection."""
        if not CHROMADB_AVAILABLE:
            raise KnowledgeBaseError(
                "ChromaDB is not installed. Install with: pip install chromadb"
            )
        
        # Create persist directory if it doesn't exist
        os.makedirs(self.persist_directory, exist_ok=True)
        
        # Initialize ChromaDB client
        self.chroma_client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Get or create collection
        self.collection = self.chroma_client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "Financial documents and research"}
        )
        
        print(f"✓ ChromaDB initialized at {self.persist_directory}")
    
    def _init_pinecone(self):
        """Initialize Pinecone client and index."""
        if not PINECONE_AVAILABLE:
            raise KnowledgeBaseError(
                "Pinecone is not installed. Install with: pip install pinecone-client"
            )
        
        if not Config.PINECONE_API_KEY:
            raise ValueError("PINECONE_API_KEY is required for Pinecone")
        
        if not Config.PINECONE_ENVIRONMENT:
            raise ValueError("PINECONE_ENVIRONMENT is required for Pinecone")
        
        # Initialize Pinecone
        self.pc = Pinecone(api_key=Config.PINECONE_API_KEY)
        
        # Check if index exists, create if not
        index_name = Config.PINECONE_INDEX_NAME
        
        if index_name not in [idx.name for idx in self.pc.list_indexes()]:
            print(f"Creating Pinecone index: {index_name}")
            self.pc.create_index(
                name=index_name,
                dimension=Config.PINECONE_DIMENSION,
                metric=Config.PINECONE_METRIC,
                spec=ServerlessSpec(
                    cloud='aws',
                    region=Config.PINECONE_ENVIRONMENT
                )
            )
        
        self.index = self.pc.Index(index_name)
        print(f"✓ Pinecone initialized with index: {index_name}")
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """
        Add documents to the knowledge base.
        
        Args:
            documents: List of document texts
            metadatas: List of metadata dictionaries for each document
            ids: List of document IDs (auto-generated if not provided)
        
        Returns:
            List[str]: Document IDs
        
        Raises:
            KnowledgeBaseError: If adding documents fails
        """
        if not documents:
            raise ValueError("Documents list cannot be empty")
        
        # Generate IDs if not provided
        if ids is None:
            ids = [self._generate_doc_id(doc) for doc in documents]
        
        # Prepare metadatas
        if metadatas is None:
            metadatas = [{"timestamp": datetime.now().isoformat()} for _ in documents]
        else:
            # Add timestamp to existing metadata
            for metadata in metadatas:
                if "timestamp" not in metadata:
                    metadata["timestamp"] = datetime.now().isoformat()
        
        # Split documents into chunks
        chunks = []
        chunk_metadatas = []
        chunk_ids = []
        
        for doc, metadata, doc_id in zip(documents, metadatas, ids):
            doc_chunks = self.text_splitter.split_text(doc)
            
            for i, chunk in enumerate(doc_chunks):
                chunks.append(chunk)
                chunk_metadata = metadata.copy()
                chunk_metadata["chunk_index"] = i
                chunk_metadata["total_chunks"] = len(doc_chunks)
                chunk_metadata["doc_id"] = doc_id
                chunk_metadatas.append(chunk_metadata)
                chunk_ids.append(f"{doc_id}_chunk_{i}")
        
        # Add to vector database
        try:
            if self.db_type == VectorDBType.CHROMADB:
                self._add_to_chromadb(chunks, chunk_metadatas, chunk_ids)
            elif self.db_type == VectorDBType.PINECONE:
                self._add_to_pinecone(chunks, chunk_metadatas, chunk_ids)
            
            print(f"✓ Added {len(documents)} documents ({len(chunks)} chunks) to knowledge base")
            return ids
            
        except Exception as e:
            raise KnowledgeBaseError(f"Failed to add documents: {str(e)}") from e
    
    def _add_to_chromadb(
        self,
        texts: List[str],
        metadatas: List[Dict],
        ids: List[str]
    ):
        """Add documents to ChromaDB."""
        # Generate embeddings
        embeddings = self.embeddings.embed_documents(texts)
        
        # Add to collection
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
    
    def _add_to_pinecone(
        self,
        texts: List[str],
        metadatas: List[Dict],
        ids: List[str]
    ):
        """Add documents to Pinecone."""
        # Generate embeddings
        embeddings = self.embeddings.embed_documents(texts)
        
        # Prepare vectors for Pinecone
        vectors = []
        for id_, embedding, text, metadata in zip(ids, embeddings, texts, metadatas):
            # Pinecone metadata must be JSON serializable
            clean_metadata = self._clean_metadata(metadata)
            clean_metadata["text"] = text[:1000]  # Store truncated text in metadata
            
            vectors.append({
                "id": id_,
                "values": embedding,
                "metadata": clean_metadata
            })
        
        # Upsert to Pinecone in batches
        batch_size = 100
        for i in range(0, len(vectors), batch_size):
            batch = vectors[i:i + batch_size]
            self.index.upsert(vectors=batch)
    
    def search(
        self,
        query: str,
        k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for relevant documents using semantic similarity.
        
        Args:
            query: Search query
            k: Number of results to return
            filter_metadata: Metadata filters (e.g., {"source": "annual_report"})
        
        Returns:
            List[Dict]: Search results with text, metadata, and similarity scores
        """
        try:
            if self.db_type == VectorDBType.CHROMADB:
                return self._search_chromadb(query, k, filter_metadata)
            elif self.db_type == VectorDBType.PINECONE:
                return self._search_pinecone(query, k, filter_metadata)
        except Exception as e:
            raise KnowledgeBaseError(f"Search failed: {str(e)}") from e
    
    def _search_chromadb(
        self,
        query: str,
        k: int,
        filter_metadata: Optional[Dict]
    ) -> List[Dict[str, Any]]:
        """Search ChromaDB."""
        # Generate query embedding
        query_embedding = self.embeddings.embed_query(query)
        
        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            where=filter_metadata
        )
        
        # Format results
        formatted_results = []
        for i in range(len(results["ids"][0])):
            formatted_results.append({
                "id": results["ids"][0][i],
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i] if "distances" in results else None
            })
        
        return formatted_results
    
    def _search_pinecone(
        self,
        query: str,
        k: int,
        filter_metadata: Optional[Dict]
    ) -> List[Dict[str, Any]]:
        """Search Pinecone."""
        # Generate query embedding
        query_embedding = self.embeddings.embed_query(query)
        
        # Search
        results = self.index.query(
            vector=query_embedding,
            top_k=k,
            filter=filter_metadata,
            include_metadata=True
        )
        
        # Format results
        formatted_results = []
        for match in results["matches"]:
            formatted_results.append({
                "id": match["id"],
                "text": match["metadata"].get("text", ""),
                "metadata": match["metadata"],
                "score": match["score"]
            })
        
        return formatted_results
    
    def delete_documents(self, ids: List[str]) -> bool:
        """
        Delete documents from the knowledge base.
        
        Args:
            ids: List of document IDs to delete
        
        Returns:
            bool: True if successful
        """
        try:
            if self.db_type == VectorDBType.CHROMADB:
                # Find all chunks for these document IDs
                chunk_ids = []
                for doc_id in ids:
                    # Query for chunks with matching doc_id in metadata
                    results = self.collection.get(
                        where={"doc_id": doc_id}
                    )
                    chunk_ids.extend(results["ids"])
                
                if chunk_ids:
                    self.collection.delete(ids=chunk_ids)
                
            elif self.db_type == VectorDBType.PINECONE:
                # Delete all chunks for these documents
                for doc_id in ids:
                    self.index.delete(filter={"doc_id": doc_id})
            
            print(f"✓ Deleted {len(ids)} documents from knowledge base")
            return True
            
        except Exception as e:
            raise KnowledgeBaseError(f"Failed to delete documents: {str(e)}") from e
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the knowledge base.
        
        Returns:
            Dict: Statistics including document count, collection info, etc.
        """
        try:
            if self.db_type == VectorDBType.CHROMADB:
                count = self.collection.count()
                return {
                    "database": "ChromaDB",
                    "collection": self.collection_name,
                    "total_chunks": count,
                    "persist_directory": self.persist_directory
                }
            
            elif self.db_type == VectorDBType.PINECONE:
                stats = self.index.describe_index_stats()
                return {
                    "database": "Pinecone",
                    "index": Config.PINECONE_INDEX_NAME,
                    "total_vectors": stats.get("total_vector_count", 0),
                    "dimension": stats.get("dimension", Config.PINECONE_DIMENSION)
                }
        
        except Exception as e:
            raise KnowledgeBaseError(f"Failed to get stats: {str(e)}") from e
    
    def _generate_doc_id(self, text: str) -> str:
        """Generate a unique document ID based on content hash."""
        return hashlib.md5(text.encode()).hexdigest()
    
    def _clean_metadata(self, metadata: Dict) -> Dict:
        """Clean metadata for Pinecone (ensure JSON serializable)."""
        clean = {}
        for key, value in metadata.items():
            if isinstance(value, (str, int, float, bool)):
                clean[key] = value
            else:
                clean[key] = str(value)
        return clean


def create_knowledge_base(
    db_type: str = "chromadb",
    collection_name: str = "financial_documents"
) -> FinancialKnowledgeBase:
    """
    Factory function to create a knowledge base instance.
    
    Args:
        db_type: "chromadb" or "pinecone"
        collection_name: Name of the collection/index
    
    Returns:
        FinancialKnowledgeBase: Initialized knowledge base
    """
    db_type_enum = VectorDBType(db_type.lower())
    
    kb = FinancialKnowledgeBase(
        db_type=db_type_enum,
        collection_name=collection_name
    )
    
    return kb


# Example usage
if __name__ == "__main__":
    print("Testing Financial Knowledge Base")
    print("=" * 80)
    
    try:
        # Create knowledge base (using ChromaDB by default)
        kb = create_knowledge_base(db_type="chromadb")
        
        # Sample financial documents
        documents = [
            """
            Apple Inc. (AAPL) Q4 2024 Earnings Report:
            Revenue: $95.3 billion, up 8% year-over-year
            Net Income: $23.5 billion
            iPhone revenue: $46.2 billion
            Services revenue: $22.3 billion
            The company showed strong performance across all segments.
            """,
            """
            Tesla Inc. (TSLA) announces record production numbers:
            Q4 2024 vehicle deliveries: 485,000 units
            Model Y becomes best-selling vehicle globally
            Energy storage deployments doubled year-over-year
            Company maintains strong profit margins despite price cuts.
            """,
            """
            Federal Reserve maintains interest rates at 5.25-5.50%:
            Decision reflects balanced approach to inflation control
            Economic data shows resilient labor market
            Officials signal potential rate cuts in 2025
            Inflation trending toward 2% target.
            """
        ]
        
        metadatas = [
            {"source": "earnings_report", "company": "AAPL", "date": "2024-11-01"},
            {"source": "press_release", "company": "TSLA", "date": "2024-12-01"},
            {"source": "fed_announcement", "category": "monetary_policy", "date": "2024-12-15"}
        ]
        
        # Add documents
        print("\nAdding documents to knowledge base...")
        doc_ids = kb.add_documents(documents, metadatas)
        print(f"Document IDs: {doc_ids}")
        
        # Get stats
        print("\nKnowledge Base Statistics:")
        stats = kb.get_stats()
        for key, value in stats.items():
            print(f"  {key}: {value}")
        
        # Search
        print("\n" + "=" * 80)
        print("Search: 'What are Tesla's production numbers?'")
        print("=" * 80)
        results = kb.search("What are Tesla's production numbers?", k=2)
        
        for i, result in enumerate(results, 1):
            print(f"\nResult {i}:")
            print(f"Text: {result['text'][:200]}...")
            print(f"Metadata: {result['metadata']}")
            score_key = "distance" if "distance" in result else "score"
            print(f"Score: {result[score_key]}")
        
        # Filtered search
        print("\n" + "=" * 80)
        print("Filtered Search: Only earnings reports")
        print("=" * 80)
        results = kb.search(
            "company financial performance",
            k=2,
            filter_metadata={"source": "earnings_report"}
        )
        
        for i, result in enumerate(results, 1):
            print(f"\nResult {i}:")
            print(f"Company: {result['metadata'].get('company')}")
            print(f"Text: {result['text'][:150]}...")
        
        print("\n" + "=" * 80)
        print("✓ Knowledge Base test completed successfully!")
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("Please ensure GOOGLE_API_KEY is set in your .env file")
    except KnowledgeBaseError as e:
        print(f"\n❌ Knowledge Base Error: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()
