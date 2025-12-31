from json_containers.json_validator import validate_extraction_json
doc = {
    "source_type": "pdf",
    "source_name": "contract_2025.pdf",
    "project": "legal_ai",
    "date_collected": "2025-11-25T23:30:00Z",
    "raw_content": "Article 123 du Code civil...",
    "metadata": {"author": "Ministère de la Justice"}
}

if validate_extraction_json(doc, message_id="abc123"):
    print("✅ JSON valide")
else:
    print("❌ JSON invalide")