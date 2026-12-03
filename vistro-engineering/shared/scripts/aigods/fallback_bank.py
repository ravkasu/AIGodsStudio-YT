"""Offline content bank so generation never fails when FreeLLMAPI is down or returns junk."""
from __future__ import annotations

import hashlib

EN_TOPICS = [
    {
        "deity": "Ganesha",
        "title": "Why Ganesha Won the Divine Fruit 🐘 | Lord Ganesha Story",
        "lines": [
            "Before every new beginning, we bow to Lord Ganesha, the remover of obstacles.",
            "Once, Shiva and Parvati held a contest for their two sons.",
            "Whoever circled the whole world three times first would win a divine fruit.",
            "Kartikeya leapt onto his peacock and raced across the skies.",
            "But Ganesha calmly walked three times around his parents.",
            "He folded his hands and said, my parents are my whole world.",
            "Moved by this wisdom, Shiva gave the fruit to Ganesha.",
            "Honour your parents, and the universe honours you.",
            "Om Gam Ganapataye Namaha.",
        ],
        "tags": ["ganesha", "ganesh story", "vinayaka", "ganpati bappa"],
    },
    {
        "deity": "Hanuman",
        "title": "The Leap That Crossed the Ocean 🙏 | Hanuman Story",
        "lines": [
            "Hanuman is the greatest devotee of Lord Rama.",
            "When the search for Sita reached the edge of the ocean, the vanaras lost hope.",
            "Then Jambavan reminded Hanuman of the strength he had forgotten.",
            "Chanting Jai Shri Ram, Hanuman grew mighty and leapt across the sea.",
            "In Lanka he found Mother Sita and gave her Rama's ring.",
            "Like Hanuman, you carry a power you have not yet remembered.",
            "With devotion and courage, every ocean can be crossed.",
            "Jai Hanuman. Jai Shri Ram.",
        ],
        "tags": ["hanuman", "hanuman story", "jai shri ram", "bajrangbali"],
    },
    {
        "deity": "Shiva",
        "title": "Why Shiva's Throat Is Blue 🔱 | Neelakantha Story",
        "lines": [
            "The devas and asuras churned the ocean of milk in search of amrit.",
            "But first, a terrible poison called Halahala rose from the waters.",
            "Its fumes began to burn all the worlds.",
            "Everyone ran to Lord Shiva for protection.",
            "To save creation, Shiva drank the poison himself.",
            "Mother Parvati held his throat, and the poison stayed there, turning it blue.",
            "That is why he is called Neelakantha, the blue throated one.",
            "True divinity is sacrifice for the sake of others.",
            "Om Namah Shivaya.",
        ],
        "tags": ["shiva", "mahadev", "neelakantha", "om namah shivaya"],
    },
    {
        "deity": "Venkateswara",
        "title": "Why Devotees Give to Lord Venkateswara 🙏 | Tirupati Story",
        "lines": [
            "Lord Venkateswara is worshipped as the god of Kali Yuga.",
            "He stands on the seven hills of Tirumala, and devotees lovingly call him Govinda.",
            "The Puranas say he took a great loan from Kubera for his wedding.",
            "Devotees believe their offerings help the Lord repay that debt.",
            "Yet what he truly wants is a pure and sincere heart.",
            "Whenever life feels heavy, simply say Govinda once.",
            "He will walk beside you.",
            "Om Namo Venkatesaya. Govinda, Govinda.",
        ],
        "tags": ["venkateswara", "tirupati", "govinda", "balaji"],
    },
    {
        "deity": "Krishna",
        "title": "Krishna Lifts Govardhan Hill 🦚 | Krishna Leela",
        "lines": [
            "Once, an angry Indra sent endless storms upon Gokul.",
            "The cowherds and their cows trembled in fear.",
            "Little Krishna smiled and lifted Govardhan hill on his little finger.",
            "For seven days, everyone sheltered safely beneath it.",
            "Indra realised his pride and bowed before Krishna.",
            "The Lord always protects those who trust him.",
            "Hare Krishna. Hare Rama.",
        ],
        "tags": ["krishna", "govardhan", "krishna leela", "hare krishna"],
    },
    {
        "deity": "Lakshmi",
        "title": "Friday Prayer to Goddess Lakshmi 🪔 | Mahalakshmi",
        "lines": [
            "Friday is especially dear to Goddess Mahalakshmi.",
            "Elders say she lives where the home is clean and the mind is peaceful.",
            "Light a lamp this evening and remember her with devotion.",
            "Wealth is not only money.",
            "Health, love and peace are also forms of Lakshmi.",
            "When we are content and help others, her grace flows to us.",
            "Om Shri Mahalakshmyai Namaha.",
        ],
        "tags": ["lakshmi", "mahalakshmi", "friday prayer", "lakshmi devi"],
    },
]

TE_TOPICS = [
    {
        "deity": "Ganesha",
        "title": "గణపతికి దివ్య ఫలం ఎందుకు దక్కింది? 🐘 | వినాయకుని కథ",
        "lines": [
            "ప్రతి పనిని ప్రారంభించే ముందు మనం వినాయకుడిని పూజిస్తాం.",
            "ఆయన విఘ్నాలను తొలగించే విఘ్నేశ్వరుడు.",
            "ఒకసారి శివపార్వతులు తమ ఇద్దరు కుమారులకు ఒక పోటీ పెట్టారు.",
            "ప్రపంచాన్ని మూడుసార్లు చుట్టి ముందుగా వచ్చినవారికి ఫలం దక్కుతుందని చెప్పారు.",
            "కుమారస్వామి నెమలిపై వేగంగా బయలుదేరాడు.",
            "కానీ గణపతి తల్లిదండ్రుల చుట్టూ మూడుసార్లు ప్రదక్షిణ చేశాడు.",
            "తల్లిదండ్రులే నా ప్రపంచం అని వినయంగా చెప్పాడు.",
            "ఆ జ్ఞానానికి మెచ్చి శివుడు ఫలాన్ని గణపతికే ఇచ్చాడు.",
            "ఓం గం గణపతయే నమః.",
        ],
        "tags": ["వినాయకుడు", "గణపతి", "vinayaka katha", "ganesha telugu"],
    },
    {
        "deity": "Hanuman",
        "title": "సముద్రాన్ని దాటిన హనుమంతుడు 🙏 | హనుమాన్ కథ",
        "lines": [
            "శ్రీరాముని పరమ భక్తుడు హనుమంతుడు.",
            "సీతమ్మను వెతకడానికి సముద్రాన్ని దాటవలసి వచ్చినప్పుడు, వానరులందరూ ఆలోచనలో పడ్డారు.",
            "అప్పుడు జాంబవంతుడు హనుమంతునికి ఆయన శక్తిని గుర్తు చేశాడు.",
            "జై శ్రీరామ్ అంటూ హనుమంతుడు ఒక్క గెంతులో సముద్రాన్ని దాటాడు.",
            "లంకలో సీతమ్మను కనుగొని రాముని ఉంగరాన్ని అందించాడు.",
            "మనలో కూడా అపారమైన శక్తి ఉంది.",
            "భక్తి, ధైర్యం ఉంటే ఏ సముద్రమైనా దాటగలం.",
            "జై హనుమాన్. జై శ్రీరామ్.",
        ],
        "tags": ["హనుమాన్", "ఆంజనేయ స్వామి", "hanuman telugu", "jai sri ram"],
    },
    {
        "deity": "Shiva",
        "title": "శివుని కంఠం నీలంగా ఎందుకు? 🔱 | నీలకంఠుని కథ",
        "lines": [
            "దేవతలు, రాక్షసులు అమృతం కోసం క్షీరసాగరాన్ని మథించారు.",
            "ఆ మథనంలో మొదట హాలాహలం అనే భయంకరమైన విషం పుట్టింది.",
            "ఆ విషం లోకాలన్నింటినీ దహించడం మొదలుపెట్టింది.",
            "అందరూ పరమశివుని శరణు కోరారు.",
            "లోకాలను కాపాడడానికి శివుడు ఆ విషాన్ని తానే తాగాడు.",
            "పార్వతీదేవి ఆయన కంఠాన్ని పట్టుకోవడంతో విషం గొంతులోనే నిలిచిపోయింది.",
            "అందుకే ఆయనను నీలకంఠుడు అని పిలుస్తారు.",
            "ఇతరుల కోసం త్యాగం చేయడమే నిజమైన దైవత్వం.",
            "ఓం నమః శివాయ.",
        ],
        "tags": ["శివుడు", "నీలకంఠుడు", "om namah shivaya", "shiva telugu"],
    },
    {
        "deity": "Venkateswara",
        "title": "శ్రీవారికి కానుకలు ఎందుకు? 🙏 | తిరుమల కథ",
        "lines": [
            "కలియుగ దైవం శ్రీ వేంకటేశ్వర స్వామి.",
            "ఏడుకొండలపై కొలువైన ఆ స్వామిని భక్తులు గోవిందా అని ప్రేమగా పిలుస్తారు.",
            "స్వామి వివాహం కోసం కుబేరుని దగ్గర అప్పు తీసుకున్నాడని పురాణం చెబుతుంది.",
            "భక్తులు సమర్పించే కానుకలు ఆ అప్పు తీర్చడానికేనని నమ్మకం.",
            "కానీ స్వామికి నిజంగా కావలసింది మన స్వచ్ఛమైన భక్తి మాత్రమే.",
            "కష్టాల్లో ఉన్నప్పుడు ఒక్కసారి గోవిందా అని తలచుకోండి.",
            "ఆయన తప్పక మీ వెంట ఉంటాడు.",
            "ఓం నమో వేంకటేశాయ. గోవిందా గోవిందా.",
        ],
        "tags": ["వేంకటేశ్వర స్వామి", "తిరుమల", "govinda", "tirupati balaji"],
    },
    {
        "deity": "Krishna",
        "title": "గోవర్ధన గిరిని ఎత్తిన కృష్ణుడు 🦚 | కృష్ణ లీల",
        "lines": [
            "ఒకసారి ఇంద్రుడు కోపంతో గోకులంపై కుండపోత వర్షం కురిపించాడు.",
            "గోపాలురు, గోవులు భయంతో వణికిపోయారు.",
            "అప్పుడు చిన్ని కృష్ణుడు గోవర్ధన గిరిని తన చిటికెన వేలిపై ఎత్తాడు.",
            "ఏడు రోజుల పాటు అందరూ ఆ కొండ కింద సురక్షితంగా ఉన్నారు.",
            "ఇంద్రుడు తన తప్పు తెలుసుకుని కృష్ణుని శరణు వేడాడు.",
            "భగవంతుని నమ్మినవారిని ఆయన ఎప్పుడూ కాపాడుతాడు.",
            "హరే కృష్ణ. హరే రామ.",
        ],
        "tags": ["శ్రీకృష్ణుడు", "గోవర్ధనం", "krishna leela telugu", "hare krishna"],
    },
    {
        "deity": "Lakshmi",
        "title": "శుక్రవారం లక్ష్మీదేవి ప్రార్థన 🪔 | మహాలక్ష్మి",
        "lines": [
            "శుక్రవారం శ్రీ మహాలక్ష్మీ దేవికి ఎంతో ప్రీతికరమైన రోజు.",
            "శుభ్రమైన ఇల్లు, ప్రశాంతమైన మనసు ఉన్న చోట అమ్మవారు నివసిస్తారని పెద్దలు చెబుతారు.",
            "సాయంత్రం దీపం వెలిగించి, అమ్మవారిని భక్తితో స్మరించండి.",
            "సంపద అంటే డబ్బు మాత్రమే కాదు.",
            "ఆరోగ్యం, ప్రేమ, శాంతి కూడా లక్ష్మీ స్వరూపాలే.",
            "ఉన్నదానితో తృప్తిగా ఉండి, ఇతరులకు సహాయం చేసినప్పుడు అమ్మ కటాక్షం లభిస్తుంది.",
            "ఓం శ్రీ మహాలక్ష్మ్యై నమః.",
        ],
        "tags": ["లక్ష్మీదేవి", "శుక్రవారం", "mahalakshmi telugu", "lakshmi pooja"],
    },
]

INTRO_OUTRO = {
    "en": (
        "Namaste. Today, let us remember a few sacred stories of our gods, and carry their wisdom into our day.",
        "If these stories touched your heart, subscribe and share them with your family. Sarve Jana Sukhino Bhavantu.",
    ),
    "te": (
        "నమస్కారం. ఈ రోజు మనం కొన్ని పవిత్రమైన దైవ కథలను తెలుసుకుందాం.",
        "ఈ కథలు మీకు నచ్చితే, ఛానల్‌ను సబ్‌స్క్రైబ్ చేసి మీ కుటుంబంతో పంచుకోండి. సర్వే జనాః సుఖినో భవంతు.",
    ),
}

MUSIC_THEMES = [
    ("Divine Flute", "Peaceful Krishna Flute Instrumental 🦚 | Morning Meditation Music", "flute"),
    ("Temple Bells", "Temple Bells & Tanpura Drone 🔔 | Calm Devotional Ambience", "bells"),
    ("Om Chant Drone", "Deep Om Drone Meditation 🕉️ | Instrumental for Focus & Sleep", "om"),
    ("Sitar Sunrise", "Sunrise Sitar Bhakti Instrumental 🌅 | Positive Morning Vibes", "sitar"),
    ("Veena Bliss", "Soothing Veena Devotional Instrumental 🪷 | Relaxing Bhakti Music", "veena"),
    ("Shiva Night", "Mahadev Night Ambient Instrumental 🔱 | Trending Devotional Beats", "shiva"),
]


def _pick(seq, seed: str, offset: int = 0):
    h = int(hashlib.sha256(seed.encode()).hexdigest(), 16)
    return seq[(h + offset) % len(seq)]


def _desc(lang, title, lines, deity_tags, channel_name):
    if lang == "te":
        body = " ".join(lines[:3])
        tail = "\n\n🙏 ప్రతిరోజూ కొత్త భక్తి కథల కోసం సబ్‌స్క్రైబ్ చేయండి.\n\nAI సహాయంతో రూపొందించిన వాయిస్ ఓవర్."
    else:
        body = " ".join(lines[:3])
        tail = "\n\n🙏 Subscribe for a new devotional story every day.\n\nVoiceover created with AI assistance."
    hashtags = " ".join("#" + t.replace(" ", "") for t in deity_tags[:3])
    return f"{title}\n\n{body}{tail}\n\n{hashtags} #shorts"


def voiceover_content(channel: dict, kind: str, seed: str) -> dict:
    lang = channel["language"]
    bank = TE_TOPICS if lang == "te" else EN_TOPICS
    if kind == "short":
        t = _pick(bank, seed)
        lines = list(t["lines"])
        title = t["title"]
        tags = t["tags"] + channel.get("default_tags", [])
        topic = t["deity"]
    else:
        start = _pick(range(len(bank)), seed)
        chosen = [bank[(start + i) % len(bank)] for i in range(4)]
        intro, outro = INTRO_OUTRO[lang]
        lines = [intro]
        for t in chosen:
            lines.extend(t["lines"])
        lines.append(outro)
        names = ", ".join(t["deity"] for t in chosen)
        title = ("4 పవిత్ర దైవ కథలు 🙏 | " if lang == "te" else "4 Sacred Stories of Our Gods 🙏 | ") + names
        tags = [x for t in chosen for x in t["tags"][:2]] + channel.get("default_tags", [])
        topic = names
    desc = _desc(lang, title, lines, tags, channel.get("display_name", ""))
    if kind == "long":
        desc = desc.replace(" #shorts", "")
    return {
        "title": title[:100],
        "description": desc[:4900],
        "tags": _dedupe(tags)[:20],
        "script_lines": lines,
        "topic": topic,
        "hook_text": lines[0],
    }


def music_content(channel: dict, kind: str, seed: str) -> dict:
    name, title, style = _pick(MUSIC_THEMES, seed)
    if kind == "long":
        mins = max(1, round(int(channel.get("long_target_seconds", 900)) / 60))
        title = title.replace("|", f"| {mins} Min |", 1)
    desc = (f"{title}\n\nRelaxing devotional instrumental for meditation, puja, study and sleep.\n"
            "Close your eyes, breathe slowly and let the music carry you.\n\n"
            "#devotionalmusic #meditation #instrumental" + (" #shorts" if kind == "short" else ""))
    return {
        "title": title[:100],
        "description": desc,
        "tags": _dedupe([style, name.lower()] + channel.get("default_tags", []))[:20],
        "script_lines": [],
        "topic": name,
        "hook_text": name,
        "visual_style": style,
    }


def _dedupe(xs):
    seen, out = set(), []
    for x in xs:
        k = x.strip().lower()
        if k and k not in seen:
            seen.add(k)
            out.append(x.strip())
    return out
