from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

# Change model to an active supported ID
model = ChatGroq(model="openai/gpt-oss-20b")

response = model.invoke("Who is Virat Kohli")

print(response.content)