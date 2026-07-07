import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

# Simple tokenizer and token-overlap matcher to find the best historical email reference
def find_best_match(query, history):
    stopwords = {"hi", "hello", "hey", "a", "an", "the", "and", "or", "but", "is", "are", "was", "were", "to", "for", "in", "on", "at", "of", "from", "with", "i", "we", "you", "your", "our", "my"}
    
    def tokenize(text):
        cleaned = "".join(char for char in text.lower() if char.isalnum() or char.isspace())
        return {word for word in cleaned.split() if word not in stopwords}

    query_tokens = tokenize(query)
    best_match = None
    best_score = -1.0
    
    for item in history:
        hist_tokens = tokenize(item["query"])
        if not query_tokens or not hist_tokens:
            score = 0.0
        else:
            intersection = query_tokens.intersection(hist_tokens)
            union = query_tokens.union(hist_tokens)
            score = len(intersection) / len(union)
        
        if score > best_score:
            best_score = score
            best_match = item
            
    return best_match

def generate_reply(client, query, history_match):
    prompt = f"""You are a customer support agent representing Hiver. 
Write a professional, polite, and direct email reply to the customer query below.

Here is a historical example of a similar query and the correct response we sent:
---
Historical Query: {history_match['query']}
Historical Reply: {history_match['reply']}
---

Now, draft a response for the following new query. Do not copy the historical example word-for-word if facts (like team size, names, dates) differ. Adapt it to the new query's details.

New Query: {query}

Email Reply:"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text.strip()

def main():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set in the environment or .env file.")
        return

    client = genai.Client(api_key=api_key)

    with open("history_dataset.json", "r") as f:
        history = json.load(f)
    
    with open("test_dataset.json", "r") as f:
        test_cases = json.load(f)

    results = []
    print("Starting generation of suggested replies...")

    for case in test_cases:
        print(f"Processing ID: {case['id']} - Subject: {case['subject']}")
        
        match = find_best_match(case["query"], history)
        suggested = generate_reply(client, case["query"], match)
        
        results.append({
            "id": case["id"],
            "category": case["category"],
            "query": case["query"],
            "reference_reply": case["reference_reply"],
            "suggested_reply": suggested,
            "retrieved_history_id": match["id"],
            "eval_criteria": case["eval_criteria"]
        })

    with open("suggested_replies.json", "w") as f:
        json.dump(results, f, indent=4)
        
    print("Saved all generated replies to suggested_replies.json.")

if __name__ == "__main__":
    main()
