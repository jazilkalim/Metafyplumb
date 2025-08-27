import os
import shutil

# Path to the documents directory
docs_path = r"C:\jazil\Tasks\Tasks_July\MetafyPlumb_Agent\metafyplumb-ai-assistant\src\ai_companion\modules\documents"

# Create a directory to store the files
output_dir = "analyzed_docs"
os.makedirs(output_dir, exist_ok=True)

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

print("📁 Reading and copying document processing files...")

for filename in files_to_read:
    source_path = os.path.join(docs_path, filename)
    dest_path = os.path.join(output_dir, filename)
    
    if os.path.exists(source_path):
        try:
            shutil.copy2(source_path, dest_path)
            print(f"✅ Copied {filename}")
        except Exception as e:
            print(f"❌ Error copying {filename}: {e}")
    else:
        print(f"❌ {filename} - File not found")

print(f"\n📁 Files copied to: {output_dir}")
print("=" * 80)

# Now read and display the content of each file
for filename in files_to_read:
    filepath = os.path.join(output_dir, filename)
    if os.path.exists(filepath):
        print(f"\n📄 {filename}")
        print("=" * 80)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                print(content)
        except Exception as e:
            print(f"Error reading {filename}: {e}")
        print("\n" + "=" * 80) 