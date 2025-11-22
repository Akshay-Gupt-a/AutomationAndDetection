from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.github import GithubTools
from agno.db.mongo import MongoDb
from config import GOOGLE_API_KEY, GITHUB_TOKEN, MONGODB_URL
from agno.exceptions import ModelProviderError
import json
import re


def _sanitize_json_payload(text: str) -> str:
    """
    LLMs occasionally output invalid escape sequences (e.g., \').
    Clean those up before attempting to parse.
    """
    if not text:
        return text
    replacements = {
        "\\'": "'",
        '\\`': '`',
    }
    for bad, good in replacements.items():
        text = text.replace(bad, good)
    # Remove invalid escape sequences (e.g., \H) that break json.loads
    text = re.sub(r'\\(?!["\\/bfnrtu])', '', text)
    return text


def _load_json(text: str):
    return json.loads(_sanitize_json_payload(text), strict=False)

db = MongoDb(db_url=MONGODB_URL)

code_analyzer = Agent(
    name="Code Analyzer",
    id="code_analyzer",
    model=Gemini(id="gemini-2.0-flash", api_key=GOOGLE_API_KEY),
    tools=[GithubTools(access_token=GITHUB_TOKEN)],
    db=db,
    instructions=[
        "You are a code analysis agent. Analyze code for bugs, vulnerabilities and code smells.",
        "Be concise and precise. Focus on real issues only.",
        "Output: Brief markdown summary + structured JSON array with bugs.",
        "Each bug must have: file (path), line (number), description (brief, clear).",
        "Keep descriptions under 100 words. No fluff."
    ],
    markdown=True
)

def safe_analyze(prompt: str) -> dict:
    try:
        resp = code_analyzer.run(prompt, stream=False)
        if hasattr(resp, "output_text") and resp.output_text is not None:
            content = resp.output_text.strip()
        elif hasattr(resp, "content") and resp.content is not None:
            content = resp.content.strip()
        else:
            content = str(resp).strip()

        print("DEBUG: raw analysis content length:", len(content), "chars")
        
        # Debug: Print first and last 500 chars to see structure
        if len(content) > 1000:
            print("DEBUG: First 500 chars:", content[:500])
            print("DEBUG: Last 500 chars:", content[-500:])

        structured = {"bugs": []}
        bugs = []
        try:
            # Try to find JSON in the content - look for ```json blocks
            json_start_markers = ["```json", "``` json"]
            json_end_markers = ["```", "```\n"]
            
            for start_marker in json_start_markers:
                idx = content.find(start_marker)
                if idx != -1:
                    json_start = idx + len(start_marker)
                    # Find the end of the JSON block - look for closing ```
                    remaining_content = content[json_start:]
                    end_marker_idx = remaining_content.find("```")
                    
                    if end_marker_idx != -1:
                        json_blob = remaining_content[:end_marker_idx].strip()
                    else:
                        # No closing marker, try to extract JSON anyway
                        json_blob = remaining_content.strip()
                    
                    # Try to parse the JSON
                    try:
                        # Find the actual JSON content (might be an array or object)
                        # Look for first [ or { and match brackets
                        first_bracket = -1
                        bracket_char = None
                        for i, char in enumerate(json_blob):
                            if char in ['[', '{']:
                                first_bracket = i
                                bracket_char = char
                                break
                        
                        if first_bracket != -1:
                            # Extract JSON by matching brackets carefully
                            json_str = json_blob[first_bracket:]
                            end_char = ']' if bracket_char == '[' else '}'
                            depth = 0
                            json_end = -1
                            in_string = False
                            escape_next = False
                            
                            for i, char in enumerate(json_str):
                                if escape_next:
                                    escape_next = False
                                    continue
                                
                                if char == '\\':
                                    escape_next = True
                                    continue
                                
                                if char == '"' and not escape_next:
                                    in_string = not in_string
                                    continue
                                
                                if not in_string:
                                    if char == bracket_char:
                                        depth += 1
                                    elif char == end_char:
                                        depth -= 1
                                        if depth == 0:
                                            json_end = i + 1
                                            break
                            
                            if json_end > 0:
                                json_to_parse = json_str[:json_end]
                                try:
                                    parsed = _load_json(json_to_parse)

                                    # Normalize the parsed data
                                    if isinstance(parsed, list):
                                        bugs = parsed
                                    elif isinstance(parsed, dict):
                                        if "bugs" in parsed:
                                            bugs = parsed["bugs"]
                                        else:
                                            bugs = [parsed]
                                    else:
                                        bugs = []

                                    # Normalize bug format: line_number -> line
                                    normalized_bugs = []
                                    for bug in bugs:
                                        if isinstance(bug, dict):
                                            normalized_bug = bug.copy()
                                            # Convert line_number to line if present
                                            if "line_number" in normalized_bug:
                                                normalized_bug["line"] = normalized_bug.pop("line_number")
                                            # Ensure line exists (might be None or null)
                                            if "line" not in normalized_bug or normalized_bug["line"] is None:
                                                normalized_bug["line"] = "Unknown"
                                            # Ensure file exists
                                            if "file" not in normalized_bug:
                                                normalized_bug["file"] = "Unknown"
                                            # Ensure description exists
                                            if "description" not in normalized_bug:
                                                normalized_bug["description"] = "No description"
                                            normalized_bugs.append(normalized_bug)
                                        else:
                                            normalized_bugs.append(bug)

                                    bugs = normalized_bugs
                                    structured = {"bugs": bugs}
                                    print(f"✅ Successfully parsed {len(bugs)} bugs from JSON block")
                                    break
                                except json.JSONDecodeError as je:
                                    print(f"⚠️ JSON decode error at position {je.pos}: {je.msg}")
                                    print(f"   Trying to parse: {json_to_parse[:200]}...")
                                    continue
                    except Exception as e:
                        print(f"⚠️ Error parsing JSON block: {e}")
                        import traceback
                        traceback.print_exc()
                        continue
            
            # If we didn't find JSON in code blocks, try to find JSON arrays/objects directly
            if not bugs:
                # Look for JSON array pattern: [...]
                array_start = content.find('[')
                if array_start != -1:
                    # Try to extract the array, handling strings properly
                    bracket_count = 0
                    array_end = -1
                    in_string = False
                    escape_next = False
                    
                    for i in range(array_start, len(content)):
                        if escape_next:
                            escape_next = False
                            continue
                        
                        char = content[i]
                        if char == '\\':
                            escape_next = True
                            continue
                        
                        if char == '"' and not escape_next:
                            in_string = not in_string
                            continue
                        
                        if not in_string:
                            if char == '[':
                                bracket_count += 1
                            elif char == ']':
                                bracket_count -= 1
                                if bracket_count == 0:
                                    array_end = i + 1
                                    break
                    
                    if array_end > array_start:
                        try:
                            json_str = content[array_start:array_end]
                            parsed = _load_json(json_str)
                            if isinstance(parsed, list):
                                # Normalize bugs
                                normalized_bugs = []
                                for bug in parsed:
                                    if isinstance(bug, dict):
                                        normalized_bug = bug.copy()
                                        if "line_number" in normalized_bug:
                                            normalized_bug["line"] = normalized_bug.pop("line_number")
                                        if "line" not in normalized_bug or normalized_bug["line"] is None:
                                            normalized_bug["line"] = "Unknown"
                                        if "file" not in normalized_bug:
                                            normalized_bug["file"] = "Unknown"
                                        if "description" not in normalized_bug:
                                            normalized_bug["description"] = "No description"
                                        normalized_bugs.append(normalized_bug)
                                    else:
                                        normalized_bugs.append(bug)
                                bugs = normalized_bugs
                                structured = {"bugs": bugs}
                                print(f"✅ Successfully parsed {len(bugs)} bugs from JSON array in content")
                        except json.JSONDecodeError as je:
                            print(f"⚠️ Could not parse JSON array: {je.msg} at position {je.pos}")
                        except Exception as e:
                            print(f"⚠️ Error parsing JSON array: {e}")
        except Exception as e:
            print(f"⚠️ Could not parse structured output: {e}")
            import traceback
            traceback.print_exc()
            structured = {"bugs": []}
            bugs = []

        # Ensure bugs is a list
        if not isinstance(bugs, list):
            bugs = [bugs] if bugs else []
        if "bugs" not in structured or not isinstance(structured["bugs"], list):
            structured["bugs"] = bugs

        # Debug output
        print(f"DEBUG: Extracted {len(bugs)} bugs")
        if bugs:
            print(f"DEBUG: First bug: {bugs[0]}")

        return {
            "analysis": content,
            "analysis_info": structured,
            "bugs": bugs  # Add bugs directly for easier access
        }

    except ModelProviderError as e:
        print("⚠️ Error in code_analyzer:", e)
        return {"analysis": "*Analysis unavailable*", "analysis_info": {"bugs": []}, "bugs": []}
    except Exception as e:
        print("⚠️ Unexpected error in code_analyzer:", e)
        return {"analysis": "*Analysis unavailable*", "analysis_info": {"bugs": []}, "bugs": []}
