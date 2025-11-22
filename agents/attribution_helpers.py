import requests
import os
from dotenv import load_dotenv

load_dotenv()

# You may need to import JSON etc.
GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

def run_github_graphql(query: str, variables: dict = None):
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Content-Type": "application/json"
    }
    body = {"query": query}
    if variables is not None:
        body["variables"] = variables
    resp = requests.post(GITHUB_GRAPHQL_URL, json=body, headers=headers)
    resp.raise_for_status()
    return resp.json()

def blame_for_file(repo_owner: str, repo_name: str, branch: str, file_path: str):
    """
    Runs a GitHub GraphQL blame query for one file on a branch.
    Returns a list of blame ranges, each with commit, author, starting/ending line.
    """
    # Build GraphQL query
    query = """
    query BlameQuery($owner: String!, $repo: String!, $expression: String!, $path: String!) {
      repository(owner: $owner, name: $repo) {
        object(expression: $expression) {
          ... on Commit {
            blame(path: $path) {
              ranges {
                startingLine
                endingLine
                commit {
                  oid
                  committedDate
                  author {
                    name
                    email
                  }
                }
              }
            }
          }
        }
      }
    }
    """
    # expression is like "branch:filename", but for blame you do: "branch"
    expression = f"{branch}"
    variables = {
        "owner": repo_owner,
        "repo": repo_name,
        "expression": expression,
        "path": file_path
    }
    result = run_github_graphql(query, variables)
    # navigate JSON
    try:
        ranges = result["data"]["repository"]["object"]["blame"]["ranges"]
    except (KeyError, TypeError):
        return []
    return ranges

def find_blame_range_for_line(blame_ranges: list, line_number: int):
    """
    Among blame_ranges, find the one covering `line_number`.
    Returns a dict or None.
    """
    for rng in blame_ranges:
        start = rng.get("startingLine")
        end = rng.get("endingLine")
        if start is not None and end is not None:
            if start <= line_number <= end:
                return rng
    return None
