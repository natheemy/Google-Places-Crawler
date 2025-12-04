# dedupe.py

def merge_unique_places(list_of_places):
    """
    Takes a list of Google 'places' objects and merges them
    by place_id.
    """
    unique = {}
    for p in list_of_places:
        pid = p.get("id")
        if pid:
            unique[pid] = p
    return list(unique.values())
