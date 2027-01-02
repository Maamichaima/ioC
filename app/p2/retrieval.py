def Retrival(collection, query, top_k):
  total = collection.count()
  if total == 0:
      return []
  res = collection.query(
      query_texts=[query],
      n_results=min(top_k, total),
      include=["documents", "distances", "metadatas"],
  )
  return [
      {"id": i, "path": m["path"], "name": m["name"],
      "start": m["start"], "end": m["end"],
      "text": doc, "score": round(1 - dist, 4)}
      for i, doc, dist, m in zip(res["ids"][0], res["documents"][0],
                              res["distances"][0], res["metadatas"][0])
  ]
