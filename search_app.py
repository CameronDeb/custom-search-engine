from flask import Flask, render_template, request
import json
import re
import os

app = Flask(__name__)

# --- configuration ---
INDEX_FILE = "search_index.json"
search_index = None
documents = None

def load_index():
    global search_index, documents
    if not os.path.exists(INDEX_FILE):
        print(f"error: index file '{INDEX_FILE}' not found. run indexer.py first.")
        return False

    with open(INDEX_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
        search_index = data['index']
        documents = data['documents']
    return True

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    results = []

    if query and search_index:
        query_words = set(re.findall(r'\b\w+\b', query))
        
        # find documents that contain all query words
        doc_ids = []
        if query_words:
            first_word = query_words.pop()
            if first_word in search_index:
                doc_ids = set(search_index[first_word])

            for word in query_words:
                if word in search_index:
                    doc_ids.intersection_update(search_index[word])
                else:
                    doc_ids = set() # word not found, no results
                    break
        
        # get urls for the matching doc_ids
        for doc_id in doc_ids:
            # doc ids in json are strings, need to convert
            url = documents.get(str(doc_id))
            if url:
                 results.append({'url': url, 'title': url.split('/')[-1].replace('_', ' ')})


    return render_template('index.html', results=results, query=query)

if __name__ == "__main__":
    if load_index():
        app.run(debug=True)
    else:
        print("exiting: could not load search index.")
