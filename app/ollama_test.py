from ollama import Client

client = Client(
    host='ollama:11434'
)

response = client.chat(
    model='qwen2.5:3b',
    messages=[
        {'role': 'user', 'content': 'Hello!'}
    ],
)

print(response.message.content)