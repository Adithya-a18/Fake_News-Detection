import re

def checkSatire(tweetBody):
    """
    Checks if the tweet body contains a mix of positive and negative keywords,
    which is a common indicator of satire.
    This is a simplified, internal implementation that does not rely on external APIs.
    """
    print("Checking for satire using keyword analysis...")

    # Convert tweet to lowercase for case-insensitive matching
    text = tweetBody.lower()

    # Define lists of positive and negative keywords
    positive_words = [
        "love", "happy", "wonderful", "great", "fantastic", "amazing",
        "excellent", "perfect", "awesome", "thrilled", "delighted", "joy",
        "beautiful", "brilliant", "outstanding", "incredible", "marvelous",
        "superb", "magnificent", "spectacular", "phenomenal", "exceptional",
        "glorious", "splendid", "remarkable", "extraordinary", "inspiring",
        "uplifting", "cheerful", "optimistic", "hopeful", "grateful",
        "blessed", "fortunate", "lucky", "successful", "victorious",
        "triumphant", "celebrate", "congratulations", "praise", "admire",
        "respect", "honor", "cherish", "treasure", "appreciate", "enjoy",
        "pleasure", "bliss", "ecstasy", "euphoria", "content", "satisfied",
        "fulfilled", "accomplished", "achieved", "won", "succeeded"
    ]

    negative_words = [
        "hate", "terrible", "awful", "bad", "cancelled", "disaster",
        "horrible", "worst", "sad", "angry", "frustrated", "annoyed", "delayed",
        "disgusting", "revolting", "repulsive", "nasty", "vile", "wicked",
        "evil", "cruel", "brutal", "violent", "aggressive", "hostile",
        "toxic", "poisonous", "harmful", "dangerous", "risky", "threatening",
        "scary", "frightening", "terrifying", "nightmare", "horror", "dreadful",
        "miserable", "pathetic", "pitiful", "disappointing", "devastating",
        "destructive", "ruined", "broken", "failed", "defeated", "lost",
        "struggling", "suffering", "painful", "hurt", "injured", "damaged",
        "corrupted", "contaminated", "polluted", "filthy", "dirty", "ugly",
        "hideous", "repugnant", "abhorrent", "detestable", "loathsome",
        "despicable", "contemptible", "shameful", "disgraceful", "scandalous",
        "outrageous", "unacceptable", "intolerable", "unbearable", "insufferable"
    ]

    # Check for the presence of at least one positive and one negative word
    found_positive = any(word in text for word in positive_words)
    found_negative = any(word in text for word in negative_words)

    if found_positive and found_negative:
        print("Potential satire detected (found both positive and negative keywords).")
        return 1  # Indicates satire
    else:
        print("No clear mix of positive/negative keywords found. Not satire.")
        return 0  # Not satire
