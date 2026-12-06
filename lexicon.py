"""Word lists used by Emotify.

Each emotion maps to a set of lowercase English words. To contribute:

* add words to the matching set (keep them lowercase, one word, no spaces),
* keep each word in only ONE emotion (a unit test checks this),
* prefer clear, common words over rare or ambiguous ones
  ("blue" or "down" are left out because they are usually not emotional).

Simple inflections are handled by the matcher (for example "loves" -> "love",
"enjoying" -> "enjoy", "madly" -> "mad"), so you rarely need to list them all.
"""

JOY = {
    "happy", "happiness", "glad", "joy", "joyful", "delighted", "delight",
    "cheerful", "excited", "exciting", "thrilled", "love", "loved", "lovely",
    "wonderful", "great", "amazing", "awesome", "fantastic", "excellent",
    "pleased", "smile", "smiling", "laugh", "laughing", "fun", "celebrate",
    "grateful", "thankful", "proud", "hopeful", "optimistic", "content",
    "satisfied", "blessed", "ecstatic", "elated", "enjoy", "yay", "brilliant",
    "beautiful", "relieved", "cheer", "glee", "blissful", "bliss", "superb",
    "perfect", "smiled",
}

SADNESS = {
    "sad", "sadness", "unhappy", "depressed", "depressing", "depression",
    "miserable", "gloomy", "lonely", "alone", "heartbroken", "heartache",
    "grief", "grieving", "mourn", "mourning", "cry", "crying", "cried",
    "tears", "sorrow", "sorrowful", "upset", "disappointed", "disappointing",
    "hopeless", "despair", "hurt", "pain", "painful", "loss", "lost", "miss",
    "regret", "sorry", "melancholy", "tragic", "tragedy", "empty", "broken",
    "devastated", "dejected", "weep", "weeping", "abandoned", "homesick",
    "sigh", "awful", "gutted",
}

ANGER = {
    "angry", "anger", "mad", "furious", "rage", "raging", "annoyed",
    "annoying", "irritated", "irritating", "frustrated", "frustrating",
    "frustration", "hate", "hated", "hatred", "outraged", "outrage",
    "resent", "resentful", "bitter", "hostile", "livid", "fuming",
    "infuriated", "infuriating", "pissed", "disgusted", "disgusting",
    "enraged", "offended", "insulted", "betrayed", "unfair", "ridiculous",
    "stupid", "idiot", "damn", "grudge", "irate", "seething", "aggravated",
    "yell", "yelling", "shout", "shouting", "scream",
}

ANXIETY = {
    "anxious", "anxiety", "worried", "worry", "worries", "worrying",
    "nervous", "scared", "afraid", "fear", "fearful", "panic", "panicked",
    "stress", "stressed", "stressful", "tense", "tension", "uneasy",
    "uncertain", "insecure", "overwhelmed", "terrified", "frightened",
    "dread", "dreading", "restless", "apprehensive", "concerned", "doubt",
    "unsure", "jittery", "frantic", "alarmed", "threatened", "paranoid",
    "pressure", "deadline", "overthinking", "hesitant", "shaky", "trembling",
    "horrified", "phobia", "nightmare",
}

NEUTRAL = {
    "okay", "ok", "fine", "alright", "normal", "usual", "usually", "ordinary",
    "average", "routine", "standard", "typical", "moderate", "neutral",
    "plain", "regular", "common", "meh", "whatever", "indifferent",
    "unremarkable", "balanced", "steady", "stable", "calm", "composed",
    "unbothered", "mundane", "everyday", "consistent", "predictable",
    "acceptable", "adequate", "decent", "fair", "reasonable", "mild",
    "sufficient", "factual", "objective", "nothing", "unchanged",
}

# Order matters only for display and for breaking ties in the output.
LEXICON = {
    "joy": JOY,
    "sadness": SADNESS,
    "anger": ANGER,
    "anxiety": ANXIETY,
    "neutral": NEUTRAL,
}

# Words that flip the meaning of the next few words ("not happy").
NEGATIONS = {
    "not", "no", "never", "nor", "without", "hardly", "barely", "cannot",
    "neither", "none",
}
