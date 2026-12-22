"""Codebook: the plain keyword list that decides which problem a review is about.

Each problem has (a) a short name, (b) the Nielsen usability heuristic it is
linked to, and (c) the words that signal it. Common Hinglish words are included.
Patterns are regular expressions: \\b marks a word edge, .{0,25} allows a short gap.
"""
import re

CODEBOOK = {
    "Unclear payment status": {
        "heuristic": "H1 Visibility of system status",
        "words": [
            r"debited", r"deducted", r"deduct", r"\bpending\b", r"\bprocessing\b", r"\bstuck\b",
            r"not (?:been )?(?:received|recieved|credited|refunded)", r"(?:didn'?t|did not|haven'?t|have not) (?:receive|recieve|get|got|received) (?:my |the |any )?(?:money|amount|refund|payment)",
            r"\brefund", r"money (?:is |was |got )?(?:cut|gone|lost)", r"(?:payment|transaction|transfer)s?.{0,25}(?:fail|declin|unsuccess|not (?:work|success|complet|done|going))",
            r"(?:fail|declin)\w*.{0,20}(?:payment|transaction)", r"pais[ae].{0,20}(?:ka+t|cut|nahi)", r"(?:ka+t|cut).{0,12}pais[ae]",
        ],
    },
    "Stuck at login or security check": {
        "heuristic": "H9 Help users recover from errors",
        "words": [
            r"\botp\b", r"\bverif", r"\bregist(?:er|ration|ring)", r"\blog ?-?in\b", r"\blogged? ?(?:in|out)", r"\bsign ?-?(?:in|up)\b",
            r"\bsim\b", r"\bsms\b", r"security (?:alert|issue|reason|risk|error|feature|threat|warning)", r"\bdevice.{0,25}(?:not|risk|environment|secure|integrity|root)",
            r"developer (?:option|mode)", r"accessibility", r"screen ?shar", r"account.{0,15}(?:block|suspend|locked|deactivat)", r"(?:block|suspend)\w*.{0,15}account",
            r"something went wrong", r"\berrors?\b", r"unable to (?:add|link|set|activate)",
        ],
    },
    "Poor help and support": {
        "heuristic": "H10 Help and documentation",
        "words": [
            r"customer ?(?:care|support|service|help)", r"costumer", r"(?<!not )(?<!n't )\bsupport(?: team| system| staff)?\b(?! (?:in |on |for )?(?:this|my|your|the|any) )", r"help ?(?:line|desk|centre|center)", r"\btickets?\b",
            r"no (?:one|body) (?:is )?(?:respond|help|reply|answer)", r"no (?:response|reply|resolution|solution)", r"not (?:respond|reply|resolv|helping|help)\w*", r"\bcomplain", r"\bchat ?bots?\b", r"\bgrievance",
        ],
    },
    "Slow to use": {
        "heuristic": "H7 Flexibility and efficiency of use",
        "words": [r"\bslow", r"\blag(?:s|gy|ging|ged)?\b", r"\bloading\b", r"takes? (?:too |so |a )?(?:much|long|lot|more)", r"\bbuffering\b", r"\bheavy\b", r"\bbattery\b", r"time (?:taking|consuming)"],
    },
    "Ads and clutter": {
        "heuristic": "H8 Aesthetic and minimalist design",
        "words": [r"\bads?\b", r"\badvert", r"\bnotifications?\b", r"\bspam", r"\bclutter", r"\bpop ?-?ups?\b", r"\bpromotions?\b", r"\bpromotional\b", r"unnecessary (?:ad|notif|feature|thing|stuff|message|offer|pop)", r"\bbloat", r"\bloan (?:ad|icon|offer|call)"],
    },
    "Missing or hidden information": {
        "heuristic": "H6 Recognition rather than recall",
        "words": [r"\bhistory\b", r"\bstatement", r"\breceipt", r"screen ?-?shots?", r"not (?:able to )?(?:show|see|find|visible|display)\w*", r"(?:can'?t|cannot|can not|unable to) (?:see|find|view|check|share|download)", r"\bhidden\b", r"check(?:ing)? (?:the |my )?balance"],
    },
    "No control or undo": {
        "heuristic": "H3 User control and freedom",
        "words": [r"auto ?-?pay", r"\bmandate", r"automatic(?:ally)?.{0,20}(?:debit|deduct|pay|cut|charg)", r"(?:debit|deduct|cut|charg)\w*.{0,25}automatic", r"\bunsubscri", r"\bcancel", r"(?:delete|remove|close|disable|turn off|deactivate)\b.{0,25}(?:account|history|number|bank|lite|card|chat|message|biller)", r"without (?:my )?(?:permission|consent|asking)", r"\bwrong (?:number|person|account|upi|transfer|transaction|payment|mobile)"],
    },
    "Confusing changes to the design": {
        "heuristic": "H4 Consistency and standards",
        "words": [r"\binterface\b", r"\bu\.?i\b(?!d)", r"\bux\b", r"\blayout\b", r"\bdesign", r"\bconfus", r"old(?:er)? (?:version|ui|icon|one|design|look)", r"previous version", r"\bcomplicated\b", r"user ?-?friendly", r"\bicons?\b", r"\btheme\b", r"dark mode"],
    },
    "App crash or feature broken": {
        "heuristic": "Outside heuristics: technical fault",
        "words": [r"\bcrash", r"not (?:open|work|function|launch|start|install|updat|load|scann)\w*", r"(?:doesn'?t|does not|don'?t|isn'?t|can'?t|cannot|won'?t|didn'?t) (?:open|work|load|scan|function|launch|start|install|update)", r"\bhang", r"\bfreez", r"\bbugs?\b", r"\bglitch", r"\bserver", r"stop(?:s|ped)? working", r"unable to open", r"nahi (?:chal|khul|ho rah)", r"nhi (?:chal|khul|ho rh)", r"(?:clos\w*|shut\w*|off).{0,12}automatic", r"automatic\w*.{0,12}(?:clos|shut|off)", r"\bscanner\b"],
    },
    "Fees, cashback or offers": {
        "heuristic": "Outside heuristics: business policy",
        "words": [r"cash ?-?back", r"\brewards?\b", r"\bcharg(?:e|es|ing|ed)\b", r"\bfees?\b", r"\bcoupons?\b", r"scratch", r"\bvouchers?\b", r"\bloans?\b", r"gold coin", r"\boffers?\b", r"\bcommission", r"\binterest rate"],
    },
}
UNCLEAR = "No specific problem named"
COMPILED = {k: [re.compile(w) for w in v["words"]] for k, v in CODEBOOK.items()}


def find_problems(text):
    """Return {problem: position of its first keyword} for one review."""
    text = str(text).lower().replace("\u2019", "'").replace("\n", " ")
    found = {}
    for problem, patterns in COMPILED.items():
        hits = [m.start() for p in patterns if (m := p.search(text))]
        if hits:
            found[problem] = min(hits)
    return found


def main_problem(text):
    """The main problem is the one mentioned FIRST in the review."""
    found = find_problems(text)
    return min(found, key=found.get) if found else UNCLEAR
