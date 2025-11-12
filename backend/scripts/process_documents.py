"""
Script to process documents using Docling for cleaning and extraction.
"""

from pathlib import Path
from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import InputFormat
import json


def process_pdf_with_docling(pdf_path: str, output_path: str):
    """
    Process a PDF using Docling.
    
    Args:
        pdf_path: Path to input PDF
        output_path: Path to output JSON
    """
    converter = DocumentConverter()
    
    # Convert PDF to structured format
    result = converter.convert(pdf_path)
    
    # Extract text content
    text_content = result.document.export_to_text()
    
    # Save processed content
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(text_content)
    
    print(f"Processed: {pdf_path} -> {output_path}")


def main():
    """Main processing function."""
    raw_dir = Path(__file__).parent.parent / "data" / "raw"
    processed_dir = Path(__file__).parent.parent / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    # Process all PDFs in raw directory
    for pdf_file in raw_dir.glob("*.pdf"):
        output_file = processed_dir / f"{pdf_file.stem}.txt"
        process_pdf_with_docling(str(pdf_file), str(output_file))
    
    print("Document processing complete!")


if __name__ == "__main__":
    main()

