import argparse
from lib.keyword_search import InvertedIndex, keyword_search, build_command, tf_command


#importing both the lib files to connect the searching and utils for searching.
from lib.search_utils import load_movies
from lib.keyword_search import keyword_search, build_command, idf_command, tfidf_command


def main() -> None:
    parser = argparse.ArgumentParser(description="Keyword Search CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    build_parser = subparsers.add_parser(
        "build",
        help="Build the inverted index!!"
    )


    search_parser = subparsers.add_parser("search", help="Search movies using keywords")
    search_parser.add_argument("query", type=str, help="Search query")

    
    tf_parser = subparsers.add_parser("tf", help="get term frequency")
    tf_parser.add_argument("doc_id", type=int, help="Document id")
    tf_parser.add_argument("term", type=str, help="The term to check")

    idf_parser = subparsers.add_parser("idf", help="Inverted document frequency")
    idf_parser.add_argument("term", type=str, help="The term to check")

    tfidf_parser = subparsers.add_parser("tfidf", help="The score of a movie!")
    tfidf_parser.add_argument("doc_id", type=int,  help= "document id")
    tfidf_parser.add_argument("term", type=str, help="term to check")

    

    args = parser.parse_args()

    match args.command:
        case "search":
            #movies = load_movies()
            index = InvertedIndex()

            try:
                index.load()
            except FileNotFoundError:
                print("Index not found. Please build it first.")
                exit(1)

            res = keyword_search(index, args.query)

            print(f"Searching for: {args.query}")

            #Prints the movies in a list with the help of enumerate function.
            for i, movie in enumerate(res, start=1):
                print(f"{i}: {movie['title']} ({movie['id']})")

        case "idf":
            idf_command(args.term)


        case "build":
            build_command()

        case "tf":
            tf_command(args.doc_id, args.term)

        case "tfidf":
            tfidf_command(args.doc_id, args.term)


        case _:
            parser.print_help()


if __name__ == "__main__":
    main()



    

