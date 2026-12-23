import string


def keyword_search(movies, query):

    '''translation table where .maketrans states the start and end of the string 
    where string.punctuation deletes all the punctuation in the string!'''

    translator = str.maketrans("", "", string.punctuation)

    #The query is cleaned with the translator and title of the movie is done similarly!!
    cleaned_query = query.lower().translate(translator)
    #Now the query is tokenized 
    query_tokens = cleaned_query.split()

    res = []


    for movie in movies:

        """Compares the given query to the movies in the vast library of movies and
           make sure to change both of em to lower case and remove punctuation!"""
        cleaned_title = movie["title"].lower().translate(translator) #The title is also cleaned or say translated!
        #The title is also similarly tokenized! 
        title_tokens = cleaned_title.split()

        if any(query_word in title_word
               for query_word in query_tokens
               for title_word in title_tokens): 
            res.append(movie)


    return res[:5] #only displaying the first 5 search results..

