"""
Document Loader for Financial Market Research Agent.
Handles loading and preprocessing of various document formats.
"""

import os
import re
from typing import List, Dict, Optional, Any
from pathlib import Path
from datetime import datetime

try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("Warning: PyPDF2 not installed. PDF support disabled. Install with: pip install PyPDF2")

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False
    print("Warning: beautifulsoup4 not installed. HTML parsing limited.")

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


class DocumentLoaderError(Exception):
    """Custom exception for document loading errors."""
    pass


class DocumentLoader:
    """
    Loader for various document formats with preprocessing for financial documents.
    """
    
    @staticmethod
    def load_text_file(file_path: str) -> Dict[str, Any]:
        """
        Load a plain text file.
        
        Args:
            file_path: Path to the text file
        
        Returns:
            Dict containing text and metadata
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            return {
                "text": text,
                "metadata": {
                    "source": file_path,
                    "file_name": os.path.basename(file_path),
                    "file_type": "text",
                    "loaded_at": datetime.now().isoformat(),
                    "size_bytes": len(text)
                }
            }
        
        except Exception as e:
            raise DocumentLoaderError(f"Failed to load text file: {str(e)}") from e
    
    @staticmethod
    def load_pdf(file_path: str) -> Dict[str, Any]:
        """
        Load and extract text from a PDF file.
        
        Args:
            file_path: Path to the PDF file
        
        Returns:
            Dict containing text and metadata
        """
        if not PDF_AVAILABLE:
            raise DocumentLoaderError(
                "PDF support not available. Install PyPDF2: pip install PyPDF2"
            )
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        try:
            text_parts = []
            metadata = {
                "source": file_path,
                "file_name": os.path.basename(file_path),
                "file_type": "pdf",
                "loaded_at": datetime.now().isoformat()
            }
            
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                
                # Extract metadata
                metadata["num_pages"] = len(pdf_reader.pages)
                
                # Extract PDF metadata if available
                if pdf_reader.metadata:
                    pdf_info = pdf_reader.metadata
                    if pdf_info.title:
                        metadata["title"] = pdf_info.title
                    if pdf_info.author:
                        metadata["author"] = pdf_info.author
                    if pdf_info.subject:
                        metadata["subject"] = pdf_info.subject
                
                # Extract text from all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    if text.strip():
                        text_parts.append(f"[Page {page_num + 1}]\n{text}")
            
            full_text = "\n\n".join(text_parts)
            metadata["size_bytes"] = len(full_text)
            
            return {
                "text": full_text,
                "metadata": metadata
            }
        
        except Exception as e:
            raise DocumentLoaderError(f"Failed to load PDF: {str(e)}") from e
    
    @staticmethod
    def load_html(file_path: str) -> Dict[str, Any]:
        """
        Load and extract text from an HTML file.
        
        Args:
            file_path: Path to the HTML file
        
        Returns:
            Dict containing text and metadata
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Extract text from HTML
            if BS4_AVAILABLE:
                soup = BeautifulSoup(html_content, 'html.parser')
                
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                
                # Get text
                text = soup.get_text()
                
                # Extract title if available
                title = soup.title.string if soup.title else None
            else:
                # Basic HTML tag removal if BeautifulSoup not available
                text = re.sub('<[^<]+?>', '', html_content)
                title = None
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            metadata = {
                "source": file_path,
                "file_name": os.path.basename(file_path),
                "file_type": "html",
                "loaded_at": datetime.now().isoformat(),
                "size_bytes": len(text)
            }
            
            if title:
                metadata["title"] = title
            
            return {
                "text": text,
                "metadata": metadata
            }
        
        except Exception as e:
            raise DocumentLoaderError(f"Failed to load HTML: {str(e)}") from e
    
    @staticmethod
    def load_from_url(url: str) -> Dict[str, Any]:
        """
        Load and extract text from a URL.
        
        Args:
            url: URL to fetch content from
        
        Returns:
            Dict containing text and metadata
        """
        if not REQUESTS_AVAILABLE:
            raise DocumentLoaderError(
                "URL loading requires requests library. Install with: pip install requests"
            )
        
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            html_content = response.text
            
            # Extract text from HTML
            if BS4_AVAILABLE:
                soup = BeautifulSoup(html_content, 'html.parser')
                
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                
                text = soup.get_text()
                title = soup.title.string if soup.title else None
            else:
                text = re.sub('<[^<]+?>', '', html_content)
                title = None
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            metadata = {
                "source": url,
                "file_type": "url",
                "loaded_at": datetime.now().isoformat(),
                "size_bytes": len(text),
                "status_code": response.status_code
            }
            
            if title:
                metadata["title"] = title
            
            return {
                "text": text,
                "metadata": metadata
            }
        
        except requests.RequestException as e:
            raise DocumentLoaderError(f"Failed to fetch URL: {str(e)}") from e
        except Exception as e:
            raise DocumentLoaderError(f"Failed to process URL content: {str(e)}") from e
    
    @staticmethod
    def load_document(file_path: str) -> Dict[str, Any]:
        """
        Auto-detect and load document based on file extension.
        
        Args:
            file_path: Path to the document
        
        Returns:
            Dict containing text and metadata
        """
        ext = Path(file_path).suffix.lower()
        
        if ext == '.pdf':
            return DocumentLoader.load_pdf(file_path)
        elif ext in ['.html', '.htm']:
            return DocumentLoader.load_html(file_path)
        elif ext in ['.txt', '.md', '.csv']:
            return DocumentLoader.load_text_file(file_path)
        else:
            # Try to load as text
            try:
                return DocumentLoader.load_text_file(file_path)
            except Exception:
                raise DocumentLoaderError(f"Unsupported file type: {ext}")
    
    @staticmethod
    def preprocess_financial_document(text: str) -> str:
        """
        Preprocess financial documents for better embedding quality.
        
        Args:
            text: Raw document text
        
        Returns:
            str: Preprocessed text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove page numbers and headers (common patterns)
        text = re.sub(r'Page \d+ of \d+', '', text)
        text = re.sub(r'\d+\s*\|\s*Page', '', text)
        
        # Normalize currency symbols
        text = text.replace('$', 'USD ')
        text = text.replace('€', 'EUR ')
        text = text.replace('£', 'GBP ')
        
        # Normalize percentage signs (add space)
        text = re.sub(r'(\d+)%', r'\1 percent', text)
        
        # Remove special characters but keep financial notation
        # Keep: periods, commas, parentheses, hyphens
        text = re.sub(r'[^\w\s.,\(\)\-\/:]', '', text)
        
        # Collapse multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()


def load_directory(
    directory_path: str,
    pattern: str = "*",
    recursive: bool = True,
    preprocess: bool = True
) -> List[Dict[str, Any]]:
    """
    Load all documents from a directory.
    
    Args:
        directory_path: Path to the directory
        pattern: File pattern to match (e.g., "*.pdf", "*.txt")
        recursive: Whether to search subdirectories
        preprocess: Whether to preprocess financial documents
    
    Returns:
        List[Dict]: List of documents with text and metadata
    """
    if not os.path.exists(directory_path):
        raise FileNotFoundError(f"Directory not found: {directory_path}")
    
    path = Path(directory_path)
    
    # Find matching files
    if recursive:
        files = list(path.rglob(pattern))
    else:
        files = list(path.glob(pattern))
    
    documents = []
    loader = DocumentLoader()
    
    for file_path in files:
        if file_path.is_file():
            try:
                doc = loader.load_document(str(file_path))
                
                if preprocess:
                    doc["text"] = loader.preprocess_financial_document(doc["text"])
                
                documents.append(doc)
                print(f"✓ Loaded: {file_path.name}")
                
            except Exception as e:
                print(f"✗ Failed to load {file_path.name}: {str(e)}")
                continue
    
    print(f"\nLoaded {len(documents)} documents from {directory_path}")
    return documents


# Example usage
if __name__ == "__main__":
    print("Testing Document Loader")
    print("=" * 80)
    
    loader = DocumentLoader()
    
    # Example: Create a sample text file and load it
    sample_text = """
    Apple Inc. Q4 2024 Financial Results
    
    Revenue: $95.3 billion (up 8% YoY)
    Net Income: $23.5 billion
    Earnings Per Share: $1.46
    
    iPhone revenue increased 6% to $46.2 billion
    Services revenue reached record $22.3 billion
    """
    
    # Save sample file
    os.makedirs("./data/sample_docs", exist_ok=True)
    sample_file = "./data/sample_docs/sample_report.txt"
    
    with open(sample_file, 'w') as f:
        f.write(sample_text)
    
    # Load the file
    print("\nLoading sample document...")
    doc = loader.load_document(sample_file)
    
    print("\nDocument Text:")
    print(doc["text"][:200] + "...")
    
    print("\nMetadata:")
    for key, value in doc["metadata"].items():
        print(f"  {key}: {value}")
    
    print("\nPreprocessed Text:")
    preprocessed = loader.preprocess_financial_document(doc["text"])
    print(preprocessed[:200] + "...")
    
    print("\n" + "=" * 80)
    print("✓ Document Loader test completed!")
