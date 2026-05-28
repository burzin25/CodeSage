from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
load_dotenv(override=True)

code_snippet = """
def divide(a, b):
    return a / b
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a code reviewer."),
    ("user", "Review this code:\n{code}")
])

llm = ChatOpenAI(model="gpt-4o")
chain = prompt | llm | StrOutputParser()

result = chain.invoke({"code": code_snippet})
print(result)  # raw text blob