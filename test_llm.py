import json
from openai import OpenAI

with open("config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)

llm = cfg["llm"]
client = OpenAI(api_key=llm["api_key"], base_url=llm["api_base"])

resp = client.chat.completions.create(
    model=llm["model_name"],
    messages=[{"role": "user", "content": "reply only: TEST_OK"}],
    max_tokens=20
)

print(resp.choices[0].message.content)
