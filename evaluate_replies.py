import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

def evaluate_reply(client, query, suggested, reference, criteria):
    criteria_list_str = "\n".join([f"- {c}" for c in criteria])
    
    prompt = f"""You are an expert customer service quality auditor. Evaluate the suggested customer support reply against the ground truth reference reply and the required criteria.

Input query:
{query}

Suggested reply to evaluate:
{suggested}

Reference gold-standard reply:
{reference}

Required criteria to check:
{criteria_list_str}

Please rate the suggested reply on these three metrics:
1. Completeness (0-5 points): How well does it answer all parts of the user's query compared to the reference reply?
2. Tone & Professionalism (0-3 points): Is the tone helpful, professional, and clear?
3. Accuracy (0-2 points): Does it avoid hallucinating details or giving incorrect instructions not backed up by the reference?

Also check whether each of the required criteria listed above is met (true or false).

Return your evaluation as a JSON object with this exact structure:
{{
  "completeness_score": integer (0-5),
  "tone_score": integer (0-3),
  "accuracy_score": integer (0-2),
  "criteria_check": {{
    "criteria text 1": true/false,
    "criteria text 2": true/false
  }},
  "explanation": "string explaining the scores and any missed details"
}}"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.0
        )
    )
    return json.loads(response.text.strip())

def main():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set.")
        return

    client = genai.Client(api_key=api_key)

    if not os.path.exists("suggested_replies.json"):
        print("Error: suggested_replies.json not found. Run generate_replies.py first.")
        return

    with open("suggested_replies.json", "r") as f:
        cases = json.load(f)

    evaluation_results = []
    total_percentage = 0.0

    print("=" * 60)
    print("STARTING SYSTEM ACCURACY EVALUATION")
    print("=" * 60)

    for case in cases:
        print(f"\nEvaluating Case {case['id']} ({case['category']})...")
        
        eval_data = evaluate_reply(
            client, 
            case["query"], 
            case["suggested_reply"], 
            case["reference_reply"], 
            case["eval_criteria"]
        )
        
        # Max score is 5 (completeness) + 3 (tone) + 2 (accuracy) = 10 points
        earned_points = eval_data["completeness_score"] + eval_data["tone_score"] + eval_data["accuracy_score"]
        percentage = (earned_points / 10.0) * 100.0
        total_percentage += percentage

        print(f"Subject: {case['query'][:50]}...")
        print(f"Scores -> Completeness: {eval_data['completeness_score']}/5 | Tone: {eval_data['tone_score']}/3 | Accuracy: {eval_data['accuracy_score']}/2")
        print(f"Overall Response Score: {percentage:.1f}%")
        print("Criteria Checklist:")
        for criterion, met in eval_data["criteria_check"].items():
            status = "[x] Met" if met else "[ ] Missed"
            print(f"  {status} - {criterion}")
        print(f"Explanation: {eval_data['explanation']}")
        print("-" * 40)

        case_result = case.copy()
        case_result["evaluation"] = {
            "completeness_score": eval_data["completeness_score"],
            "tone_score": eval_data["tone_score"],
            "accuracy_score": eval_data["accuracy_score"],
            "total_score": percentage,
            "criteria_check": eval_data["criteria_check"],
            "explanation": eval_data["explanation"]
        }
        evaluation_results.append(case_result)

    average_score = total_percentage / len(cases)
    
    report = {
        "overall_average_score": average_score,
        "results": evaluation_results
    }

    with open("evaluation_report.json", "w") as f:
        json.dump(report, f, indent=4)

    print("\n" + "=" * 60)
    print(f"EVALUATION COMPLETE - OVERALL SYSTEM ACCURACY: {average_score:.2f}%")
    print("Saved report to evaluation_report.json")
    print("=" * 60)

if __name__ == "__main__":
    main()
