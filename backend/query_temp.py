import urllib.request, json, sys

# repo_id must match what was passed to --repo-id during indexing.
# The "codelens_" prefix is only the internal Qdrant collection name.
REPO_ID = "commons_lang"
QUERY   = "where is the StringUtils null-safe comparison implemented?"

payload = {
    "repo_id": REPO_ID,
    "query":   QUERY,
    "token_budget": 4000,
}
data = json.dumps(payload).encode("utf-8")
req  = urllib.request.Request(
    url=f"http://localhost:8000/repositories/{REPO_ID}/query",
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST",
)
try:
    with urllib.request.urlopen(req, timeout=120) as resp:
        result = json.load(resp)
        print(json.dumps(result, indent=2))
except urllib.error.HTTPError as e:
    print("HTTPError", e.code, e.read().decode())
except Exception as e:
    print("Error", e)
