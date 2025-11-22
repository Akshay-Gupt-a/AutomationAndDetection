# patch_reasoning.py

from agno.tools.reasoning import ReasoningTools
from pydantic import ValidationError

_orig_analyze = ReasoningTools.analyze

def patched_analyze(self, *args, **kwargs):
    # Fill defaults for named params if missing
    # Analyze signature might require: session_state, result, title, analysis, etc.
    if "session_state" not in kwargs:
        kwargs["session_state"] = {}
    if "result" not in kwargs:
        kwargs["result"] = ""
    if "title" not in kwargs:
        kwargs["title"] = ""
    if "analysis" not in kwargs:
        kwargs["analysis"] = ""
    try:
        return _orig_analyze(self, *args, **kwargs)
    except (TypeError, ValidationError) as e:
        # Fallback return in case of mismatch errors
        # You might choose a minimal stub structure that Agno expects
        try:
            # Return empty dict or minimal structure
            return {"title": kwargs.get("title", ""),
                    "analysis": "",
                    "result": ""}
        except Exception:
            return {}

# Apply patch
ReasoningTools.analyze = patched_analyze
