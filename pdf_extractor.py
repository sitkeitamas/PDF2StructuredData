import os
import re
import json
import PyPDF2
import pandas as pd
from typing import Dict, List, Optional, Union
from pathlib import Path

class PDFDataExtractor:
    def __init__(self, pdf_path: str):
        """Initialize the PDF extractor with the path to the PDF file."""
        self.pdf_path = pdf_path
        self.text = ""
        self.metadata = {}
        
    def extract_text(self) -> str:
        """Extract text from the PDF file."""
        try:
            with open(self.pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                self.text = ""
                self.metadata = reader.metadata or {}
                
                for page_num in range(len(reader.pages)):
                    page = reader.pages[page_num]
                    self.text += page.extract_text() + "\n\n"
                
                return self.text
        except Exception as e:
            print(f"Error extracting text from PDF: {str(e)}")
            return ""
    
    def extract_metadata(self) -> Dict:
        """Extract metadata from the PDF."""
        if not self.metadata:
            try:
                with open(self.pdf_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    self.metadata = dict(reader.metadata or {})
            except Exception as e:
                print(f"Error extracting metadata: {str(e)}")
        return self.metadata
    
    def extract_tables(self) -> List[pd.DataFrame]:
        """
        Extract tables from the PDF.
        Note: This is a basic implementation. For more complex tables, consider using camelot or tabula.
        """
        if not self.text:
            self.extract_text()
            
        # Simple table extraction by splitting text into lines and then by whitespace
        tables = []
        current_table = []
        
        for line in self.text.split('\n'):
            # Check if line has multiple words separated by multiple spaces
            if '  ' in line.strip():
                # Split by multiple spaces and clean up
                row = [cell.strip() for cell in re.split(r'\s{2,}', line.strip()) if cell.strip()]
                if row:  # If row is not empty
                    current_table.append(row)
            elif current_table:  # End of a table
                if len(current_table) > 1:  # Only add if table has at least 2 rows
                    try:
                        df = pd.DataFrame(current_table[1:], columns=current_table[0])
                        tables.append(df)
                    except Exception as e:
                        print(f"Error creating DataFrame: {str(e)}")
                current_table = []
        
        return tables
    
    def extract_structured_data(self, schema: Optional[Dict] = None) -> Dict:
        """
        Extract structured data based on a provided schema.
        
        Args:
            schema: Dictionary defining the data to extract and their patterns
            
        Returns:
            Dictionary containing the extracted data
        """
        if not self.text:
            self.extract_text()
            
        if schema is None:
            # Default schema for common fields
            schema = {
                "email": r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+',
                "phone": r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
                "date": r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',
                "amount": r'\$?\d+(\.\d{1,2})?',
            }
        
        extracted_data = {}
        
        for field, pattern in schema.items():
            matches = re.findall(pattern, self.text)
            if matches:
                extracted_data[field] = matches
        
        return extracted_data
    
    def save_to_file(self, output_path: str, format: str = 'json') -> bool:
        """
        Save extracted data to a file.
        
        Args:
            output_path: Path to save the output file
            format: Output format ('json', 'csv', 'excel')
            
        Returns:
            bool: True if save was successful, False otherwise
        """
        try:
            data = {
                'metadata': self.extract_metadata(),
                'text': self.text,
                'structured_data': self.extract_structured_data()
            }
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            if format.lower() == 'json':
                with open(output_path.with_suffix('.json'), 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            elif format.lower() == 'csv':
                # Save structured data as CSV
                if data['structured_data']:
                    df = pd.DataFrame(data['structured_data'])
                    df.to_csv(output_path.with_suffix('.csv'), index=False)
            elif format.lower() == 'excel':
                # Save structured data as Excel
                if data['structured_data']:
                    df = pd.DataFrame(data['structured_data'])
                    with pd.ExcelWriter(output_path.with_suffix('.xlsx')) as writer:
                        df.to_excel(writer, index=False)
                        
                        # Also save tables if any
                        tables = self.extract_tables()
                        for i, table in enumerate(tables):
                            table.to_excel(writer, sheet_name=f'Table_{i+1}', index=False)
            else:
                print(f"Unsupported format: {format}")
                return False
                
            return True
            
        except Exception as e:
            print(f"Error saving to file: {str(e)}")
            return False


def process_pdf(pdf_path: str, output_dir: str = 'output', format: str = 'json') -> Dict:
    """
    Process a PDF file and extract data.
    
    Args:
        pdf_path: Path to the PDF file
        output_dir: Directory to save output files
        format: Output format ('json', 'csv', 'excel')
        
    Returns:
        Dictionary containing the extracted data
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize extractor
    extractor = PDFDataExtractor(pdf_path)
    
    # Extract text and metadata
    text = extractor.extract_text()
    metadata = extractor.extract_metadata()
    
    # Extract structured data
    structured_data = extractor.extract_structured_data()
    
    # Extract tables
    tables = extractor.extract_tables()
    
    # Prepare result
    result = {
        'metadata': metadata,
        'text': text,
        'structured_data': structured_data,
        'tables_count': len(tables)
    }
    
    # Save to file
    output_filename = os.path.splitext(os.path.basename(pdf_path))[0]
    output_path = os.path.join(output_dir, output_filename)
    extractor.save_to_file(output_path, format)
    
    print(f"Processing complete. Results saved to {output_path}.{format}")
    return result


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Extract data from PDF files.')
    parser.add_argument('pdf_path', type=str, help='Path to the PDF file')
    parser.add_argument('--output-dir', type=str, default='output', help='Output directory')
    parser.add_argument('--format', type=str, default='json', 
                       choices=['json', 'csv', 'excel'], 
                       help='Output format (default: json)')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.pdf_path):
        print(f"Error: File not found: {args.pdf_path}")
    else:
        process_pdf(args.pdf_path, args.output_dir, args.format)
