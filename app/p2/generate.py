from .retrieval import Retrival
from core.ollama import Ollama

def build_context_text(ret: dict) -> str:
    
    formatted_chunks = []
    for i, data in enumerate(ret, start=1):
        id, file_path, name, start, end, code, score = data.values()
        block = (
            f'<snippet index="{i}" file="{file_path}" lines="{start}-{end}">\n'
            f'{code.strip()}\n'
            f'</snippet>'
        )
        formatted_chunks.append(block)

    return "\n\n".join(formatted_chunks)


def Generate(collection, question, ollama: Ollama, top_k: int):
  print("Retriving....")
  ret = Retrival(collection, question, top_k)
  print("Retriving done")
  context_text = build_context_text(ret)

  prompt = f"""You are a helpful coding assistant. Answer the user's question using ONLY the provided code context below. 
  If the answer is not in the code context, say "I couldn't find that in the codebase."

  CODE CONTEXT:
  {context_text}

  USER QUESTION:
  {question}
  """

  return {
     "answer": ollama.ask(prompt),
     "chunks": ret
  }