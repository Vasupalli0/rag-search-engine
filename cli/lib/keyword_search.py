import string
from nltk.stem import PorterStemmer 

#Instance for stemmnig
stemmer = PorterStemmer()

def tokenize_text(text, stopwords):
   translator = str.maketrans("", "", string.punctuation)

   cleaned_text = text.lower().translate(translator)
   tokens = cleaned_text.split()  
   """We are migrating the whole cleanse of the query in this function which returns the final token after
      punctuation, tokenization, stopwords and stemming at last!"""

   tokens = [word  for word  in tokens if word not in stopwords]

   tokens = [stemmer.stem(token) for token in tokens]

   return tokens

def keyword_search(movies, query):

   translator = str.maketrans("", "", string.punctuation)

   '''Preprocessing stopwords'''
   #The stopwords are stored in a variable from the load_stopwords function 
   stopwords =  load_stopwords()

   #Then the words are stored in a list!
   stopwords = [word.lower().translate(translator) 
                for word in stopwords]

   '''translation table where .maketrans states the start and end of the string 
   where string.punctuation deletes all the punctuation in the string!'''

   query_tokens = tokenize_text(query, stopwords)


   res = []


   for movie in movies:

      """Compares the given query to the movies in the vast library of movies and
         make sure to change both of em to lower case and remove punctuation!"""
      title_tokens = tokenize_text(movie["title"], stopwords)

      if any(query_word in title_word
            for query_word in query_tokens
            for title_word in title_tokens): 
         res.append(movie)


   return res[:5] #only displaying the first 5 search results..


#function to load split words!
def load_stopwords():
   with open("data/stopwords.txt", "r") as file:
       content = file.read()

   return content.splitlines() #split lines splits every new line into a word and stores it in a list whlist you know split!