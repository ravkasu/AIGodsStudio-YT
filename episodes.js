/*
 * VISTRO episodes, grouped by series.
 *
 * Each episode has Shorts (vertical) and one Full video (horizontal).
 * - For a YouTube upload, set `youtubeId` (the ID after youtube.com/shorts/ or watch?v=).
 * - For a video file in this site, set `src` (and `poster`). YouTube wins when both are set.
 * - Leave both empty to show "Coming soon".
 *
 * Story text: `story.te` (Telugu, shown first), `story.en` (English), `story.hi` (Hindi).
 * Other languages open in Google Translate.
 */
window.AIGODS_SERIES = [
  { id: "gita", title: { te: "భగవద్గీత", en: "Bhagavad Gita", hi: "भगवद्गीता" }, note: { te: "ఎపిసోడ్ వారీగా, తెలుగు కథనంతో", en: "Episode by episode, with Telugu narration" } },
  { id: "divine", title: { te: "దేవతల కథలు", en: "Divine Stories", hi: "दिव्य कथाएँ" }, note: { te: "పురాణాల నుండి ఒక్కో కథ", en: "One story at a time from the Puranas" } }
];

window.AIGODS_EPISODES = [
  {
    id: "gita-1", series: "gita", num: 1, hue: 42, deity: "Krishna",
    title: { te: "కురుక్షేత్రంలో గీత", en: "The Gita at Kurukshetra", hi: "कुरुक्षेत्र में गीता" },
    tagline: { te: "రణభూమిలో కృష్ణుడు అర్జునుడికి చెప్పిన సందేశం.", en: "Krishna's message to Arjuna on the battlefield." },
    poster: "media/gita-1.jpg",
    shorts: [{ title: "Krishna's Gita at Kurukshetra", youtubeId: "uD11DpNkOSg", src: "", poster: "media/gita-1.jpg" }],
    full: { title: "Bhagavad Gita Episode 1: Kurukshetra", youtubeId: "", src: "" },
    mantras: [
      { text: "यदा यदा हि धर्मस्य ग्लानिर्भवति भारत", sub: "Whenever dharma declines, O Bharata (4.7)" },
      { text: "धर्मसंस्थापनार्थाय सम्भवामि युगे युगे", sub: "I am born in every age to restore dharma (4.8)" },
      { text: "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन", sub: "Your right is to action alone, never to its fruits (2.47)" }
    ],
    story: {
      te: [
        "కురుక్షేత్ర రణభూమి. ధర్మం కోసం రెండు మహా సైన్యాలు ఎదురెదురుగా నిలిచాయి. శ్రీకృష్ణుడు సారథిగా, అర్జునుడి రథాన్ని రెండు సైన్యాల మధ్యకు నడిపించాడు.",
        "ఎదురుగా తాత భీష్ముడు, గురువు ద్రోణుడు. అర్జునుడి చేతిలో గాండీవం జారిపోయింది.",
        "అప్పుడు కృష్ణుడు చిరునవ్వుతో అన్నాడు: పార్థా, కర్మ చేయడమే నీ ధర్మం, ఫలితం మీద కాదు. తన విశ్వరూపాన్ని చూపించాడు. సమస్త విశ్వం ఆయనలోనే ఉంది.",
        "అర్జునుడు లేచి గాండీవం ఎత్తాడు. ధర్మం గెలిచింది. జై శ్రీకృష్ణ!"
      ],
      en: [
        "Kurukshetra. Two mighty armies stand face to face for dharma. With Krishna as his charioteer, Arjuna rides to the middle of the field.",
        "Facing him are his grandsire Bhishma and his guru Drona. The Gandiva bow slips from Arjuna's hand.",
        "Krishna smiles and says: Partha, your duty is to act, never to cling to the fruits. Then he reveals his cosmic form. The whole universe lives within him.",
        "Arjuna rises and lifts the Gandiva. Dharma prevails. Jai Shri Krishna!"
      ],
      hi: [
        "कुरुक्षेत्र का रणभूमि। धर्म के लिए दो विशाल सेनाएँ आमने-सामने खड़ी हैं। श्रीकृष्ण सारथी बनकर अर्जुन का रथ दोनों सेनाओं के बीच ले आते हैं।",
        "सामने पितामह भीष्म और गुरु द्रोण हैं। अर्जुन के हाथ से गांडीव छूट जाता है।",
        "तब कृष्ण मुस्कुराकर कहते हैं: पार्थ, कर्म करना ही तुम्हारा धर्म है, फल की चिंता नहीं। फिर वे अपना विश्वरूप दिखाते हैं। सारा ब्रह्मांड उन्हीं में समाया है।",
        "अर्जुन उठते हैं और गांडीव उठा लेते हैं। धर्म की विजय होती है। जय श्रीकृष्ण!"
      ]
    }
  },
  {
    id: "gita-2", series: "gita", num: 2, hue: 28, deity: "Arjuna",
    title: { te: "అర్జున విషాదం", en: "Arjuna's Grief", hi: "अर्जुन विषाद" },
    tagline: { te: "తన వాళ్లను చూసి అర్జునుడు విల్లు కింద పెట్టాడు.", en: "Seeing his own family, Arjuna lays down his bow." },
    poster: "media/gita-2.jpg",
    shorts: [{ title: "Bhagavad Gita Ep 2: Arjuna's Grief", youtubeId: "wR1EL3Mq4Fk", src: "", poster: "media/gita-2.jpg" }],
    full: { title: "Arjuna Vishada Yoga (Chapter 1)", youtubeId: "", src: "" },
    mantras: [
      { text: "धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः", sub: "On the field of dharma, at Kurukshetra, gathered to fight (1.1)" },
      { text: "सीदन्ति मम गात्राणि मुखं च परिशुष्यति", sub: "My limbs give way and my mouth is dry (1.29)" }
    ],
    story: {
      te: [
        "హస్తినాపురంలో ధృతరాష్ట్రుడు సంజయుడిని అడిగాడు: కురుక్షేత్రంలో ఏం జరిగింది?",
        "భీష్ముడు శంఖం ఊదాడు. కృష్ణుడు పాంచజన్యం, అర్జునుడు దేవదత్తం పూరించారు. రెండు సైన్యాల్లోనూ తన బంధువులనే చూశాడు అర్జునుడు. తాతలు, గురువులు, సోదరులు.",
        "అతని శరీరం వణికింది. చేతులు చల్లబడ్డాయి. \"నా వాళ్లను చంపి పొందే రాజ్యం నాకు వద్దు, కృష్ణా!\"",
        "విల్లు పక్కన పెట్టి, కన్నీటితో రథంలో కూర్చున్నాడు. అప్పుడు కృష్ణుడు మాట్లాడటం మొదలుపెట్టాడు."
      ],
      en: [
        "In Hastinapura, the blind King Dhritarashtra asks Sanjaya: what happened at Kurukshetra?",
        "Bhishma blows his conch. Krishna sounds the Panchajanya and Arjuna the Devadatta. In both armies Arjuna sees only his own people: grandfathers, teachers, brothers.",
        "His body trembles and his hands go cold. \"I do not want a kingdom won by killing my own, Krishna!\"",
        "He sets down his bow and sinks into the chariot in tears. Then Krishna begins to speak."
      ],
      hi: [
        "हस्तिनापुर में अंधे राजा धृतराष्ट्र संजय से पूछते हैं: कुरुक्षेत्र में क्या हुआ?",
        "भीष्म शंख बजाते हैं। कृष्ण पांचजन्य और अर्जुन देवदत्त शंख बजाते हैं। दोनों सेनाओं में अर्जुन को अपने ही लोग दिखते हैं: पितामह, गुरु, भाई।",
        "उनका शरीर काँपने लगता है, हाथ ठंडे पड़ जाते हैं। \"अपनों को मारकर मिलने वाला राज्य मुझे नहीं चाहिए, कृष्ण!\"",
        "वे धनुष रखकर आँसुओं के साथ रथ में बैठ जाते हैं। तब कृष्ण बोलना शुरू करते हैं।"
      ]
    }
  },
  {
    id: "gita-3", series: "gita", num: 3, hue: 205, deity: "Krishna",
    title: { te: "ఆత్మ నిత్యం", en: "The Soul Never Dies", hi: "आत्मा अमर है" },
    tagline: { te: "ఆత్మ పుట్టదు, చావదు.", en: "The soul is never born and never dies." },
    poster: "media/gita-3.jpg",
    shorts: [{ title: "Bhagavad Gita Ep 3: The Soul Never Dies", youtubeId: "", src: "", poster: "media/gita-3.jpg" }],
    full: { title: "Sankhya Yoga (Chapter 2)", youtubeId: "", src: "" },
    mantras: [
      { text: "न जायते म्रियते वा कदाचिन्", sub: "The soul is never born, nor does it ever die (2.20)" },
      { text: "वासांसि जीर्णानि यथा विहाय", sub: "As one casts off worn-out clothes (2.22)" },
      { text: "नैनं छिन्दन्ति शस्त्राणि नैनं दहति पावकः", sub: "Weapons cannot cut it, fire cannot burn it (2.23)" }
    ],
    story: {
      te: [
        "కృష్ణుడు చిరునవ్వుతో అన్నాడు: పార్థా, ఈ బలహీనత నీకు తగదు. లే! జ్ఞానులు బతికున్నవారి కోసం గానీ, చనిపోయినవారి కోసం గానీ దుఃఖించరు.",
        "ఆత్మ ఎన్నడూ పుట్టదు, ఎన్నడూ చావదు. అది నిత్యం, శాశ్వతం. మనిషి పాత బట్టలు వదిలి కొత్తవి ధరించినట్టు, ఆత్మ పాత శరీరం వదిలి కొత్త శరీరం పొందుతుంది.",
        "ఆయుధాలు దాన్ని ఛేదించలేవు, అగ్ని కాల్చలేదు, నీరు తడపలేదు, గాలి ఎండబెట్టలేదు.",
        "కాబట్టి లే అర్జునా, నీ ధర్మాన్ని నిర్వర్తించు. జై శ్రీకృష్ణ!"
      ],
      en: [
        "Krishna smiles: Partha, this weakness does not suit you. Arise! The wise grieve neither for the living nor for the dead.",
        "The soul is never born and never dies. It is eternal. As we cast off old clothes for new ones, the soul leaves a worn body for a new one.",
        "Weapons cannot cut it, fire cannot burn it, water cannot wet it and wind cannot dry it.",
        "So rise, Arjuna, and do your duty. Jai Shri Krishna!"
      ],
      hi: [
        "कृष्ण मुस्कुराकर कहते हैं: पार्थ, यह दुर्बलता तुम्हें शोभा नहीं देती। उठो! ज्ञानी न जीवितों के लिए शोक करते हैं, न मृतों के लिए।",
        "आत्मा न कभी जन्म लेती है, न कभी मरती है। वह नित्य और शाश्वत है। जैसे मनुष्य पुराने वस्त्र छोड़कर नए पहनता है, वैसे ही आत्मा पुराना शरीर छोड़कर नया शरीर पाती है।",
        "शस्त्र उसे काट नहीं सकते, अग्नि जला नहीं सकती, जल भिगो नहीं सकता और वायु सुखा नहीं सकती।",
        "इसलिए उठो अर्जुन, अपना धर्म निभाओ। जय श्रीकृष्ण!"
      ]
    }
  },
  {
    id: "gita-4", series: "gita", num: 4, hue: 140, deity: "Krishna",
    title: { te: "కర్మ యోగం", en: "Karma Yoga", hi: "कर्म योग" },
    tagline: { te: "కర్మ చేయడమే నీ హక్కు, ఫలితం మీద కాదు.", en: "Your right is to action, never to its fruits." },
    poster: "media/gita-4.jpg",
    shorts: [{ title: "Bhagavad Gita Ep 4: Karma Yoga", youtubeId: "", src: "", poster: "media/gita-4.jpg" }],
    full: { title: "Karma Yoga (Chapters 2 and 3)", youtubeId: "", src: "" },
    mantras: [
      { text: "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन", sub: "Your right is to action alone, never to its fruits (2.47)" },
      { text: "योगस्थः कुरु कर्माणि सङ्गं त्यक्त्वा धनञ्जय", sub: "Steady in yoga, act without attachment, O Dhananjaya (2.48)" },
      { text: "मयि सर्वाणि कर्माणि संन्यस्य", sub: "Offer all your actions to me (3.30)" }
    ],
    story: {
      te: [
        "కృష్ణుడు అన్నాడు: కర్మ చేయడమే నీ హక్కు, దాని ఫలితం మీద కాదు. గెలుపు ఓటమి, సుఖం దుఃఖం, అన్నిటినీ సమానంగా చూడు. అదే యోగం.",
        "తాబేలు తన అవయవాలను లోపలికి ముడుచుకున్నట్టు, జ్ఞాని ఇంద్రియాలను అదుపులో ఉంచుకుంటాడు.",
        "ఎవరూ ఒక్క క్షణం కూడా కర్మ చేయకుండా ఉండలేరు. సూర్యుడు, వర్షం, ప్రకృతి అంతా తన పని తాను చేస్తుంది. నువ్వూ నీ పని చేయి.",
        "ఫలితం నాకు అర్పించి, నీ కర్మ చేయి. జై శ్రీకృష్ణ!"
      ],
      en: [
        "Krishna says: you have a right to your actions, never to their fruits. See success and failure, joy and sorrow alike. That is yoga.",
        "As a tortoise draws in its limbs, the wise one draws the senses within.",
        "No one can remain without action, even for a moment. The sun, the rain, all of nature does its work. So should you.",
        "Offer the fruits to me and do your work. Jai Shri Krishna!"
      ],
      hi: [
        "कृष्ण कहते हैं: कर्म करना ही तुम्हारा अधिकार है, उसके फल पर नहीं। जीत-हार, सुख-दुख, सबको समान भाव से देखो। यही योग है।",
        "जैसे कछुआ अपने अंगों को भीतर समेट लेता है, वैसे ही ज्ञानी अपनी इंद्रियों को वश में रखता है।",
        "कोई भी एक क्षण भी कर्म किए बिना नहीं रह सकता। सूर्य, वर्षा, सारी प्रकृति अपना काम करती है। तुम भी अपना काम करो।",
        "फल मुझे अर्पित करके अपना कर्म करो। जय श्रीकृष्ण!"
      ]
    }
  },
  {
    id: "shiva-1", series: "divine", num: 1, hue: 220, deity: "Shiva",
    title: { te: "నీలకంఠుడు", en: "Neelkanth: The Blue-Throated One", hi: "नीलकंठ" },
    tagline: { te: "లోకం కోసం విషం తాగిన దేవుడు.", en: "He drank the poison to save the world." },
    poster: "media/01-shiva-neelkanth.jpg",
    shorts: [{ title: "He Drank the Poison", src: "media/01-shiva-neelkanth.mp4", poster: "media/01-shiva-neelkanth.jpg", youtubeId: "" }],
    full: { title: "Samudra Manthan: The Churning of the Ocean", src: "", youtubeId: "" },
    mantras: [
      { text: "नीलकण्ठाय नमः", sub: "Salutations to the Blue-Throated One" },
      { text: "विषं पीत्वा जगद्रक्षितम्", sub: "He drank the poison and saved the world" },
      { text: "ॐ नमः शिवाय", sub: "Om Namah Shivaya" }
    ],
    story: {
      te: [
        "పూర్వం దేవతలు, రాక్షసులు కలిసి అమృతం కోసం క్షీరసాగరాన్ని మథించారు. మందర పర్వతం కవ్వంగా, వాసుకి సర్పం తాడుగా మారాయి.",
        "కానీ అమృతం రాకముందే సముద్రం లోతుల నుండి హాలాహలం అనే భయంకరమైన విషం పుట్టింది. దాని నల్లని పొగ లోకాలన్నిటా వ్యాపించి, ప్రాణులన్నీ ఊపిరాడక విలవిలలాడాయి. దేవతలు పరమశివుని శరణు వేడారు.",
        "మహాదేవుడు ఏమాత్రం సంకోచించకుండా ఆ విషాన్ని అరచేతిలోకి తీసుకుని తాగేశాడు. విషం లోపలికి దిగకుండా పార్వతీదేవి వెంటనే ఆయన కంఠాన్ని పట్టుకుంది. విషం కంఠంలోనే నిలిచిపోయి, ఆయన కంఠం నీలంగా మారింది.",
        "ఆ రోజు నుండి శివుడు నీలకంఠుడిగా పూజలందుకుంటున్నాడు. సృష్టి అంతా బ్రతకాలని లోకంలోని విషాన్ని తానే మింగిన దేవుడు ఆయన."
      ],
      en: [
        "Long ago, the devas and the asuras joined hands to churn the cosmic Ocean of Milk for amrita, the nectar of immortality. Mount Mandara became the churning rod and the great serpent Vasuki became the rope.",
        "But before any nectar appeared, a deadly poison called Halahala rose from the depths. Its black smoke spread across the worlds, and every living being began to choke. The gods ran to Lord Shiva for help.",
        "Without a moment's hesitation, Mahadev gathered the poison in his palm and drank it. Goddess Parvati quickly held his throat so the poison would not go down. It stayed there, and his throat turned blue.",
        "From that day, Shiva is worshipped as Neelkanth, the blue-throated one, who took the poison of the world so that all creation could live."
      ],
      hi: [
        "बहुत समय पहले देवताओं और असुरों ने मिलकर अमृत पाने के लिए क्षीरसागर का मंथन किया। मंदराचल पर्वत मथानी बना और नागराज वासुकि रस्सी।",
        "पर अमृत से पहले ही समुद्र की गहराई से हलाहल नाम का भयंकर विष निकला। उसका काला धुआँ सभी लोकों में फैल गया और हर प्राणी का दम घुटने लगा। देवता भगवान शिव की शरण में पहुँचे।",
        "महादेव ने बिना एक पल सोचे वह विष अपनी हथेली में लेकर पी लिया। माता पार्वती ने तुरंत उनका कंठ पकड़ लिया ताकि विष नीचे न उतरे। विष कंठ में ही रुक गया और उनका कंठ नीला हो गया।",
        "उसी दिन से शिव नीलकंठ कहलाए, वह देव जिन्होंने सृष्टि को बचाने के लिए संसार का विष स्वयं पी लिया।"
      ]
    }
  },
  {
    id: "ganesha-1", series: "divine", num: 2, hue: 32, deity: "Ganesha",
    title: { te: "ప్రథమ పూజ్యుడు గణపతి", en: "Ganesha: The First to Be Worshipped", hi: "प्रथम पूज्य गणेश" },
    tagline: { te: "ప్రతి శుభారంభం గణపతితోనే ఎందుకు?", en: "Why every new beginning starts with Ganesha." },
    poster: "media/02-ganesha-lotus.jpg",
    shorts: [{ title: "Ganesha on the Golden Lotus", src: "media/02-ganesha-lotus.mp4", poster: "media/02-ganesha-lotus.jpg", youtubeId: "ZYQlPa4mWAk" }],
    full: { title: "The Race Around the Universe", src: "", youtubeId: "" },
    mantras: [
      { text: "ॐ गं गणपतये नमः", sub: "Om Gam Ganapataye Namah" },
      { text: "वक्रतुण्ड महाकाय", sub: "O Lord of the curved trunk and mighty form" },
      { text: "निर्विघ्नं कुरु मे देव", sub: "Remove every obstacle from my path" }
    ],
    story: {
      te: [
        "ఒకసారి దేవతలలో మొదటి పూజ ఎవరికి చేయాలనే చర్చ వచ్చింది. పరమశివుడు తన ఇద్దరు కుమారులకు ఒక పోటీ పెట్టాడు: ముల్లోకాలను ముందుగా చుట్టి వచ్చినవారే విజేత.",
        "కుమారస్వామి వెంటనే నెమలిపై ఎక్కి ఆకాశంలోకి ఎగిరిపోయాడు. చిన్న ఎలుక వాహనమున్న గణపతి మాత్రం చిరునవ్వుతో అక్కడే నిలిచాడు.",
        "చేతులు జోడించి, తల్లిదండ్రులైన శివపార్వతుల చుట్టూ నెమ్మదిగా ప్రదక్షిణ చేసి నమస్కరించాడు. \"నా తల్లిదండ్రులే నా లోకం\" అన్నాడు.",
        "ఆయన జ్ఞానానికి, భక్తికి మెచ్చిన శివుడు వరమిచ్చాడు: ఇకపై ప్రతి పూజ, ప్రతి ప్రయాణం, ప్రతి కొత్త ప్రారంభం గణపతి పూజతోనే మొదలవుతుంది. అందుకే ఆయనను విఘ్నేశ్వరుడు అంటాం."
      ],
      en: [
        "Once, the gods could not agree on who should be worshipped first. Lord Shiva set a challenge for his two sons: whoever circled the whole universe first would win.",
        "Kartikeya leapt onto his peacock and flew off across the skies. Ganesha, whose vehicle was a little mouse, only smiled and stayed where he was.",
        "He folded his hands, walked slowly around his parents, Shiva and Parvati, and bowed. \"My mother and father are my whole universe,\" he said.",
        "Moved by his wisdom and devotion, Shiva blessed him: from that day, every prayer, every journey and every new beginning would start with Ganesha. That is why we call him Vighnaharta, the remover of obstacles."
      ],
      hi: [
        "एक बार देवताओं में यह प्रश्न उठा कि सबसे पहले किसकी पूजा हो। भगवान शिव ने अपने दोनों पुत्रों के सामने एक चुनौती रखी: जो सबसे पहले पूरे ब्रह्मांड की परिक्रमा करके लौटेगा, वही विजेता होगा।",
        "कार्तिकेय तुरंत अपने मोर पर बैठकर आकाश में उड़ चले। गणेश जी, जिनका वाहन एक छोटा-सा मूषक है, मुस्कुराकर वहीं रुके रहे।",
        "उन्होंने हाथ जोड़े, अपने माता-पिता शिव और पार्वती की धीरे-धीरे परिक्रमा की और प्रणाम किया। बोले, \"मेरे माता-पिता ही मेरा संपूर्ण ब्रह्मांड हैं।\"",
        "उनकी बुद्धि और भक्ति से प्रसन्न होकर शिव ने वरदान दिया: आज से हर पूजा, हर यात्रा और हर नई शुरुआत गणेश की पूजा से होगी। इसीलिए हम उन्हें विघ्नहर्ता कहते हैं।"
      ]
    }
  },
  {
    id: "hanuman-1", series: "divine", num: 3, hue: 18, deity: "Hanuman",
    title: { te: "సంజీవని తెచ్చిన హనుమంతుడు", en: "Hanuman and the Sanjeevani Mountain", hi: "संजीवनी लाए हनुमान" },
    tagline: { te: "లక్ష్మణుడి ప్రాణం కోసం పర్వతాన్నే ఎత్తాడు.", en: "He lifted a whole mountain to save Lakshmana." },
    poster: "media/hanuman-1.jpg",
    shorts: [{ title: "సంజీవని కోసం ద్రోణగిరిని ఎత్తిన హనుమంతుడు", youtubeId: "8tmKF4KPZYU", src: "", poster: "media/hanuman-1.jpg" }],
    full: { title: "Hanuman and the Sanjeevani Mountain", src: "", youtubeId: "" },
    mantras: [
      { text: "ॐ श्री हनुमते नमः", sub: "Salutations to Lord Hanuman" },
      { text: "लाय सजीवन लखन जियाये", sub: "You brought the Sanjeevani and revived Lakshmana (Hanuman Chalisa)" },
      { text: "जय श्री राम", sub: "Victory to Lord Rama" }
    ],
    story: {
      te: [
        "రామాయణ యుద్ధంలో లక్ష్మణుడు మూర్ఛపోయాడు. తమ్ముడిని ఒడిలోకి తీసుకుని శ్రీరాముడు కన్నీరు పెట్టుకున్నాడు.",
        "లక్ష్మణుడిని బ్రతికించగలిగేది హిమాలయాల్లో దొరికే సంజీవని మూలిక ఒక్కటే. హనుమంతుడు వెంటనే ఆకాశంలోకి ఎగిరి హిమాలయాలకు వెళ్ళాడు.",
        "ద్రోణగిరిపై ఎన్నో మూలికలు ఉన్నాయి. వాటిలో సంజీవని ఏదో గుర్తించలేక, హనుమంతుడు ఆ పర్వతాన్నే ఎత్తుకుని తిరిగి ఎగిరాడు.",
        "సంజీవనితో లక్ష్మణుడు కళ్ళు తెరిచాడు. వానర సైన్యం ఆనందంతో ఉప్పొంగింది. నిజమైన భక్తి ఉంటే అసాధ్యం కూడా సుసాధ్యమే. జై శ్రీరామ్!"
      ],
      en: [
        "In the great war of the Ramayana, Lakshmana falls unconscious. Lord Rama holds his brother in his lap and weeps.",
        "Only one thing can save him: the Sanjeevani herb, which grows in the Himalayas. Hanuman leaps into the sky and flies north at once.",
        "Many herbs grow on Mount Dronagiri. Unable to tell which one is the Sanjeevani, Hanuman lifts the whole mountain and flies back with it.",
        "With the Sanjeevani, Lakshmana opens his eyes and the Vanara army rejoices. With true devotion, even the impossible becomes possible. Jai Shri Ram!"
      ],
      hi: [
        "रामायण के युद्ध में लक्ष्मण मूर्छित हो जाते हैं। श्रीराम अपने भाई को गोद में लेकर रो पड़ते हैं।",
        "उन्हें केवल हिमालय में मिलने वाली संजीवनी बूटी ही बचा सकती है। हनुमान तुरंत आकाश में उड़कर हिमालय की ओर चल पड़ते हैं।",
        "द्रोणगिरि पर्वत पर अनेक जड़ी-बूटियाँ हैं। संजीवनी कौन-सी है, यह पहचान न पाने पर हनुमान पूरा पर्वत ही उठाकर लौट आते हैं।",
        "संजीवनी से लक्ष्मण आँखें खोलते हैं और वानर सेना खुशी से झूम उठती है। सच्ची भक्ति हो तो असंभव भी संभव हो जाता है। जय श्रीराम!"
      ]
    }
  },
  {
    id: "krishna-1", series: "divine", num: 4, hue: 205, deity: "Krishna",
    title: { te: "గోవర్ధన గిరిధారి కృష్ణుడు", en: "Krishna Lifts Govardhan Hill", hi: "गोवर्धनधारी कृष्ण" },
    tagline: { te: "చిటికెన వేలిపై కొండను ఎత్తి గోకులాన్ని కాపాడాడు.", en: "He held up a hill on his little finger to save Gokul." },
    poster: "media/krishna-1.jpg",
    shorts: [{ title: "గోవర్ధన గిరిని ఎత్తిన కృష్ణుడు", youtubeId: "BCsxrfPUiXA", src: "", poster: "media/krishna-1.jpg" }],
    full: { title: "Krishna Lifts Govardhan Hill", src: "", youtubeId: "" },
    mantras: [
      { text: "ॐ नमो भगवते वासुदेवाय", sub: "Om, I bow to Lord Vasudeva" },
      { text: "गोवर्धनधराय नमः", sub: "Salutations to the one who held up Govardhan" },
      { text: "हरे कृष्ण", sub: "Hare Krishna" }
    ],
    story: {
      te: [
        "ఇంద్రుడు కోపంతో గోకులంపై కుండపోత వర్షం కురిపించాడు. గోపాలురు, గోవులు భయంతో వణికిపోయారు.",
        "అప్పుడు చిన్ని కృష్ణుడు గోవర్ధన గిరిని తన చిటికెన వేలిపై ఎత్తాడు.",
        "ఏడు రోజుల పాటు అందరూ ఆ కొండ కింద సురక్షితంగా ఉన్నారు.",
        "ఇంద్రుడు తన తప్పు తెలుసుకుని కృష్ణుని శరణు వేడాడు. హరే కృష్ణ!"
      ],
      en: [
        "In his anger, Indra pours heavy rain on Gokul. The cowherds and their cows tremble with fear.",
        "Then little Krishna lifts Govardhan hill on his little finger.",
        "For seven days, everyone stays safe under the hill.",
        "Indra sees his mistake and takes refuge in Krishna. Hare Krishna!"
      ],
      hi: [
        "क्रोध में इंद्र गोकुल पर मूसलाधार वर्षा करते हैं। ग्वाले और गायें भय से काँप उठते हैं।",
        "तब नन्हे कृष्ण गोवर्धन पर्वत को अपनी छोटी उँगली पर उठा लेते हैं।",
        "सात दिनों तक सब लोग उस पर्वत के नीचे सुरक्षित रहते हैं।",
        "इंद्र अपनी भूल समझकर कृष्ण की शरण में आते हैं। हरे कृष्ण!"
      ]
    }
  },
  {
    id: "gajendra-1", series: "divine", num: 5, hue: 265, deity: "Vishnu",
    title: { te: "గజేంద్ర మోక్షం", en: "Gajendra and Lord Vishnu", hi: "गजेंद्र मोक्ष" },
    tagline: { te: "మనస్ఫూర్తిగా పిలిస్తే దేవుడు తప్పక వస్తాడు.", en: "Call with all your heart, and God will surely come." },
    poster: "media/gajendra-1.jpg",
    shorts: [{ title: "గజేంద్రుని కాపాడిన శ్రీమహావిష్ణువు", youtubeId: "B0msR3KuO8M", src: "", poster: "media/gajendra-1.jpg" }],
    full: { title: "Gajendra and Lord Vishnu", src: "", youtubeId: "" },
    mantras: [
      { text: "नारायणाखिलगुरो भगवन्नमस्ते", sub: "Narayana, teacher of all, Lord, I bow to you: Gajendra's call (Bhagavatam 8.3.32)" },
      { text: "ॐ नमो नारायणाय", sub: "Om, I bow to Narayana" }
    ],
    story: {
      te: [
        "గజేంద్రుడు అనే ఏనుగుల రాజు, తన పరివారంతో సరస్సులో ఆడుకుంటున్నాడు. హఠాత్తుగా ఒక మొసలి అతని కాలిని గట్టిగా పట్టుకుంది.",
        "పోరాడి అలసిపోయిన గజేంద్రుడు, ఒక తామర పువ్వు ఎత్తి శ్రీహరిని పిలిచాడు.",
        "ఆ పిలుపు విని శ్రీమహావిష్ణువు గరుడునిపై వేగంగా వచ్చాడు. సుదర్శన చక్రంతో మొసలిని సంహరించి, గజేంద్రుని కాపాడాడు.",
        "మనస్ఫూర్తిగా పిలిస్తే దేవుడు తప్పక వస్తాడు. ఓం నమో నారాయణాయ!"
      ],
      en: [
        "Gajendra, king of the elephants, is playing in a lake with his family. Suddenly a crocodile grabs his leg and will not let go.",
        "Worn out from the fight, Gajendra lifts a lotus and calls out to Srihari.",
        "Lord Vishnu hears him and comes swiftly on Garuda. With the Sudarshana Chakra he ends the crocodile and saves Gajendra.",
        "Call with all your heart, and God will surely come. Om Namo Narayanaya!"
      ],
      hi: [
        "हाथियों के राजा गजेंद्र अपने परिवार के साथ सरोवर में खेल रहे हैं। अचानक एक मगरमच्छ उनका पैर कसकर पकड़ लेता है।",
        "लड़ते-लड़ते थक चुके गजेंद्र एक कमल उठाकर श्रीहरि को पुकारते हैं।",
        "वह पुकार सुनकर भगवान विष्णु गरुड़ पर सवार होकर तुरंत आते हैं। सुदर्शन चक्र से मगरमच्छ का संहार करके वे गजेंद्र को बचा लेते हैं।",
        "सच्चे मन से पुकारो तो भगवान अवश्य आते हैं। ॐ नमो नारायणाय!"
      ]
    }
  },
  {
    id: "ganga-1", series: "divine", num: 6, hue: 195, deity: "Shiva",
    title: { te: "గంగావతరణం", en: "Ganga Comes Down to Earth", hi: "गंगावतरण" },
    tagline: { te: "గంగమ్మ వేగాన్ని తన జటాజూటంలో ఆపిన శివుడు.", en: "Shiva holds the mighty Ganga in his matted hair." },
    poster: "media/ganga-1.jpg",
    shorts: [{ title: "గంగను జటాజూటంలో బంధించిన శివుడు", youtubeId: "6YULYDhuNW0", src: "", poster: "media/ganga-1.jpg" }],
    full: { title: "Ganga Comes Down to Earth", src: "", youtubeId: "" },
    mantras: [
      { text: "गङ्गाधराय नमः", sub: "Salutations to the one who bears the Ganga" },
      { text: "ॐ नमः शिवाय", sub: "Om Namah Shivaya" },
      { text: "हर हर महादेव", sub: "Hara Hara Mahadeva" }
    ],
    story: {
      te: [
        "తన పూర్వీకుల మోక్షం కోసం భగీరథుడు ఎన్నో ఏళ్ళు కఠోర తపస్సు చేశాడు. గంగమ్మ భూమికి రావడానికి ఒప్పుకుంది.",
        "కానీ ఆ వేగాన్ని భూమి తట్టుకోలేదు. అప్పుడు పరమశివుడు గంగను తన జటాజూటంలో బంధించాడు.",
        "తర్వాత ఆమెను నెమ్మదిగా భూమిపైకి విడిచాడు.",
        "గంగమ్మ భగీరథుని వెంట నడిచి, అతని పూర్వీకులకు మోక్షం ప్రసాదించింది. హర హర మహాదేవ!"
      ],
      en: [
        "Bhagiratha prays for many years to free his ancestors. At last, Mother Ganga agrees to come down to earth.",
        "But the earth cannot bear her force. So Lord Shiva catches Ganga in his matted hair.",
        "Then he gently lets her flow down to the earth.",
        "Ganga follows Bhagiratha and frees his ancestors. Hara Hara Mahadeva!"
      ],
      hi: [
        "अपने पूर्वजों के मोक्ष के लिए भगीरथ वर्षों तक कठोर तपस्या करते हैं। माता गंगा पृथ्वी पर आने के लिए मान जाती हैं।",
        "पर पृथ्वी उनका वेग सह नहीं सकती। तब भगवान शिव गंगा को अपनी जटाओं में बाँध लेते हैं।",
        "फिर वे उन्हें धीरे-धीरे पृथ्वी पर छोड़ते हैं।",
        "गंगा भगीरथ के पीछे-पीछे चलती हैं और उनके पूर्वजों को मोक्ष देती हैं। हर हर महादेव!"
      ]
    }
  }
];

/* Channel links. `latest` lists the episodes shown first on the home page. */
window.AIGODS_LINKS = {
  latest: ["gajendra-1", "ganga-1"],
  youtube: "https://www.youtube.com/channel/UCSAAj0Oa6yoD9D22X4idIQw",
  email: "vistro.channel@gmail.com"
};
