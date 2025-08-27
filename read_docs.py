import os
import sys

# Path to the documents directory
docs_path = r"C:\jazil\Tasks\Tasks_July\MetafyPlumb_Agent\metafyplumb-ai-assistant\src\ai_companion\modules\documents"

# List of files to read
files_to_read = [
    "__init__.py",
    "pdf_manager.py", 
    "document_retriever.py",
    "document_store.py",
    "pdf_processor.py",
    "document_manager.py",
    "product_manager.py"
]

print("📁 Reading document processing files from:")
print(f"   {docs_path}")
print("=" * 80)

for filename in files_to_read:
    filepath = os.path.join(docs_path, filename)
    if os.path.exists(filepath):
        print(f"\n📄 {filename}")
        print("-" * 40)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                print(f"Size: {len(content)} characters")
                print("First 500 characters:")
                print(content[:500])
                if len(content) > 500:
                    print("...")
        except Exception as e:
            print(f"Error reading {filename}: {e}")
    else:
        print(f"\n❌ {filename} - File not found")

print("\n" + "=" * 80)
print("✅ Document reading complete!") 