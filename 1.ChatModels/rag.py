#install dependencies
## faiss is for vectors

from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_groq import ChatGroq
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
 
def get_transcript(video_id):
  transcript_obj = YouTubeTranscriptApi().fetch(video_id)
  return " ".join(snippet.text for snippet in  transcript_obj)

video = get_transcript("NRmAXDWJVnU")
print(video)