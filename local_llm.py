import ollama
from pydantic import BaseModel
from typing import Optional
import json

class StoryOutput(BaseModel):
  summary: str
  characters: str
  text_content: Optional[str] = None

def get_description(chemin_vers_image:str) -> str :
  '''
  prends en entree le chemin vers l image a traiter et retourne une histoire generee part IA
  '''

  response = ollama.chat(
    model='gemma3:4b',
    format=StoryOutput.model_json_schema(),  # Pass in the schema for the response
    messages=[
      {
        'role': 'user',
        'content': 'Imagine and tell a story based on this image. Give me a title, the complete story with 1 chapter only.',
        'images': [chemin_vers_image]
      },
    ],

    options={'temperature': 1.0},  # Set temperature between 0.7 and 1.0 for more inventivity output
  )

  story_output = StoryOutput.model_validate_json(json.dumps(json.loads(response.message.content)))
  return story_output