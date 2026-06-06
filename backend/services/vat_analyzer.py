import os
import json
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

llm = ChatGroq(
    api_key=os.environ["GROQ_API_KEY"],
model="llama-3.3-70b-versatile")

prompt = ChatPromptTemplate.from_template("""
You are a UAE VAT compliance expert. Analyze the following invoice text and extract the details.

UAE VAT rules:
- VAT rate must be exactly 5%
- Every invoice must have a TRN (Tax Registration Number)
- VAT amount must equal exactly 5% of the subtotal
- Invoice must have a date, invoice number, supplier name

Extract and return ONLY a JSON object with these fields:
{{
  "invoice_number": "string or null",
  "supplier_name": "string or null",
  "invoice_date": "string or null",
  "subtotal": number or null,
  "vat_amount": number or null,
  "total": number or null,
  "vat_percentage": number or null,
  "trn_present": true or false,
  "trn_number": "string or null",
  "errors": ["list of error strings"]
}}

For errors, check:
- If VAT % is not 5%, add "Incorrect VAT rate: X%"
- If TRN is missing, add "Missing TRN number"
- If VAT amount does not match 5% of subtotal, add "VAT amount mismatch"
- If invoice number is missing, add "Missing invoice number"
- If date is missing, add "Missing invoice date"

Return ONLY the JSON, no explanation, no markdown.

Invoice text:
{invoice_text}
""")

chain = prompt | llm

def analyze_invoice(invoice_text: str) -> dict:
    try:
        response = chain.invoke({"invoice_text": invoice_text})
        text = response.content.strip()
        # clean any accidental markdown
        text = text.replace("```json", "").replace("```", "").strip()
        result = json.loads(text)
        return result
    except Exception as e:
        return {
            "invoice_number": None,
            "supplier_name": None,
            "invoice_date": None,
            "subtotal": None,
            "vat_amount": None,
            "total": None,
            "vat_percentage": None,
            "trn_present": False,
            "trn_number": None,
            "errors": [f"Analysis failed: {str(e)}"]
        }