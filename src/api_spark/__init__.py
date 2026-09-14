from ollama import chat
from ollama import ChatResponse

def main() -> None:
    response: ChatResponse = chat(model='gemma3:270m', messages=[
    {
        'role': 'user',
        'content': 'Explique por que o céu é azul em um parágrafo.',
    },
    ])
    print(response.message.content)
