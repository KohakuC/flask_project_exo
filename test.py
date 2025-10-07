import ollama

def get_description(chemin_vers_image:str) -> str :
  '''
  prends en entree le chemin vers l image a traiter et retourne une histoire generee part IA
  '''
  res = ollama.chat(
    model="gemma3:4b",
    messages=[
      {
        'role': 'user',
        'content': 'Describe this image:',
        'images': [chemin_vers_image]
      }
    ]
  )

  
  return (res['message']['content'])

