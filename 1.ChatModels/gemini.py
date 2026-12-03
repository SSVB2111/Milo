from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()


model = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

response = model.invoke("Who is Virat Kholi")

print(response.content)