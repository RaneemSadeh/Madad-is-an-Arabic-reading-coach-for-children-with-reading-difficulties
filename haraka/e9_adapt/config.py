"""Adaptive-engine parameters (ported from sim/harakat_sim.py)."""
FEATURES = ["haraka", "sukun", "shadda", "dots", "similar", "long"]   # sorted order is fixed
VOWEL_FEATURES = {"haraka", "sukun", "shadda"}
LEVELS = {1: "تشكيل كامل", 2: "المواضع الصعبة", 3: "ما يميّز المعنى", 4: "بدون تشكيل"}
STREAK_TO_FADE = 3            # correct on 3 different days -> one level less tashkeel
INTERVALS = [1, 3, 7, 14]     # spaced-review intervals (days)
WORDS_PER_SESSION = 15
MAX_REVIEWS_PER_SESSION = 8
MIN_ADHERENCE = 0.5
TARGET_ACCURACY = 90          # % words read without error, no tashkeel
MIN_GAIN_POINTS = 10
CYCLES_AHEAD = 2
