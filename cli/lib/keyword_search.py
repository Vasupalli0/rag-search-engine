import string, math
from nltk.stem import PorterStemmer 
from lib.search_utils import load_stopwords, load_movies
from collections import defaultdict, Counter

import pickle
import os
CACHE_DIR = "cache"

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
      translator = str.maketrans("", "", string.punctuation)
      self.stopwords = [word.lower().translate(translator) for word in load_stopwords()]
      self.term_frequencies = defaultdict(Counter)
      self.doc_len = {}
      self.doc_len_path = os.path.join(CACHE_DIR, "doc_len.pk1")


   #The __add_document function stores the tokens in the 
   def __add_document(self, doc_id, text):
    tokens = tokenize_text(text, self.stopwords)
    self.doc_len[doc_id] = len(tokens)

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

      with open(self.doc_len_path, "wb") as file:
         pickle.dump(self.doc_len, file)


   def load(self):
      with open("cache/index.pkl", "rb") as file:
         self.index =  pickle.load(file)

      with open("cache/docmap.pkl", "rb") as file:
         self.docmap = pickle.load(file)

      with open("cache/term_frequencies.pkl", "rb") as file:
         self.term_frequencies = pickle.load(file)

      with open(self.doc_len_path, "rb") as file:
         self.doc_len = pickle.load(file)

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

   def get_bm25_tf(self, doc_id, term, k1, b):
      tf = self.get_tf(doc_id, term)

      doc_length = self.doc_len.get(doc_id, 0)
      avgdoc_len = self.get_avg_doc_len()

      if avgdoc_len == 0:
         return 0.0

      len_norm = 1 - b + b*(doc_length / avgdoc_len)

      tf_component = (tf*(k1 + 1)) / (tf + k1 * len_norm)

      return tf_component

   def get_avg_doc_len(self):
      if not self.doc_len:
         return 0.0

      return sum(self.doc_len.values()) / len(self.doc_len)

   def bm25(self, doc_id, term):
      bm25_tf = self.get_bm25_tf(doc_id, term, k1, b)
      bm25_idf = self.get_bm25_idf(term)

      return bm25_tf * bm25_idf


   def bm25_search(self, query, limit):
      tokens = tokenize_text(query, self.stopwords)

      scores = {}

      for doc_id in self.docmap:
         total_score = 0.0

         for token in tokens:
            total_score += self.bm25(doc_id, token)

         scores[doc_id] = total_score

      sorted_scores = sorted(
         scores.items(),
         key = lambda item: item[1],
         reverse = True
      )

      return sorted_scores[:limit]
   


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


def bm25_idf_command(doc_id, term, k1):
   index = InvertedIndex()

   try:
      index.load()
   except FileNotFoundError:
      print("Index not loaded, build it first!")
      exit(1)

   token = helper(term, index.stopwords)

   return index.get_bm25_idf(doc_id, token, k1)

def bm25_tf_command(doc_id, term, k1, b):
   index = InvertedIndex()

   try:
      index.load()

   except FileExistsError:
      print("Index not found, Please build it first")
      exit(1)

   token = helper(term, index.stopwords)

   return index.get_bm25_tf(doc_id, token, k1, b)

def bm25search_command(query, limit: int = 5):
   index = InvertedIndex()

   try:
      index.load()
   except FileNotFoundError:
      print("Index not found, Please build it first!")
      exit(1)

   results = index.bm25_search(query, limit)

   for i, (doc_id, score) in enumerate(results, start=1):
      movie = index.docmap[doc_id]
      print(
            f"{i}. ({movie['id']}) {movie['title']} - Score: {score:.2f}"
        )


def build_command():
   index = InvertedIndex()

   index.build()
   for doc_id in [2929, 2275, 1907]:
    movie = index.docmap[doc_id]

    print(f"\n{movie['title']}")
    print("Document length:", index.doc_len[doc_id])
    print("Average length:", index.get_avg_doc_len())

    for term in ["anim", "famili"]:
        print(
            term,
            "TF:", index.get_tf(doc_id, term),
            "BM25 TF:", index.get_bm25_tf(doc_id, term, k1, b),
            "BM25 IDF:", index.get_bm25_idf(term)
        )
   index.save()

   


