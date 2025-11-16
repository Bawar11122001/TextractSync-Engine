from pathlib import Path
import boto3
from PyPDF2 import PdfReader, PdfWriter
from io import BytesIO

textract = boto3.client('textract')
document_dir = Path('./documents')
document_path = document_dir / 'pdf24_merged.pdf' # Eagle_Invoices_110425 2.pdf , lomanco_1_Scan0001 2.pdf

print("Extracting invoices with AnalyzeExpense...\n")
print(f"Processing: {document_path.name}\n")

reader = PdfReader(document_path)

for page_num in range(len(reader.pages)):
    print(f"{'='*80}") 
    print(f"PAGE {page_num + 1}")
    print(f"{'='*80}\n")
    
    writer = PdfWriter()
    writer.add_page(reader.pages[page_num])
    buffer = BytesIO()
    writer.write(buffer)
    buffer.seek(0)
    
    current_page = buffer.read()
    
    response = textract.analyze_expense(Document={'Bytes': current_page})
    
    fields = {}
    has_other = False
    
    for doc in response['ExpenseDocuments']:
        
        for field in doc.get('SummaryFields', []):
            ftype = field.get('Type', {}).get('Text', '')
            fvalue = field.get('ValueDetection', {}).get('Text', '')
            
            if ftype and fvalue:
                if ftype.upper() == 'OTHER':
                    has_other = True
                else:
                    fields[ftype] = fvalue
        
        if has_other:
            
            queries = [
                {"Text": "What is the PO number?", "Alias": "PO_NUMBER"},
                {"Text": "What is the purchase order number?", "Alias": "PURCHASE_ORDER"},
                {"Text": "What is the customer order number?", "Alias": "CUSTOMER_ORDER"},
                {"Text": "What is the order number?", "Alias": "ORDER_NUMBER"}
            ]
            
            doc_response = textract.analyze_document(
                Document={'Bytes': current_page},
                FeatureTypes=["QUERIES"],
                QueriesConfig={'Queries': queries}
            )
              
            added_values = set()
            
            for block in doc_response.get('Blocks', []):
                if block['BlockType'] == 'QUERY':
                    alias = block.get('Query', {}).get('Alias', 'NO_ALIAS')
                    
                    ans = ''
                    if 'Relationships' in block:
                        for rel in block['Relationships']:
                            if rel['Type'] == 'ANSWER':
                                if rel['Ids']:
                                    ans_id = rel['Ids'][0]
                                    for ans_block in doc_response['Blocks']:
                                        if ans_block['Id'] == ans_id:
                                            ans = ans_block.get('Text', '')
                                            break
                    
                    if ans and ans not in added_values:
                        fields[alias] = ans
                        added_values.add(ans)
        
        print("SUMMARY FIELDS:")
        print("-" * 40)
        for fname, fvalue in fields.items():
            print(f"{fname}: {fvalue}")
        
        print()
        
        line_groups = doc.get('LineItemGroups', [])
        if line_groups:
            print("LINE ITEMS:")
            print("-" * 40)
            
            for group in line_groups:
                for idx, item in enumerate(group.get('LineItems', []), 1):
                    print(f"\nItem {idx}:")
                    for field in item.get('LineItemExpenseFields', []):
                        ftype = field.get('Type', {}).get('Text', '')
                        fvalue = field.get('ValueDetection', {}).get('Text', '')
                        if ftype and fvalue:
                            if ftype.upper() != 'OTHER':
                                print(f"  {ftype}: {fvalue}")
        
        print()