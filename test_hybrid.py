from app.services.hybrid_retrieval import hybrid_search

results = hybrid_search("what is the annual leave policy?")

print("Total hybrid results:", len(results))

for result in results:
    print(result)