from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from vector import retriever

model = OllamaLLM(model="llama3.2")

template = """
You are an exeprt in answering questions about a song

Here are some relevant songs: {reviews}

Here is the question to answer: {question}
"""
prompt = ChatPromptTemplate.from_template(template)
chain = prompt | model

while True:
    print("\n\n-------------------------------")
    question = input("Ask your question (q to quit): ")
    print("\n\n")
    if question == "q":
        break
    
    docs = retriever.invoke(question)
    
    context_text = ""
    for i, doc in enumerate(docs):
        context_text += f"\n[Lied #{i+1}]:\nTitel: {doc.metadata.get('titel')}\nnummer: {doc.metadata.get('nummer')} \nInhalt: {doc.page_content}\n"


    result = chain.invoke({"reviews": context_text, "question": question})
    
    print("\n--- ANTWORT DES EXPERTEN ---")
    print(result)
    
    print("\n--- VERWENDETE QUELLEN (METADATEN) ---")
    for i, doc in enumerate(docs):
        print(f"[{i+1}] titel: {doc.metadata.get('titel')} | nummer: {doc.metadata.get('nummer')}")