import string, math
from nltk.stem import PorterStemmer 
from lib.search_utils import load_stopwords, load_movies
from collections import defaultdict, Counter

import pickle
import os
k1 = 1.5
b = 0.75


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

def keyword_search(index, query):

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
   seen = set()

   #The new iterative search which searches the inverted index instead of movies.json
   for token in query_tokens:
      doc_ids = index.get_documents(token)

      for doc_id in doc_ids:
         if doc_id not in seen:
            movie = index.docmap[doc_id]
            res.append(movie)
            seen.add(doc_id)

            if len(res) == 5:
               return res

   return res


   """The class of inverted index containing attributes as 
   index, docmap and stopwords.."""


class InvertedIndex:
   def __init__(self):
      self.index = {}
      self.docmap = {}
      self.stopwords = load_stopwords()
      self.term_frequencies = defaultdict(Counter)


   #The __add_document function stores the tokens in the 
   def __add_document(self, doc_id, text):
      tokens = tokenize_text(text, self.stopwords)
      #Tokenizing and storing the values in a variable called tokens

      #iterating the tokens and if token not in index value add it to the index set
      for token in tokens:
         self.term_frequencies[doc_id][token] += 1

         if token not in self.index:
            self.index[token] = set()
            

         self.index[token].add(doc_id)

   
   def get_documents(self, term):
      doc_ids = self.index.get(term, set())

      return sorted(doc_ids)

   def build(self):
      movies = load_movies()

      for movie in movies:
         doc_id = movie["id"]

         self.docmap[doc_id] = movie

         text = f"{movie['title']} {movie['description']}"

         self.__add_document(doc_id, text)


   def save(self):
      with open("cache/index.pkl", "wb") as file:
         pickle.dump(self.index, file) #Serializes the object and writes it into the file

      with open("cache/docmap.pkl", "wb") as file:
         pickle.dump(self.docmap, file)

      with open("cache/term_frequencies.pkl", "wb") as file:
         pickle.dump(self.term_frequencies, file)


   def load(self):
      with open("cache/index.pkl", "rb") as file:
         self.index =  pickle.load(file)

      with open("cache/docmap.pkl", "rb") as file:
         self.docmap = pickle.load(file)

      with open("cache/term_frequencies.pkl", "rb") as file:
         self.term_frequencies = pickle.load(file)

   def get_tf(self, doc_id, term):
      if doc_id in self.term_frequencies:
         return self.term_frequencies[doc_id][term]

      return self.term_frequencies.get(doc_id, Counter())[term]

   def get_bm25_idf(self, term) -> float:
      total_documents = len(self.docmap)
      document_frequency = len(self.index.get(term, set()))

      return math.log(
         ((total_documents - document_frequency + 0.5)
          / (document_frequency + 0.5)) + 1
      )

   def get_bm25_tf(self, doc_id, term, k1):
      tf = self.get_tf(doc_id, term)

      tf_component = (tf*(k1 + 1)) / (tf + k1)

      return tf_component
   


#Tokenizes the list into a single term! bruv ezz
def helper(term, stopwords):
      tokens = tokenize_text(term, stopwords)

      if len(tokens) != 1:
         raise ValueError("Expected exactly one token")
      return tokens[0]



def tf_command(doc_id, term):
   index = InvertedIndex()

   try:
      index.load()
   except FileNotFoundError:
      print("Index not found, please build it first!")
      exit(1)

   token = tokenize_text(term, index.stopwords)
   print(index.get_tf(doc_id, term))


def idf_command(term):
   index = InvertedIndex()
   try:
      index.load()
   except FileNotFoundError:
      print("Index not found, please build it first!")   
      exit(1)

   token = helper(term, index.stopwords)

   total_documents = len(index.docmap)
   document_frequency = len(index.index.get(token, set()))

   if document_frequency == 0:
      idf = 0
   else:
      idf = math.log((total_documents + 1) / (document_frequency + 1))

   print(f"Inverse document frequency of '{term}': {idf:.2f}")


def tfidf_command(doc_id, term):
   index = InvertedIndex()
   try:
      index.load()
   except FileNotFoundError:
      print("Index not found, please build it first!")
      exit(1)

   token = helper(term, index.stopwords)

   tf = index.get_tf(doc_id, token)

   total_documents = len(index.docmap)
   document_frequency = len(index.index.get(token, set()))

   idf = math.log((total_documents + 1)/(document_frequency + 1))

   tfidf = tf*idf

   print(f"TF-IDF score of '{term}' in document '{doc_id}': {tfidf:.2f}")

def bm25_idf_command(term) -> float:
   index = InvertedIndex()

   try:
      index.load()
   except FileNotFoundError:
      print("Index not loaded, build it first!")
      exit(1)

   token = helper(term, index.stopwords)

   return index.get_bm25_idf(token)

def bm25_tf_command(doc_id, term, k1):
   index = InvertedIndex()

   try:
      index.load()

   except FileExistsError:
      print("Index not found, Please build it first")
      exit(1)

   token = helper(term, index.stopwords)

   return index.get_bm25_tf(doc_id, token, k1)


def build_command():
   index = InvertedIndex()

   index.build()
   index.save()

   


