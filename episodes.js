/*
 * AIGodsStudio episodes.
 *
 * Each episode has Shorts (vertical) and one Full video (horizontal).
 * - For a video file in this site, set `src` (and `poster`).
 * - For a YouTube upload, set `youtubeId` (the ID after youtube.com/shorts/ or watch?v=).
 *   YouTube wins when both are set.
 * - Leave both empty to show "Coming soon".
 *
 * Story text: `story.en` (English), `story.te` (Telugu), `story.hi` (Hindi).
 * Other languages open in Google Translate from the English text.
 */
window.AIGODS_EPISODES = [
  {
    id: "ep-01",
    num: 1,
    hue: 220,
    deity: "Shiva",
    title: { en: "Neelkanth: The Blue-Throated One", te: "నీలకంఠుడు", hi: "नीलकंठ" },
    tagline: "He drank the poison to save the world.",
    poster: "media/01-shiva-neelkanth.jpg",
    shorts: [
      { title: "He Drank the Poison", src: "media/01-shiva-neelkanth.mp4", poster: "media/01-shiva-neelkanth.jpg", youtubeId: "" }
    ],
    full: { title: "Samudra Manthan: The Churning of the Ocean", src: "", youtubeId: "" },
    mantras: [
      { text: "नीलकण्ठाय नमः", sub: "Salutations to the Blue-Throated One" },
      { text: "विषं पीत्वा जगद्रक्षितम्", sub: "He drank the poison and saved the world" },
      { text: "ॐ नमः शिवाय", sub: "Om Namah Shivaya" }
    ],
    story: {
      en: [
        "Long ago, the devas and the asuras joined hands to churn the cosmic Ocean of Milk for amrita, the nectar of immortality. Mount Mandara became the churning rod and the great serpent Vasuki became the rope.",
        "But before any nectar appeared, a deadly poison called Halahala rose from the depths. Its black smoke spread across the worlds, and every living being began to choke. The gods ran to Lord Shiva for help.",
        "Without a moment's hesitation, Mahadev gathered the poison in his palm and drank it. Goddess Parvati quickly held his throat so the poison would not go down. It stayed there, and his throat turned blue.",
        "From that day, Shiva is worshipped as Neelkanth, the blue-throated one, who took the poison of the world so that all creation could live."
      ],
      te: [
        "పూర్వం దేవతలు, రాక్షసులు కలిసి అమృతం కోసం క్షీరసాగరాన్ని మథించారు. మందర పర్వతం కవ్వంగా, వాసుకి సర్పం తాడుగా మారాయి.",
        "కానీ అమృతం రాకముందే సముద్రం లోతుల నుండి హాలాహలం అనే భయంకరమైన విషం పుట్టింది. దాని నల్లని పొగ లోకాలన్నిటా వ్యాపించి, ప్రాణులన్నీ ఊపిరాడక విలవిలలాడాయి. దేవతలు పరమశివుని శరణు వేడారు.",
        "మహాదేవుడు ఏమాత్రం సంకోచించకుండా ఆ విషాన్ని అరచేతిలోకి తీసుకుని తాగేశాడు. విషం లోపలికి దిగకుండా పార్వతీదేవి వెంటనే ఆయన కంఠాన్ని పట్టుకుంది. విషం కంఠంలోనే నిలిచిపోయి, ఆయన కంఠం నీలంగా మారింది.",
        "ఆ రోజు నుండి శివుడు నీలకంఠుడిగా పూజలందుకుంటున్నాడు. సృష్టి అంతా బ్రతకాలని లోకంలోని విషాన్ని తానే మింగిన దేవుడు ఆయన."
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
    id: "ep-02",
    num: 2,
    hue: 32,
    deity: "Ganesha",
    title: { en: "Ganesha: The First to Be Worshipped", te: "ప్రథమ పూజ్యుడు గణపతి", hi: "प्रथम पूज्य गणेश" },
    tagline: "Why every new beginning starts with Ganesha.",
    poster: "media/02-ganesha-lotus.jpg",
    shorts: [
      { title: "Ganesha on the Golden Lotus", src: "media/02-ganesha-lotus.mp4", poster: "media/02-ganesha-lotus.jpg", youtubeId: "" }
    ],
    full: { title: "The Race Around the Universe", src: "", youtubeId: "" },
    mantras: [
      { text: "ॐ गं गणपतये नमः", sub: "Om Gam Ganapataye Namah" },
      { text: "वक्रतुण्ड महाकाय", sub: "O Lord of the curved trunk and mighty form" },
      { text: "निर्विघ्नं कुरु मे देव", sub: "Remove every obstacle from my path" }
    ],
    story: {
      en: [
        "Once, the gods could not agree on who should be worshipped first. Lord Shiva set a challenge for his two sons: whoever circled the whole universe first would win.",
        "Kartikeya leapt onto his peacock and flew off across the skies. Ganesha, whose vehicle was a little mouse, only smiled and stayed where he was.",
        "He folded his hands, walked slowly around his parents, Shiva and Parvati, and bowed. \"My mother and father are my whole universe,\" he said.",
        "Moved by his wisdom and devotion, Shiva blessed him: from that day, every prayer, every journey and every new beginning would start with Ganesha. That is why we call him Vighnaharta, the remover of obstacles."
      ],
      te: [
        "ఒకసారి దేవతలలో మొదటి పూజ ఎవరికి చేయాలనే చర్చ వచ్చింది. పరమశివుడు తన ఇద్దరు కుమారులకు ఒక పోటీ పెట్టాడు: ముల్లోకాలను ముందుగా చుట్టి వచ్చినవారే విజేత.",
        "కుమారస్వామి వెంటనే నెమలిపై ఎక్కి ఆకాశంలోకి ఎగిరిపోయాడు. చిన్న ఎలుక వాహనమున్న గణపతి మాత్రం చిరునవ్వుతో అక్కడే నిలిచాడు.",
        "చేతులు జోడించి, తల్లిదండ్రులైన శివపార్వతుల చుట్టూ నెమ్మదిగా ప్రదక్షిణ చేసి నమస్కరించాడు. \"నా తల్లిదండ్రులే నా లోకం\" అన్నాడు.",
        "ఆయన జ్ఞానానికి, భక్తికి మెచ్చిన శివుడు వరమిచ్చాడు: ఇకపై ప్రతి పూజ, ప్రతి ప్రయాణం, ప్రతి కొత్త ప్రారంభం గణపతి పూజతోనే మొదలవుతుంది. అందుకే ఆయనను విఘ్నేశ్వరుడు అంటాం."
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
    id: "ep-03",
    num: 3,
    hue: 45,
    deity: "Krishna",
    title: { en: "The Gita at Kurukshetra", te: "కురుక్షేత్రంలో భగవద్గీత", hi: "कुरुक्षेत्र में गीता" },
    tagline: "Krishna's message to Arjuna on the battlefield.",
    poster: "",
    shorts: [
      { title: "Krishna's Message to Arjuna", src: "", poster: "", youtubeId: "" }
    ],
    full: { title: "Mahabharata: The Song of God", src: "", youtubeId: "" },
    mantras: [
      { text: "यदा यदा हि धर्मस्य ग्लानिर्भवति भारत", sub: "Whenever dharma declines, O Bharata (4.7)" },
      { text: "परित्राणाय साधूनां विनाशाय च दुष्कृताम्", sub: "To protect the good and end the wicked (4.8)" },
      { text: "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन", sub: "Your right is to action alone, never to its fruits (2.47)" }
    ],
    story: {
      en: [
        "On the field of Kurukshetra, two great armies stood face to face at dawn. Lord Krishna drove Arjuna's golden chariot, pulled by four white horses, into the space between them.",
        "Arjuna looked across and saw his grandfather Bhishma, his teacher Drona, his cousins and his friends. His hands trembled and the mighty Gandiva bow slipped from his grip. \"How can I fight my own family?\" he asked.",
        "Krishna smiled and spoke the Bhagavad Gita. He taught that the soul never dies, that one must do one's duty without clinging to its fruits, and that whenever dharma declines, He comes again to restore it.",
        "Then He revealed His Vishwaroopa, a cosmic form that held all the stars and worlds. Arjuna's doubt melted away. He rose, lifted his bow and blew his conch, ready to do his duty."
      ],
      te: [
        "కురుక్షేత్ర రణభూమిలో తెల్లవారుజామున రెండు మహా సైన్యాలు ఎదురెదురుగా నిలిచాయి. నాలుగు తెల్లని గుర్రాలు లాగే అర్జునుని బంగారు రథాన్ని శ్రీకృష్ణుడు రెండు సైన్యాల మధ్యకు నడిపించాడు.",
        "ఎదురుగా తాత భీష్ముడు, గురువు ద్రోణుడు, బంధువులు, స్నేహితులు కనిపించారు. అర్జునుని చేతులు వణికాయి, గాండీవం జారిపోయింది. \"నా సొంతవాళ్లతో నేనెలా యుద్ధం చేయగలను?\" అని అడిగాడు.",
        "శ్రీకృష్ణుడు చిరునవ్వుతో భగవద్గీతను బోధించాడు. ఆత్మకు మరణం లేదని, ఫలితంపై ఆశ లేకుండా కర్తవ్యం చేయాలని, ధర్మం క్షీణించినప్పుడల్లా దాన్ని నిలబెట్టడానికి తాను మళ్ళీ మళ్ళీ అవతరిస్తానని చెప్పాడు.",
        "ఆ తర్వాత నక్షత్రాలను, లోకాలన్నిటినీ తనలో నింపుకున్న విశ్వరూపాన్ని చూపించాడు. అర్జునుని సందేహాలు కరిగిపోయాయి. అతను లేచి, గాండీవం ఎత్తి, శంఖం పూరించి తన ధర్మాన్ని నిర్వర్తించడానికి సిద్ధమయ్యాడు."
      ],
      hi: [
        "कुरुक्षेत्र के मैदान में भोर के समय दो विशाल सेनाएँ आमने-सामने खड़ी थीं। श्रीकृष्ण चार सफ़ेद घोड़ों वाले अर्जुन के स्वर्ण रथ को दोनों सेनाओं के बीच ले आए।",
        "सामने अर्जुन ने अपने पितामह भीष्म, गुरु द्रोण, भाइयों और मित्रों को देखा। उनके हाथ काँपने लगे और गांडीव धनुष हाथ से छूट गया। \"मैं अपने ही परिवार से कैसे लड़ूँ?\" उन्होंने पूछा।",
        "श्रीकृष्ण ने मुस्कुराकर भगवद्गीता का उपदेश दिया। उन्होंने बताया कि आत्मा कभी नहीं मरती, फल की चिंता किए बिना कर्तव्य करना चाहिए, और जब-जब धर्म की हानि होती है, वे धर्म की स्थापना के लिए फिर अवतार लेते हैं।",
        "फिर उन्होंने अपना विश्वरूप दिखाया, जिसमें सारे तारे और लोक समाए थे। अर्जुन के सारे संशय मिट गए। वे उठे, गांडीव उठाया और शंख बजाकर अपने कर्तव्य के लिए तैयार हो गए।"
      ]
    }
  }
];

/* Channel links. Replace with your real URLs. */
window.AIGODS_LINKS = {
  youtube: "https://www.youtube.com/channel/UCSAAj0Oa6yoD9D22X4idIQw",
  email: "vistro.channel@gmail.com"
};
