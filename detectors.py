# detectors.py

def is_dense_area(results):
    """
    Returns True if area appears to contain more than 60 places.
    """
    # If exactly 60 results returned → Google hit the limit
    if len(results) >= 60:
        return True

    # If many results and many categories present → usually dense
    if len(results) >= 40:
        return True

    return False
