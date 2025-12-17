#LLM Powered Intent Function that decides the intent of a user query and calls the appropriate function
from typing import Dict, Any
from urllib import response
import os
import json
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)
from config import client
from langchain.output_parsers.json import SimpleJsonOutputParser


def intent(user_query: str):
    prompt = f"""You are an expert ITSM system intent classifier. Analyze the following user query and determine the most appropriate function to handle it.

User Query: "{user_query}"
For reference :
If the number starts with INC it is an incident number.
If the number starts with PRB it is a problem number.
Available Functions:
1. find_similarinc
   - Purpose: Find similar incidents based on an incident number
   - Pattern: Queries asking about similar cases to a specific incident
   - Trigger words: "similar to", "like INC", "cases like", "incidents similar to"
   - Examples:
     * "Show me similar incidents to INC12345"
     * "Find cases like INC98765"
     * "What incidents are similar to INC45678"

2. find_similardescription
   - Purpose: Find similar incidents based on user query intent of finding similar incidents
   - Pattern: Queries describing an issue and asking for similar such incidents.
   - Trigger words: "issues with", "problems about", "incidents related to", "cases involving"
   - Examples:
     * "Show me incidents about network connectivity issues"
     * "Find similar cases about printer not working"
     * "What incidents involve password reset problems"

3. find_linkedinc
   - Purpose: Find all incidents linked to a specific problem record
   - Pattern: Queries asking about incidents connected to a problem number
   - Trigger words: "linked to", "connected to PRB", "incidents under", "related to problem"
   - Examples:
     * "Show incidents linked to PRB0040901"
     * "What cases are connected to PRB0040898"
     * "Find all incidents for PRB0040900"

4. incident_details
   - Purpose: Retrieve detailed information about a specific incident
   - Pattern: Queries asking for specific incident information
   - Trigger words: "details of", "information about", "tell me about INC", "what happened in"
   - Examples:
     * "Show me details of INC99688336"
     * "What are the details for INC12345"
     * "Give me information about INC45678"

5. rag_query
   - Purpose: Handle general ITSM queries that don't match other intents
   - Pattern: Conversational queries about ITSM processes, policies, or general information
   - Used when: Query doesn't match any other specific intent patterns
   - Examples:
     * "How long does it take to resolve priority 1 incidents?"
     * "What is the escalation process?"
     * "Tell me about the incident management workflow"

6. no_intent
   - Purpose: Default intent when no other patterns match
   - If the query is not related to Incident Management or is not technical in nature
   - Pattern: Used when the query is too vague or doesn't fit any specific intent

   
If the query is like the user intent is of asking how the process works,or how issues was solved, or how to do something, or if it is a greeting, return rag_query with confidence 0.5.
Required Output Format:
{{
    "intent": "<function_name>",
    "confidence": <float_between_0_and_1>,
    "extracted_params": {{
        "incident_number": "<INC number if present>",
        "problem_number": "<PRB number if present>",
        "description": "<extracted description if present>"
    }},
    "explanation": "<brief explanation of why this intent was chosen>"
}}

Instructions:
1. Analyze the user query carefully
2. Match against the patterns and examples for each function
3. Extract any relevant parameters (incident numbers, problem numbers, descriptions)
4. Return the most appropriate intent with confidence score
5. If no clear match, default to rag_query with lower confidence
6. Include a brief explanation of the decision
7. If the query is not related to Incident Management or is not technical in nature, or is offensive, return no_intent with confidence 0.0
8. If query has Hi, Hello, or Greetings return rag_query with confidence 0.5

Select the most appropriate function and provide the output in the exact JSON format specified above.
"""
    try:
        # Get response from LLM
        response = client.invoke(prompt)
        
        # Parse the response content as JSON
        response_content = str(response.content)
        output_parser = SimpleJsonOutputParser()
        parsed_response = output_parser.parse(response_content)
        function_name = parsed_response.get("intent")
        extracted_params = parsed_response.get("extracted_params", {})
        # Only keep params that are not None or empty
        filtered_params = {k: v for k, v in extracted_params.items() if v not in [None, "", "null"]}
        print("Filtered Params:", filtered_params)
        return {
            "intent": function_name,
            "params": filtered_params
        }

    except Exception as e:
        print(f"Error in intent classification: {e}")
        # Fallback to RAG query with low confidence
        return "no_intent"
if __name__ == "__main__":
    query = input("Enter your Query: ")
    result = intent(query)
    print("\nProcessed Result:")
    print(json.dumps(result, indent=2))