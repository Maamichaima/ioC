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


class Ollama():
  def __init__(self, ask_model='qwen2.5:3b', code_model='qwen2.5:3b', ollama_url='ollama:11434'):
    self.ask_model = ask_model
    self.code_model = code_model
    self.ollama_url = ollama_url

    self.client = Client(
        host=ollama_url
    )

  def ask(self, question: str, context_text: str):
    prompt = f"""You are a helpful coding assistant. Answer the user's question using ONLY the provided code context below. 
    If the answer is not in the code context, say "I couldn't find that in the codebase."

    CODE CONTEXT:
    {context_text}

    USER QUESTION:
    {question}
    """
  
    res = self.client.chat(
        model=self.ask_model,
        messages=[
            {'role': 'user', 'content': question}
        ],
    )
    return res.message.content