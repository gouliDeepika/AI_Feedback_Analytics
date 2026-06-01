def detect_complaint(review):

    review = review.lower()

    if "slow" in review:
        return "Slow Service"

    elif "delay" in review:
        return "Slow Service"

    elif "parking" in review:
        return "Parking Issue"

    elif "expensive" in review:
        return "High Price"

    elif "dirty" in review:
        return "Cleanliness Issue"

    elif "rude" in review:
        return "Staff Behaviour"

    else:
        return "No Complaint"