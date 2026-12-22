from ollama import Client

client = Client(
    host='ollama:11434'
)

#chat use case
response = client.chat(
    model='qwen2.5:3b',
    messages=[
        {'role': 'user', 'content': 'Hello!'}
    ],
)
print(response.message.content)

#embed use case
response = client.embed(
    model='all-minilm:l6-v2',
    input='The sky is blue because of Rayleigh scattering',
)
print(response.embeddings)