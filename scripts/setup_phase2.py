# Phase 2 Setup Script
# Run this in a new Colab cell to start Phase 2

import os
from google.colab import drive

# Mount drive and navigate to project
drive.mount('/content/drive')
os.chdir('/content/drive/MyDrive/vector-search-service')

print("🚀 Ready for Phase 2!")
print(f"📍 Current directory: {os.getcwd()}")
print("📁 Project files:")

import os
for item in sorted(os.listdir('.')):
    if os.path.isdir(item):
        file_count = len(os.listdir(item))
        print(f"  {item}/  ({file_count} files)")
    else:
        size_kb = os.path.getsize(item) / 1024
        print(f"  {item}  ({size_kb:.1f} KB)")

print("\n🔄 Next: Run Phase 2 notebook to build FAISS index")
