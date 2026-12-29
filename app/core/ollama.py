from ollama import Client


class Ollama():
  def __init__(self, ask_model='qwen2.5:3b', code_model='qwen2.5:3b', ollama_url='ollama:11434'):
    self.ask_model = ask_model
    self.code_model = code_model
    self.ollama_url = ollama_url

    self.client = Client(
        host=ollama_url
    )

  def ask(self, question: str):
    res = self.client.chat(
        model=self.ask_model,
        messages=[
            {'role': 'user', 'content': question}
        ],
    )
    return res.message.content