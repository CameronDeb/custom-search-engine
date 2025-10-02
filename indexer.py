import os
import json
import re

# --- configuration ---
DATA_DIR = "crawled_data"
INDEX_FILE = "search_index.json"

def create_index():
    inverted_index = {}
    documents = {}

    if not os.path.exists(DATA_DIR):
        print(f"error: data directory '{DATA_DIR}' not found. run crawler.py first.")
        return

    doc_id = 0
    for filename in sorted(os.listdir(DATA_DIR)):
        if filename.endswith(".json"):
            doc_id += 1
            filepath = os.path.join(DATA_DIR, filename)

            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                documents[doc_id] = data['url']
                text = data['text']

                # tokenize and normalize
                words = re.findall(r'\b\w+\b', text.lower())

                for word in set(words): # use set for unique words per document
                    if word not in inverted_index:
                        inverted_index[word] = []
                    inverted_index[word].append(doc_id)

    # save the index and document map
    index_data = {
        'index': inverted_index,
        'documents': documents
    }
    with open(INDEX_FILE, 'w', encoding='utf-8') as f:
        json.dump(index_data, f)

    print(f"indexing complete. processed {len(documents)} documents.")
    print(f"index saved to {INDEX_FILE}.")


if __name__ == "__main__":
    create_index()
