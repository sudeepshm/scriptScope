### NLP Lab – Part B (IA2)

Extracted experiment headings and Python code from your PDF.

### Experiment 1: Implement TF-IDF using Python for Text Vectorization in NLP

```python
from sklearn.feature_extraction.text import TfidfVectorizer

# Step 1: Documents
d0 = 'I love machine learning'
d1 = 'I love artificial intelligence'
d2 = 'we love NLP'
corpus = [d0, d1, d2]

# Step 2: Create vectorizer
tfidf = TfidfVectorizer()

# Step 3: Convert text into numbers
matrix = tfidf.fit_transform(corpus)
words = tfidf.get_feature_names_out()

# Step 4: Print results
print("Words:", words)
print("\nTF-IDF matrix:")
print(matrix.toarray().round(3))

print("\nIDF values:")
for word, idf in zip(words, tfidf.idf_):
    print(word, ":", round(idf, 4))

# Optional: TF-IDF per document
for i, row in enumerate(matrix.toarray()):
    print(f"Doc{i}:", dict(zip(words, row.round(3))))
```

### Experiment 2(a): Information Extraction – Named Entity Recognition (NER)

```python
import spacy

# Step 1: Load English model
nlp = spacy.load("en_core_web_sm")

# Step 2: Unstructured text
text = """
Apple Inc. is looking at buying a UK-based AI startup for $1 billion.
Tim Cook, the CEO of Apple, said the acquisition will help enhance Siri's intelligence.
The company has previously acquired startups in Canada and Germany.
"""

# Step 3: Process text
doc = nlp(text)

# Step 4a: Named entities
print("Named Entities:")
for ent in doc.ents:
    print(f"{ent.text} -> {ent.label_} ({spacy.explain(ent.label_)})")

# Step 4b: Noun phrases
print("\nNoun Phrases:")
for chunk in doc.noun_chunks:
    print(chunk.text)
```

### Experiment 2(b): Develop a Simple Chatbot Using GPT-2 / GPT-3 / Gemini

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Step 1: Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained("microsoft/DialoGPT-medium")
model = AutoModelForCausalLM.from_pretrained("microsoft/DialoGPT-medium")
model.eval()

print("Chatbot (type 'exit' to quit)")
chat_history = ""

while True:
    # Step 2: Take user input
    user_input = input("You: ")
    if user_input.lower() == "exit":
        break

    # Step 3: Convert text to token IDs
    chat_history += f"User: {user_input}\nBot:"
    input_ids = tokenizer.encode(chat_history, return_tensors="pt")

    # Step 4: Generate reply
    output = model.generate(
        input_ids,
        max_length=input_ids.shape[1] + 50,
        pad_token_id=tokenizer.eos_token_id,
        do_sample=True,
        top_k=50,
        top_p=0.95
    )

    # Step 5: Decode response
    response = tokenizer.decode(output[0], skip_special_tokens=True)
    bot_reply = response.split("Bot:")[-1].strip().split("User:")[0].strip()
    print(f"Bot: {bot_reply}")

    chat_history += f" {bot_reply}\n"
```

### Experiment 3(a): Design a Question Answering System Using Python – Dictionary-Based QA

```python
# Dictionary-based QA
qa_dict = {
    "nlp": "NLP is Natural Language Processing, which helps computers understand human language.",
    "tokenization": "Tokenization is splitting text into words or sentences.",
    "tf-idf": "TF-IDF is a score that shows how important a word is in a document.",
    "apple": "Apple is a technology company headquartered in Cupertino, California.",
    "stemming": "Stemming cuts a word to its root form, e.g. running -> run."
}

def get_answer(question):
    q = question.lower().strip().rstrip("?")
    for keyword, answer in qa_dict.items():
        if keyword in q:
            return answer
    return "Sorry, I don't know the answer."

questions = [
    "What is NLP?",
    "Explain tokenization",
    "What is TF-IDF?",
    "What is the weather?"
]

for q in questions:
    print("Q:", q)
    print("A:", get_answer(q), "\n")

# Interactive version
while True:
    user = input("Ask (or 'exit'): ")
    if user.lower() == "exit":
        break
    print("Bot:", get_answer(user))
```

### Experiment 3(b): Design a Question Answering System Using Python – Transformer-Based QA

```python
from transformers import pipeline

# Step 1: Load pretrained QA model
qa_pipeline = pipeline(
    "question-answering",
    model="bert-large-uncased-whole-word-masking-finetuned-squad"
)

# Step 2: Context
context = """
Apple Inc. is a multinational technology company headquartered in Cupertino, California.
It designs, develops, and sells consumer electronics, computer software, and online services.
Its best-known products include the iPhone, iPad, and Mac computers.
Apple was founded by Steve Jobs, Steve Wozniak, and Ronald Wayne in 1976.
"""

# Step 3: Questions
questions = [
    "Where is Apple Inc. headquartered?",
    "Who founded Apple?",
    "What are Apple's popular products?"
]

# Step 4: Get answers
for question in questions:
    result = qa_pipeline(question=question, context=context)
    print(f"Q: {question}\nA: {result['answer']} (Score: {result['score']:.2f})\n")
```

### Experiment 4: Design and Implementation of an Information Retrieval System with Indexing, Stop-Word Removal, and Stemming in Python

```python
import spacy
from nltk.stem import PorterStemmer
from collections import defaultdict

nlp = spacy.load("en_core_web_sm")
stemmer = PorterStemmer()

# Step 1: Sample documents
documents = {
    "doc1": "Information Retrieval is a technique to search relevant documents.",
    "doc2": "Retrieval systems use indexing to improve search efficiency.",
    "doc3": "Search engines use natural language processing to understand queries."
}

# Step 2: Preprocessing
def preprocess(text):
    doc = nlp(text.lower())
    return [
        stemmer.stem(token.text)
        for token in doc
        if not token.is_punct and not token.is_stop and token.is_alpha
    ]

# Step 3: Build inverted index
inverted_index = defaultdict(set)

for doc_id, content in documents.items():
    for token in preprocess(content):
        inverted_index[token].add(doc_id)

print("Inverted index:")
for word, ids in inverted_index.items():
    print(word, "->", sorted(ids))

# Step 4: Search function
def search(query):
    matched = None
    for token in preprocess(query):
        docs_with_token = inverted_index.get(token, set())
        if matched is None:
            matched = docs_with_token
        else:
            matched = matched.intersection(docs_with_token)
    return matched if matched else set()

# Step 5: User query loop
while True:
    query = input("\nEnter your search query (or 'exit' to quit): ")
    if query.lower() == "exit":
        break

    results = search(query)

    if results:
        print("Documents matching query:")
        for doc_id in sorted(results):
            print(f"{doc_id}: {documents[doc_id]}")
    else:
        print("No documents found.")
```

### Experiment 5: Positional Encoding – Implement Python Code to Do Positional Encoding in GPT

```python
import torch
import math

# Step 1: Positional encoding function
def positional_encoding(seq_len, d_model):
    pos_enc = torch.zeros(seq_len, d_model)

    for pos in range(seq_len):
        for i in range(0, d_model, 2):
            angle = pos / (10000 ** (i / d_model))
            pos_enc[pos, i] = math.sin(angle)

            if i + 1 < d_model:
                pos_enc[pos, i + 1] = math.cos(angle)

    return pos_enc

# Step 2: Pretend embeddings
EMB = {
    "The": torch.tensor([0.2, 0.5, 0.1, 0.7]),
    "cat": torch.tensor([0.3, 0.6, 0.8, 0.1]),
    "sleeps": torch.tensor([0.4, 0.9, 0.2, 0.5])
}

# Step 3: Embeddings + positional encoding
def encode_sentence(tokens):
    X = torch.stack([EMB[t] for t in tokens])
    P = positional_encoding(seq_len=len(tokens), d_model=X.size(1))
    E = X + P
    return X, P, E

# Step 4: Same words, different order
tokens_A = ["The", "cat", "sleeps"]
X_A, P_A, E_A = encode_sentence(tokens_A)

tokens_B = ["sleeps", "The", "cat"]
X_B, P_B, E_B = encode_sentence(tokens_B)

print("Tokens A:", tokens_A)
print("Positional encoding:\n", P_A)
print("Embedding + position:\n", E_A)

print("\nTokens B:", tokens_B)
print("Embedding + position (order changed):\n", E_B)
```

### Experiment 6: Coreference Resolution with Pretrained Transformers

```python
import re
from fastcoref import FCoref

text = "Alice met Bob after she left the office. He told her the report was ready, and Alice thanked him."

# Step 1: Load pretrained model and predict
model = FCoref()
res = model.predict(texts=[text])[0]

# Step 2: Print clusters
print("Clusters:")
for c in res.get_clusters(as_strings=True):
    print(c)

# Step 3: Choose representative mention
def pick_rep(mentions):
    proper = [m for m in mentions if re.match(r"[A-Z].*", m)]
    if proper:
        return max(proper, key=len)
    return max(mentions, key=len)

# Step 4: Replace other mentions
resolved = text

for mentions in res.get_clusters(as_strings=True):
    rep = pick_rep(mentions)

    for m in sorted(set(mentions), key=len, reverse=True):
        if m == rep:
            continue

        pattern = r"\b" + re.escape(m) + r"\b"
        resolved = re.sub(pattern, rep, resolved, flags=re.IGNORECASE)

print("\nResolved text:\n", resolved)
```

### Experiment 7: Perform Text Preprocessing – Tokenization, Stop-Word Removal, Lemmatization, and POS Tagging

```python
import spacy

nlp = spacy.load("en_core_web_sm")

text = "The children were playing in the gardens and the dogs are running faster than cats."
doc = nlp(text)

# 1. Tokenization
tokens = [token.text for token in doc]
print("Tokens:", tokens)

# 2. Stop-word removal
no_stop = [
    token.text for token in doc
    if not token.is_stop and not token.is_punct
]
print("After stop-word removal:", no_stop)

# 3. Lemmatization
print("\nWord -> Lemma")
for token in doc:
    if not token.is_punct:
        print(f"{token.text} -> {token.lemma_}")

# 4. POS tagging
print("\nWord -> POS -> Detailed tag")
for token in doc:
    print(f"{token.text:10} {token.pos_:6} {token.tag_}")
```

Note: The code is transcribed from your uploaded PDF, with formatting and indentation cleaned up.
