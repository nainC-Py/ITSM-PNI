import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
from config import client
from langchain_core.messages import HumanMessage

def clean(text):
    try:
        prompt = f"""
                  You are a professional writing assistant. Your task is to correct any spelling, grammar, punctuation, and formatting errors in the text provided below. DO NOT change the structure, sentence order, or meaning. Maintain bullet points, headings, numbered lists, and original formatting.

                Fix only:
                - Spelling errors
                - Grammar mistakes
                - Punctuation
                - Capitalization
                - Sentence clarity (only if absolutely needed)
                - Formatting issues
                - Unnecessary whitespace
                - Inconsistent terminology
                - Minor stylistic improvements (if they enhance clarity without changing meaning)

                DO NOT:
                - Add or remove information
                - Reorder or restructure content
                - Change the tone or formatting style

                Text to fix:
                ---
                {text}
                ---
                """

        response = client.invoke(prompt)
        summary = "".join(str(item) for item in response.content).strip()
        return summary
    except Exception as e:
        return(f"Failed to generate {e}")


from langchain_core.messages import HumanMessage, SystemMessage

def llm_query(ticket: str) -> str:
    """
    Compresses an insurance domain IT ticket into a semantic-searchable query.
    Prioritizes Short Description, intelligently adds Issue/Fix if context is weak.
    """

    prompt = f"""
You are an expert assistant working on IT incident tickets related to **Policy and Claim Management Applications** in the insurance domain.

Your task is to extract and generalize the **core problem** from the close notes to create a search-optimized query for finding similar incidents.

**Instructions:**
1. Focus ONLY on the **problem/issue** described in the close notes
2. Ignore the resolution/fix details - we only want the problem
3. Make the problem description **broad enough** to catch similar issues but **specific enough** to maintain focus
4. Generalize technical details while preserving the core issue type

**Example transformations:**
- "User John couldn't access Policy ABC123 due to database timeout" → "Database timeout preventing policy access"
- "Application crashed when processing claim for customer XYZ" → "Application crash during claim processing"
- "Login failed for user due to LDAP authentication error" → "LDAP authentication failure preventing login"

❌ DO NOT include:
- User names, policy numbers, or specific identifiers
- Resolution steps or fix details
- Timestamps or dates
- Environment-specific details (unless critical to the problem type)

✍️ Format:
Return a clean, generalized 5 to 10 words description of the **core technical problem only**.

---

Close Notes:
{ticket}
"""

    messages = [
        SystemMessage(content="You compress IT tickets into clean search queries for semantic retrieval."),
        HumanMessage(content=prompt)
    ]

    try:
        response = client.invoke(messages)
        query_result = str(response.content).strip()
        print(f"Generated Query: {query_result}")
        return query_result
    except Exception as e:
        return f"Failed to generate query: {e}"

def summary(incident_text: str) -> str:
    try:
        prompt = f"""
You are a professional ITSM incident analyst assistant. Analyze the following incident note and extract the following details accurately:

1. **Problem** – A concise 1–2 line summary of what the issue was.
2. **Resolution** – A concise 1–2 line summary of how the issue was resolved or handled.
3. **Summary** – A detailed paragraph (5–7 lines) summarizing the entire situation in business-friendly language, combining what happened, who was involved, how it was resolved, and any follow-up context if available. Be descriptive, but do not add any assumptions.

The 

Here is the incident note to analyze:
---
{incident_text}
---
"""
        messages = [
        SystemMessage(content="You summarize IT incidents into a single clear paragraph covering the issue, resolution, and key context for end-user understanding."),
        HumanMessage(content=prompt)
    ]

        response = client.invoke(messages)
        return str(response.content).strip()
    except Exception as e:
        return f"Failed to generate query: {e}"
    
def metadata(row: dict) -> str:
    """
    Concatenate short description with selected metadata.
    """
    fields = [
        f"Close Notes: {row.get('Close notes', '')}"
    ]
    return " | ".join(f for f in fields if f)

        

