1.from sklearn.feature_extraction.text import TfidfVectorizer

d0 = 'I love machine learning'
d1 = 'I love artificial intelligence'
d2 = 'we love NLP'

corpus = [d0, d1, d2]

tfidf = TfidfVectorizer()

matrix = tfidf.fit_transform(corpus)

words = tfidf.get_feature_names_out()

print("Words:", words)

print("\nTF-IDF matrix (rows = documents):")
print(matrix.toarray().round(3))

print("\nIDF values:")
for word, idf in zip(words, tfidf.idf_):
    print(word, ":", round(idf, 4))

for i, row in enumerate(matrix.toarray()):
    print(f"Doc{i}:", dict(zip(words, row.round(3))))
2.import nltk
from nltk.corpus import wordnet as wn
from nltk.tokenize import word_tokenize

def simple_lesk(word, sentence):
    context = set(w.lower() for w in word_tokenize(sentence))
    best_sense = None
    max_overlap = 0

    for sense in wn.synsets(word):
        signature = set(word_tokenize(sense.definition()))

        for ex in sense.examples():
            signature |= set(word_tokenize(ex))

        overlap = len(context & set(w.lower() for w in signature))

        if overlap > max_overlap:
            max_overlap = overlap
            best_sense = sense

    return best_sense

sentence = "He deposited the cash at the bank near the river after fishing."
result = simple_lesk("bank", sentence)
print("Sense:", result.name())
print("Definition:", result.definition())

sentence = "Ravi withdraw the money in the bank."
result = simple_lesk("bank", sentence)
print("Sense:", result.name())
print("Definition:", result.definition())
3a
from transformers import AutoModelForCausalLM, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("microsoft/DialoGPT-medium")
model = AutoModelForCausalLM.from_pretrained("microsoft/DialoGPT-medium")

model.eval()

print("Chatbot (type 'exit' to quit)")

chat_history = ""

while True:
    user_input = input("You: ")

    if user_input.lower() == "exit":
        break

    chat_history += f"User: {user_input}\nBot:"

    input_ids = tokenizer.encode(chat_history, return_tensors="pt")

    output = model.generate(
        input_ids,
        max_length=input_ids.shape[1] + 50,
        pad_token_id=tokenizer.eos_token_id,
        do_sample=True,
        top_k=50,
        top_p=0.95
    )

    response = tokenizer.decode(output[0], skip_special_tokens=True)

    bot_reply = response.split("Bot:")[-1].strip().split("User:")[0].strip()

    print(f"Bot: {bot_reply}")

    chat_history += f" {bot_reply}\n"
3b
import spacy

nlp = spacy.load("en_core_web_sm")

text = """Apple Inc. is looking at buying a UK-based AI startup for $1 billion.
Tim Cook, the CEO of Apple, said the acquisition will help enhance Siri's intelligence.
The company has previously acquired startups in Canada and Germany."""

doc = nlp(text)

print("Named Entities:")
for ent in doc.ents:
    print(f"{ent.text} -> {ent.label_} ({spacy.explain(ent.label_)})")

print("\nNoun Phrases:")
for chunk in doc.noun_chunks:
    print(chunk.text)
4
import spacy
from nltk.stem import PorterStemmer
from collections import defaultdict

nlp = spacy.load("en_core_web_sm")
stemmer = PorterStemmer()

documents = {
    "doc1": "Information Retrieval is a technique to search relevant documents.",
    "doc2": "Retrieval systems use indexing to improve search efficiency.",
    "doc3": "Search engines use natural language processing to understand queries."
}

def preprocess(text):
    return [stemmer.stem(t.text) for t in nlp(text.lower())
            if t.is_alpha and not t.is_stop]

index = defaultdict(set)

for doc_id, text in documents.items():
    for word in preprocess(text):
        index[word].add(doc_id)

print("Inverted Index:")
for word, ids in index.items():
    print(word, "->", sorted(ids))

def search(query):
    words = preprocess(query)
    if not words:
        return set()
    result = index.get(words[0], set()).copy()
    for word in words[1:]:
        result &= index.get(word, set())
    return result

while True:
    query = input("\nEnter query (or exit): ")
    if query.lower() == "exit":
        break

    results = search(query)

    if results:
        for doc in sorted(results):
            print(doc, ":", documents[doc])
    else:
        print("No documents found.")
5a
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

while True:
    user = input("Ask (or 'exit'): ")

    if user.lower() == "exit":
        break

    print("Bot:", get_answer(user))
5b
from transformers import pipeline

qa_pipeline = pipeline(
    "question-answering",
    model="bert-large-uncased-whole-word-masking-finetuned-squad"
)

context = """Apple Inc. is a multinational technology company headquartered in Cupertino, California. It designs, develops, and sells consumer electronics, computer software, and online services. Its best-known products include the iPhone, iPad, and Mac computers. Apple was founded by Steve Jobs, Steve Wozniak, and Ronald Wayne in 1976."""

questions = [
    "Where is Apple Inc. headquartered?",
    "Who founded Apple?",
    "What are Apple's popular products?"
]

for question in questions:
    result = qa_pipeline(question=question, context=context)
    print(f"Q: {question}\nA: {result['answer']} (Score: {result['score']:.2f})\n")
7
import torch
import math

def positional_encoding(seq_len, d_model):
    P = torch.zeros(seq_len, d_model)

    for pos in range(seq_len):
        for i in range(0, d_model, 2):
            angle = pos / (10000 ** (i / d_model))
            P[pos, i] = math.sin(angle)
            if i + 1 < d_model:
                P[pos, i + 1] = math.cos(angle)

    return P

EMB = {
    "The": torch.tensor([0.2, 0.5, 0.1, 0.7]),
    "cat": torch.tensor([0.3, 0.6, 0.8, 0.1]),
    "sleeps": torch.tensor([0.4, 0.9, 0.2, 0.5])
}

def encode_sentence(tokens):
    X = torch.stack([EMB[t] for t in tokens])
    P = positional_encoding(len(tokens), X.size(1))
    return X, P, X + P

tokens_A = ["The", "cat", "sleeps"]
X_A, P_A, E_A = encode_sentence(tokens_A)

tokens_B = ["sleeps", "The", "cat"]
X_B, P_B, E_B = encode_sentence(tokens_B)

print("Tokens A:", tokens_A)
print("Positional encoding:\n", P_A)
print("Embedding + position:\n", E_A)

print("\nTokens B:", tokens_B)
print("Embedding + position:\n", E_B)
8
import re
from fastcoref import FCoref

text = "Alice met Bob after she left the office. He told her the report was ready, and Alice thanked him."

model = FCoref()
res = model.predict(texts=[text])[0]

print("Clusters:")
clusters = res.get_clusters(as_strings=True)

for c in clusters:
    print(c)

def pick_rep(mentions):
    proper = [m for m in mentions if m.istitle()]
    return max(proper, key=len) if proper else max(mentions, key=len)

resolved = text

for mentions in clusters:
    rep = pick_rep(mentions)
    for m in sorted(set(mentions), key=len, reverse=True):
        if m != rep:
            resolved = re.sub(r"\b" + re.escape(m) + r"\b",
                              rep, resolved, flags=re.IGNORECASE)

print("\nResolved text:\n", resolved)