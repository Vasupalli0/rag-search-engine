import string
from nltk.stem import PorterStemmer 

def keyword_search(movies, query):

   '''translation table where .maketrans states the start and end of the string 
   where string.punctuation deletes all the punctuation in the string!'''

   translator = str.maketrans("", "", string.punctuation)

   #The query is cleaned with the translator and title of the movie is done similarly!!
   cleaned_query = query.lower().translate(translator)
   #Now the query is tokenized 
   query_tokens = cleaned_query.split()

   '''Preprocessing stopwords'''
   #The stopwords are stored in a variable from the load_stopwords function 
   stopwords =  load_stopwords()

   #Then the words are stored in a list!
   stopwords = [word.lower().translate(translator) 
                for word in stopwords]
   

   #Instance for stemmnig
   stemmer = PorterStemmer()

   res = []


   for movie in movies:

      """Compares the given query to the movies in the vast library of movies and
         make sure to change both of em to lower case and remove punctuation!"""
      cleaned_title = movie["title"].lower().translate(translator) #The title is also cleaned or say translated!
      #The title is also similarly tokenized! 
      title_tokens = cleaned_title.split()

      '''Filter the tokens'''
      query_tokens = [word for word in query_tokens if word not in stopwords]
      
      
      title_tokens = [word for word in title_tokens if word not in stopwords]

      #stemming the tokens now
      stquery_tokens = stemmer.stem(query_tokens)
      sttitle_tokens = stemmer.stem(title_tokens)

      if any(query_word in title_word
            for query_word in stquery_tokens
            for title_word in sttitle_tokens): 
         res.append(movie)


   return res[:5] #only displaying the first 5 search results..


#function to load split words!
def load_stopwords():
   with open("data/stopwords.txt", "r") as file:
       content = file.read()

   return content.splitlines() #split lines splits every new line into a word and stores it in a list whlist you know split!