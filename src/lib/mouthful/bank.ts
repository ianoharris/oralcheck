/**
 * Mouthful: the daily oral-health naming game (/interactive/mouthful).
 *
 * Each prompt asks for one answer. Points are set by hand for how rarely people would say an answer: the everyday
 * word scores low, the clinical term or the overlooked answer scores high ("tongue" 1, "gingiva" 7). Every answer
 * carries a short fact, and every prompt names the source its facts were checked against. Facts must stay inside
 * what the named source says; epidemiology figures follow src/lib/seerStats.ts.
 *
 * Spanish and Portuguese live in bank.es.ts and bank.pt.ts, merged on top by localize.ts.
 *
 * Days rotate through PROMPTS seven at a time, so the bank needs 7 more prompts for every extra day before repeats.
 */
/** `key` is the English name, set by localize(); the tally counts answers by it. */
export type MouthfulAnswer = { accept: string[]; points: number; name: string; fact?: string; key?: string };
export type MouthfulPrompt = { id: string; topic: string; prompt: string; source: string; answers: MouthfulAnswer[] };

const A = (accept: string[], points: number, name: string, fact?: string): MouthfulAnswer => ({ accept, points, name, fact });

export const PROMPTS: MouthfulPrompt[] = [
  // ---- day 1 ----
  {
    id: "exam-places", topic: "The exam", prompt: "Name a place in your mouth or neck a dentist checks for cancer.",
    source: "NIDCR (NIH), The Oral Cancer Exam; StatPearls, Anatomy, Head and Neck, Oral Cavity",
    answers: [
      A(["tongue"], 1, "Tongue", "The sides of the tongue are one of the most common places for mouth cancer."),
      A(["lips", "lip"], 1, "Lips", "The lower lip gets the most sun, and sun is a lip cancer risk."),
      A(["gums", "gum"], 2, "Gums", "Checked all the way around, front and back."),
      A(["gingiva", "gingivae"], 7, "Gingiva", "The clinical word for the gums."),
      A(["cheeks", "cheek", "inside of cheek", "inside cheeks", "inner cheek"], 2, "Inside the cheeks", "Pulled out to see the lining."),
      A(["buccal mucosa", "buccal"], 9, "Buccal mucosa", "The lining inside the cheeks."),
      A(["roof of mouth", "roof", "palate"], 3, "Roof of the mouth", "Front is the hard palate, back is the soft palate."),
      A(["hard palate", "soft palate"], 6, "Hard or soft palate", "The two halves of the roof of the mouth."),
      A(["floor of mouth", "under tongue", "underneath tongue"], 5, "Floor of the mouth", "Under the tongue, one of the higher-risk spots."),
      A(["sides of tongue", "side of tongue", "edges of tongue"], 5, "Sides of the tongue", "Pulled out with gauze to see both edges."),
      A(["lateral border", "lateral borders", "lateral tongue", "lateral border of tongue"], 9, "Lateral border of the tongue", "The clinical name for the sides."),
      A(["throat", "back of throat"], 2, "Throat", "The part you see when you say ahh."),
      A(["oropharynx"], 9, "Oropharynx", "The middle of the throat: tonsils, back of the tongue and soft palate. Where most HPV-linked throat cancers start."),
      A(["tonsils", "tonsil"], 4, "Tonsils", "Part of the oropharynx."),
      A(["uvula"], 5, "Uvula", "The tag hanging from the back of the soft palate."),
      A(["neck", "lymph nodes", "lymph node", "glands", "neck glands"], 4, "Neck and lymph nodes", "Felt for lumps on both sides."),
      A(["jaw", "jawline"], 3, "Jaw", "Felt along the jawline."),
      A(["salivary glands", "salivary gland", "parotid", "submandibular gland"], 8, "Salivary glands", "Felt under the jaw and in front of the ears."),
      A(["retromolar trigone", "retromolar"], 10, "Retromolar trigone", "The small patch behind the last lower molar. Easy to miss."),
    ],
  },
  {
    id: "risk-factors", topic: "Risk", prompt: "Name a known risk factor for mouth or throat cancer.",
    source: "American Cancer Society, Risk Factors for Oral Cavity and Oropharyngeal Cancers",
    answers: [
      A(["smoking", "cigarettes", "cigarette", "smoke", "tobacco"], 1, "Smoking and tobacco", "The best-known one."),
      A(["alcohol", "drinking", "booze", "liquor"], 2, "Alcohol", "Risk rises with how much you drink, and multiplies with smoking."),
      A(["hpv", "human papillomavirus", "papillomavirus"], 3, "HPV", "The main cause of throat (oropharyngeal) cancers in the US."),
      A(["chewing tobacco", "dip", "chew", "snuff", "smokeless tobacco"], 4, "Smokeless tobacco", "Linked to cancers of the cheek, gums and inner lips."),
      A(["cigars", "cigar", "pipe", "pipes"], 5, "Cigars and pipes", "Pipe smoking is linked to cancer of the part of the lips that touches the stem."),
      A(["betel", "betel quid", "areca", "areca nut", "paan", "gutka", "gutkha"], 8, "Betel quid and areca nut", "Common in South and Southeast Asia; raises risk with or without tobacco."),
      A(["sun", "sunlight", "uv", "sun exposure", "sunburn"], 7, "Sun on the lips", "Lip cancer, mostly on the lower lip, is linked to sun."),
      A(["weak immune system", "weakened immune system", "immune system", "organ transplant", "transplant"], 7, "A weakened immune system", "Including medicines taken after an organ transplant."),
      A(["immunosuppression", "immunocompromised", "immunodeficiency"], 9, "Immunosuppression", "The clinical term for a weakened immune system."),
      A(["age", "getting older", "old age"], 4, "Age", "The average age at diagnosis is in the mid-60s, but younger people get it too."),
      A(["male", "being male", "men", "sex"], 6, "Being male", "Men are diagnosed more than twice as often as women."),
      A(["poor diet", "diet", "low fruit", "not eating vegetables", "nutrition"], 7, "A diet low in fruit and vegetables"),
      A(["graft versus host disease", "gvhd"], 10, "Graft-versus-host disease", "A complication after a stem cell transplant."),
      A(["fanconi anemia", "dyskeratosis congenita"], 10, "Fanconi anemia, dyskeratosis congenita", "Rare inherited conditions with a very high risk of mouth cancer."),
    ],
  },
  {
    id: "white-patch", topic: "Look-alikes", prompt: "Name something that can cause a white patch in the mouth.",
    source: "Cleveland Clinic (Oral thrush, Leukoplakia, Oral lichen planus); American Cancer Society",
    answers: [
      A(["thrush", "oral thrush", "yeast", "yeast infection"], 2, "Thrush", "A yeast infection. Usually wipes off, leaving a red spot."),
      A(["candida", "candidiasis", "oral candidiasis"], 7, "Candidiasis", "The clinical name for thrush."),
      A(["cheek biting", "biting", "biting cheek", "rubbing"], 4, "Cheek biting or rubbing", "A white line or rough patch where the teeth meet the cheek."),
      A(["linea alba"], 9, "Linea alba", "The white line along the cheek where the back teeth meet. Harmless."),
      A(["burn", "pizza burn", "hot food"], 4, "A burn", "From hot food or drink; heals within days."),
      A(["canker sore", "canker", "ulcer", "mouth ulcer"], 3, "A canker sore", "A white or yellow center with a red ring; heals in one to two weeks."),
      A(["aphthous", "aphthous ulcer", "aphthous stomatitis"], 8, "Aphthous ulcer", "The clinical name for a canker sore."),
      A(["leukoplakia"], 6, "Leukoplakia", "A white patch that will not scrape off. Some turn into cancer, so it gets checked."),
      A(["lichen planus", "oral lichen planus"], 7, "Lichen planus", "Lacy white lines, often on both cheeks."),
      A(["smokers palate", "nicotinic stomatitis"], 9, "Smoker's palate", "A white roof of the mouth with red dots, from the heat of pipes and cigars."),
      A(["leukoedema"], 10, "Leukoedema", "A filmy grey-white lining on both cheeks that fades when stretched. Harmless."),
      A(["cancer", "oral cancer", "mouth cancer"], 5, "Cancer", "Rarely, which is why a white patch that lasts two weeks gets checked."),
    ],
  },
  {
    id: "hpv-vaccine", topic: "HPV", prompt: "Name a cancer the HPV vaccine helps prevent.",
    source: "CDC, HPV Vaccine; CDC, Cancers Caused by HPV",
    answers: [
      A(["cervical", "cervical cancer", "cervix"], 1, "Cervical"),
      A(["throat", "throat cancer", "mouth", "oral", "oral cancer", "head and neck"], 4, "Throat", "HPV now causes most throat cancers in the US."),
      A(["oropharyngeal", "oropharyngeal cancer", "oropharynx"], 8, "Oropharyngeal", "The medical name for the throat cancers HPV causes."),
      A(["anal", "anal cancer"], 6, "Anal", "HPV causes most anal cancers."),
      A(["penile", "penile cancer"], 8, "Penile", "HPV causes many of them."),
      A(["vulvar", "vulvar cancer", "vulva"], 7, "Vulvar", "Many are caused by HPV."),
      A(["vaginal", "vaginal cancer", "vagina"], 7, "Vaginal", "Most are caused by HPV."),
    ],
  },
  {
    id: "warning-signs", topic: "Warning signs", prompt: "Name a warning sign of mouth or throat cancer.",
    source: "American Cancer Society, Signs and Symptoms of Oral Cavity and Oropharyngeal Cancers",
    answers: [
      A(["sore", "sore that wont heal", "mouth sore", "ulcer"], 2, "A sore that won't heal", "The most common sign. Two weeks is the line."),
      A(["lump", "bump", "lump in mouth", "thickening"], 2, "A lump or thickening"),
      A(["white patch", "white spot"], 3, "A white patch", "Gets checked if it will not scrape off or lasts two weeks."),
      A(["leukoplakia"], 7, "Leukoplakia", "A white patch that will not scrape off."),
      A(["red patch", "red spot"], 5, "A red patch", "Less common than white patches, and more often serious."),
      A(["erythroplakia"], 9, "Erythroplakia", "The clinical name for a red patch."),
      A(["neck lump", "lump in neck", "swollen lymph node"], 4, "A lump in the neck", "Often the first sign of HPV throat cancer."),
      A(["sore throat", "persistent sore throat", "throat pain"], 3, "A sore throat that won't go away"),
      A(["trouble swallowing", "hard to swallow", "difficulty swallowing", "painful swallowing"], 4, "Trouble swallowing"),
      A(["dysphagia", "odynophagia"], 9, "Dysphagia", "The clinical word for trouble swallowing (odynophagia: painful swallowing)."),
      A(["bleeding", "mouth bleeding"], 4, "Bleeding"),
      A(["numbness", "numb", "numb tongue", "numb lip"], 6, "Numbness", "In the tongue, lip or another part of the mouth."),
      A(["loose teeth", "loose tooth"], 6, "Loose teeth"),
      A(["dentures dont fit", "dentures", "denture"], 8, "Dentures that stop fitting"),
      A(["ear pain", "earache"], 7, "Pain in one ear", "Pain can travel along shared nerves."),
      A(["hoarse", "hoarseness", "voice change", "voice changes"], 5, "Voice changes or hoarseness"),
      A(["jaw pain", "jaw swelling", "stiff jaw"], 6, "Jaw pain, swelling or stiffness"),
      A(["trismus", "lockjaw"], 10, "Trismus", "Trouble opening the mouth fully."),
      A(["weight loss", "losing weight"], 6, "Weight loss"),
    ],
  },
  {
    id: "tobacco-products", topic: "Tobacco", prompt: "Name a tobacco or nicotine product.",
    source: "CDC, Smoking and Tobacco Use; American Cancer Society",
    answers: [
      A(["cigarettes", "cigarette", "cigs"], 1, "Cigarettes"),
      A(["vape", "vapes", "e cigarette", "ecig", "vaping", "juul"], 1, "Vapes", "The long-term effects on the mouth are not known yet."),
      A(["cigar", "cigars", "cigarillo", "cigarillos"], 3, "Cigars and cigarillos"),
      A(["chewing tobacco", "chew", "dip", "snuff", "smokeless"], 3, "Chewing tobacco, dip and snuff", "Held against the gum and cheek."),
      A(["nicotine pouches", "pouches", "zyn", "nicotine pouch"], 4, "Nicotine pouches", "Tobacco-free; their long-term effects are still being studied."),
      A(["pipe", "pipes", "pipe tobacco"], 4, "Pipe"),
      A(["hookah", "shisha", "waterpipe", "water pipe"], 5, "Hookah", "One session can mean far more smoke than a single cigarette."),
      A(["snus"], 7, "Snus", "A moist Swedish snuff. Studies of Swedish snus show no clear rise in mouth cancer; other smokeless products differ."),
      A(["bidi", "bidis", "beedi"], 9, "Bidis", "Thin hand-rolled cigarettes from South Asia."),
      A(["kretek", "clove cigarettes"], 9, "Kreteks (clove cigarettes)"),
      A(["gutka", "gutkha", "paan with tobacco"], 9, "Gutka", "Areca nut mixed with tobacco."),
    ],
  },
  {
    id: "tongue-parts", topic: "Anatomy", prompt: "Name a part of the tongue.",
    source: "StatPearls, Anatomy, Head and Neck, Tongue (NCBI Bookshelf)",
    answers: [
      A(["tip", "tip of tongue"], 1, "Tip"),
      A(["apex"], 8, "Apex", "The anatomical name for the tip."),
      A(["taste buds", "taste bud"], 2, "Taste buds"),
      A(["top", "top of tongue"], 2, "Top"),
      A(["dorsum", "dorsal surface"], 9, "Dorsum", "The anatomical name for the top."),
      A(["back", "back of tongue", "base", "base of tongue", "root"], 3, "Back or base", "The base is part of the oropharynx."),
      A(["sides", "side", "edges"], 4, "Sides", "One of the most common places mouth cancer starts."),
      A(["lateral border", "lateral borders", "lateral margin"], 8, "Lateral borders", "The anatomical name for the sides."),
      A(["underside", "bottom", "under"], 4, "Underside", "Thin lining with visible veins."),
      A(["ventral surface", "ventral"], 9, "Ventral surface", "The anatomical name for the underside."),
      A(["frenulum", "lingual frenulum"], 8, "Frenulum", "The fold that ties the tongue to the floor of the mouth."),
      A(["papillae", "bumps"], 6, "Papillae", "The bumps on top."),
      A(["filiform", "filiform papillae"], 9, "Filiform papillae", "Tiny cones that make it rough. No taste buds."),
      A(["fungiform", "fungiform papillae"], 9, "Fungiform papillae", "Mushroom-shaped bumps that do carry taste buds."),
      A(["circumvallate", "circumvallate papillae", "vallate"], 10, "Circumvallate papillae", "The big V-shaped row at the back."),
      A(["median sulcus", "midline groove"], 9, "Median sulcus", "The groove down the middle."),
      A(["muscle", "muscles", "genioglossus"], 7, "Its muscles", "Eight of them, working together."),
    ],
  },
  // ---- day 2 ----
  {
    id: "saliva-jobs", topic: "Saliva", prompt: "Name a job your saliva does.",
    source: "Cleveland Clinic, Saliva; NIDCR (NIH), Dry Mouth",
    answers: [
      A(["keeps mouth wet", "moisture", "keeps mouth moist", "wet"], 1, "Keeps your mouth wet"),
      A(["digestion", "digest food", "breaks down food"], 1, "Starts digestion"),
      A(["amylase", "breaks down starch", "enzymes"], 7, "Amylase", "The enzyme that starts breaking down starch."),
      A(["washes food away", "cleans mouth", "rinses", "cleaning"], 2, "Washes food away"),
      A(["fights germs", "kills bacteria", "fights bacteria", "antibacterial"], 3, "Keeps germs in check"),
      A(["swallowing", "helps swallow"], 3, "Helps you swallow"),
      A(["talking", "speech", "speaking"], 4, "Helps you talk"),
      A(["taste", "tasting"], 4, "Helps you taste", "Flavors dissolve in saliva to reach the taste buds."),
      A(["protects teeth", "protects enamel", "strengthens teeth"], 3, "Protects your teeth"),
      A(["remineralization", "remineralizes", "calcium and phosphate", "minerals"], 8, "Remineralization", "It carries calcium and phosphate back into enamel."),
      A(["neutralizes acid", "buffers acid", "buffering"], 7, "Neutralizes acid"),
      A(["lubrication", "lubricates"], 5, "Lubrication"),
    ],
  },
  {
    id: "dry-mouth", topic: "Dry mouth", prompt: "Name a cause of dry mouth.",
    source: "NIDCR (NIH), Dry Mouth",
    answers: [
      A(["dehydration", "not drinking water", "thirst"], 1, "Dehydration"),
      A(["medicine", "medicines", "medication", "medications", "pills", "drugs"], 2, "Medicines", "Hundreds of medicines can cause it. The most common cause."),
      A(["antihistamines", "allergy medicine"], 6, "Antihistamines"),
      A(["antidepressants"], 6, "Antidepressants"),
      A(["blood pressure medicine", "blood pressure medication", "diuretics"], 7, "Blood pressure medicines"),
      A(["radiation", "radiation therapy", "radiotherapy"], 6, "Radiation to the head and neck"),
      A(["chemotherapy", "chemo"], 6, "Chemotherapy"),
      A(["sjogrens", "sjogren", "sjogrens syndrome", "sjogrens disease"], 9, "Sjogren's disease", "An immune condition that attacks the glands that make saliva and tears."),
      A(["diabetes"], 5, "Diabetes"),
      A(["mouth breathing", "breathing through mouth", "snoring"], 4, "Breathing through your mouth"),
      A(["smoking", "tobacco"], 3, "Smoking"),
      A(["alcohol", "drinking"], 3, "Alcohol"),
      A(["caffeine", "coffee"], 3, "Caffeine"),
      A(["hiv", "hiv aids"], 9, "HIV"),
    ],
  },
  {
    id: "tooth-types", topic: "Teeth", prompt: "Name a type of tooth.",
    source: "Cleveland Clinic, Teeth",
    answers: [
      A(["molar", "molars"], 1, "Molar"),
      A(["wisdom tooth", "wisdom teeth"], 2, "Wisdom tooth"),
      A(["third molar", "third molars"], 7, "Third molar", "The clinical name for a wisdom tooth."),
      A(["incisor", "incisors", "front teeth"], 2, "Incisor"),
      A(["canine", "canines", "fang"], 2, "Canine"),
      A(["cuspid", "cuspids", "eye tooth", "eye teeth"], 7, "Cuspid", "Another name for the canine."),
      A(["premolar", "premolars"], 3, "Premolar"),
      A(["bicuspid", "bicuspids"], 5, "Bicuspid", "Another name for a premolar: two points on top."),
      A(["baby teeth", "baby tooth", "milk teeth"], 3, "Baby teeth"),
      A(["primary teeth", "deciduous teeth", "deciduous"], 8, "Deciduous teeth", "The clinical name for baby teeth. There are 20."),
    ],
  },
  {
    id: "tooth-parts", topic: "Teeth", prompt: "Name a part of a tooth.",
    source: "Cleveland Clinic, Teeth; StatPearls, Anatomy, Head and Neck, Teeth",
    answers: [
      A(["enamel"], 1, "Enamel", "The hardest tissue in the body."),
      A(["crown"], 2, "Crown"),
      A(["root", "roots"], 2, "Root"),
      A(["nerve"], 2, "Nerve"),
      A(["pulp"], 4, "Pulp", "The soft center with nerves and blood vessels."),
      A(["dentin", "dentine"], 5, "Dentin", "The yellower layer under the enamel."),
      A(["cementum"], 8, "Cementum", "The thin layer covering the root."),
      A(["root canal", "pulp canal"], 6, "Root canal", "The channel the pulp runs through."),
      A(["cusp", "cusps"], 6, "Cusp", "A point on the chewing surface."),
      A(["periodontal ligament", "pdl"], 9, "Periodontal ligament", "Fibers that hold the tooth in its socket."),
      A(["apex", "root tip"], 8, "Apex", "The tip of the root, where vessels enter."),
    ],
  },
  {
    id: "chewing-muscles", topic: "Anatomy", prompt: "Name a muscle you use to chew.",
    source: "StatPearls, Anatomy, Head and Neck, Muscles of Mastication",
    answers: [
      A(["jaw muscle", "jaw muscles", "jaw"], 1, "Jaw muscles"),
      A(["cheek muscle", "cheek"], 2, "Cheek muscles"),
      A(["masseter"], 6, "Masseter", "The thick muscle you feel at the angle of your jaw when you clench."),
      A(["temporalis", "temporal muscle"], 8, "Temporalis", "The fan-shaped muscle at your temple."),
      A(["medial pterygoid"], 10, "Medial pterygoid"),
      A(["lateral pterygoid"], 10, "Lateral pterygoid", "The one that opens the jaw and moves it side to side."),
      A(["pterygoid", "pterygoids"], 9, "Pterygoids"),
      A(["buccinator"], 9, "Buccinator", "The cheek muscle that keeps food on your teeth."),
      A(["tongue"], 3, "Tongue", "Not a chewing muscle by name, but it steers every bite."),
    ],
  },
  {
    id: "gum-disease", topic: "Gums", prompt: "Name a sign of gum disease.",
    source: "NIDCR (NIH), Periodontal (Gum) Disease; CDC, Periodontal Disease",
    answers: [
      A(["bleeding gums", "bleeding", "gums bleed"], 1, "Bleeding gums"),
      A(["swollen gums", "swelling", "puffy gums"], 2, "Swollen gums"),
      A(["red gums", "redness"], 2, "Red gums"),
      A(["bad breath"], 3, "Bad breath"),
      A(["halitosis"], 8, "Halitosis", "The clinical name for bad breath."),
      A(["receding gums", "gum recession", "recession"], 4, "Receding gums"),
      A(["loose teeth", "loose tooth"], 5, "Loose teeth"),
      A(["pus"], 6, "Pus between teeth and gums"),
      A(["gingivitis"], 5, "Gingivitis", "The early, reversible stage."),
      A(["periodontitis"], 7, "Periodontitis", "The later stage, which damages the bone."),
      A(["pockets", "periodontal pockets", "deep pockets"], 8, "Pockets", "Gaps that form between the gums and teeth."),
      A(["tender gums", "sore gums", "painful chewing"], 4, "Tender gums or painful chewing"),
    ],
  },
  {
    id: "lower-risk", topic: "Prevention", prompt: "Name a way to lower your risk of mouth cancer.",
    source: "American Cancer Society, Can Oral Cavity and Oropharyngeal Cancers Be Prevented?",
    answers: [
      A(["quit smoking", "dont smoke", "stop smoking", "no smoking", "no tobacco", "quit tobacco"], 1, "Don't smoke or use tobacco"),
      A(["drink less", "less alcohol", "dont drink", "no alcohol", "stop drinking"], 2, "Drink less alcohol"),
      A(["hpv vaccine", "vaccine", "gardasil", "get vaccinated"], 4, "The HPV vaccine"),
      A(["dentist", "dental checkups", "checkups", "see dentist", "regular checkups"], 3, "Regular dental checkups"),
      A(["self exam", "check your mouth", "self check"], 5, "A monthly self-exam"),
      A(["lip balm", "sunscreen", "spf", "lip balm with spf", "hat"], 6, "Sun protection for your lips"),
      A(["fruits", "vegetables", "eat healthy", "healthy diet", "fruits and vegetables"], 5, "Eat fruit and vegetables"),
      A(["avoid betel", "no betel", "no areca", "quit betel"], 8, "Avoid betel quid and areca nut"),
    ],
  },
  // ---- day 3 ----
  {
    id: "throat-parts", topic: "Anatomy", prompt: "Name a part of the throat.",
    source: "StatPearls, Anatomy, Head and Neck, Pharynx; American Cancer Society",
    answers: [
      A(["tonsils", "tonsil"], 2, "Tonsils"),
      A(["uvula"], 4, "Uvula"),
      A(["vocal cords", "vocal folds"], 3, "Vocal cords"),
      A(["voice box"], 4, "Voice box"),
      A(["larynx"], 6, "Larynx", "The voice box."),
      A(["windpipe"], 3, "Windpipe"),
      A(["trachea"], 6, "Trachea", "The windpipe."),
      A(["esophagus", "food pipe"], 3, "Esophagus"),
      A(["pharynx"], 6, "Pharynx", "The whole throat tube, from behind the nose to the voice box."),
      A(["epiglottis"], 7, "Epiglottis", "The flap that covers the windpipe when you swallow."),
      A(["adenoids"], 6, "Adenoids"),
      A(["nasopharynx"], 9, "Nasopharynx", "The top part, behind the nose."),
      A(["oropharynx"], 8, "Oropharynx", "The middle part, behind the mouth."),
      A(["hypopharynx", "laryngopharynx"], 10, "Hypopharynx", "The bottom part, next to the voice box."),
    ],
  },
  {
    id: "salivary-glands", topic: "Saliva", prompt: "Name a gland that makes saliva.",
    source: "StatPearls, Anatomy, Head and Neck, Salivary Glands",
    answers: [
      A(["salivary gland", "salivary glands", "spit gland"], 1, "Salivary glands"),
      A(["parotid", "parotid gland"], 7, "Parotid", "The biggest, in front of the ear. Mumps swells it."),
      A(["submandibular", "submandibular gland"], 8, "Submandibular", "Under the jaw. Makes most of your resting saliva."),
      A(["sublingual", "sublingual gland"], 8, "Sublingual", "Under the tongue. The smallest of the three main pairs."),
      A(["minor salivary glands", "minor glands"], 10, "Minor salivary glands", "Hundreds of tiny ones all through the lining."),
    ],
  },
  {
    id: "teeth-nutrients", topic: "Teeth", prompt: "Name a vitamin or mineral your teeth or gums need.",
    source: "NIH Office of Dietary Supplements (Calcium, Vitamin D, Vitamin C, Phosphorus); CDC, Community Water Fluoridation",
    answers: [
      A(["calcium"], 1, "Calcium"),
      A(["fluoride"], 2, "Fluoride", "Helps enamel resist decay."),
      A(["vitamin d", "d"], 3, "Vitamin D", "Helps your body absorb calcium."),
      A(["vitamin c", "c"], 5, "Vitamin C", "Too little causes scurvy, with bleeding, swollen gums."),
      A(["phosphorus", "phosphate"], 6, "Phosphorus", "Part of the mineral that makes up enamel."),
      A(["hydroxyapatite"], 10, "Hydroxyapatite", "The calcium phosphate crystal enamel is made of."),
    ],
  },
  {
    id: "harmless-lookalikes", topic: "Look-alikes", prompt: "Name something in the mouth that looks alarming but is usually harmless.",
    source: "Cleveland Clinic (Geographic tongue, Fordyce spots, Torus palatinus, Fissured tongue, Tonsil stones); DermNet; 2022 meta-analysis of geographic tongue prevalence",
    answers: [
      A(["canker sore", "canker"], 2, "Canker sore", "Heals in one to two weeks."),
      A(["coated tongue", "white tongue"], 4, "Coated tongue"),
      A(["tonsil stones", "tonsil stone", "tonsilloliths"], 4, "Tonsil stones"),
      A(["geographic tongue"], 6, "Geographic tongue", "Map-like patches that move around. About 3 in 100 adults."),
      A(["fissured tongue", "cracked tongue"], 6, "Fissured tongue", "Deep grooves on top."),
      A(["hairy tongue", "black hairy tongue"], 6, "Hairy tongue", "Overgrown papillae, sometimes stained brown or black."),
      A(["fordyce spots", "fordyce"], 8, "Fordyce spots", "Tiny yellow oil glands on the lips or cheeks."),
      A(["torus", "torus palatinus", "tori", "torus mandibularis", "bony lump"], 9, "Torus", "A smooth bony lump on the roof of the mouth or inside the lower jaw."),
      A(["mucocele"], 8, "Mucocele", "A soft bubble on the lip from a blocked saliva duct."),
      A(["linea alba"], 9, "Linea alba"),
      A(["sublingual varices", "varices", "veins under tongue"], 9, "Sublingual varices", "Visible purple veins under the tongue. Common with age."),
    ],
  },
  {
    id: "throat-cancer-signs", topic: "HPV", prompt: "Name a symptom of throat cancer.",
    source: "American Cancer Society, Signs and Symptoms of Oral Cavity and Oropharyngeal Cancers",
    answers: [
      A(["sore throat", "throat pain", "pain in throat", "throat hurts", "painful throat", "throat ache"], 2, "A sore throat that won't go away"),
      A(["lump in neck", "neck lump", "swollen lymph node", "swollen glands", "neck swelling", "swollen neck"], 3, "A lump in the neck", "Often the first sign of HPV throat cancer."),
      A(["trouble swallowing", "hard to swallow", "difficulty swallowing", "pain swallowing", "painful swallowing", "hurts to swallow"], 4, "Trouble swallowing"),
      A(["dysphagia"], 9, "Dysphagia"),
      A(["hoarse", "hoarseness", "voice change"], 5, "Hoarseness"),
      A(["ear pain", "earache"], 6, "Pain in one ear"),
      A(["weight loss"], 6, "Weight loss"),
      A(["coughing blood", "coughing up blood", "blood in spit"], 8, "Coughing up blood"),
      A(["feeling something stuck", "something stuck in throat"], 7, "A feeling something is stuck"),
    ],
  },
  {
    id: "gloss-words", topic: "Words", prompt: "Name a medical word that starts with gloss- or glosso- (Greek for tongue).",
    source: "NCI Dictionary of Cancer Terms; StatPearls (Glossitis; Hypoglossal nerve)",
    answers: [
      A(["glossitis"], 6, "Glossitis", "An inflamed, swollen tongue."),
      A(["glossectomy"], 8, "Glossectomy", "Surgery to remove part or all of the tongue."),
      A(["glossopharyngeal", "glossopharyngeal nerve"], 9, "Glossopharyngeal nerve", "Carries taste from the back third of the tongue."),
      A(["glossodynia"], 10, "Glossodynia", "A burning or painful tongue."),
      A(["glossoptosis"], 10, "Glossoptosis", "When the tongue falls back toward the throat."),
    ],
  },
  {
    id: "who-finds-it", topic: "Care", prompt: "Name a professional who might spot mouth cancer.",
    source: "American Cancer Society, Can Oral Cavity and Oropharyngeal Cancers Be Found Early?",
    answers: [
      A(["dentist"], 1, "Dentist"),
      A(["doctor", "physician", "primary care", "family doctor"], 1, "Doctor"),
      A(["dental hygienist", "hygienist"], 3, "Dental hygienist"),
      A(["oral surgeon", "oral and maxillofacial surgeon"], 5, "Oral surgeon"),
      A(["ent", "ear nose and throat"], 5, "ENT doctor"),
      A(["otolaryngologist"], 8, "Otolaryngologist", "The ear, nose and throat specialist."),
      A(["pathologist"], 6, "Pathologist", "Reads the biopsy under the microscope."),
      A(["oral pathologist", "oral and maxillofacial pathologist"], 9, "Oral pathologist"),
      A(["periodontist"], 7, "Periodontist", "A gum specialist."),
      A(["nurse", "nurse practitioner"], 3, "Nurse or nurse practitioner"),
    ],
  },
  // ---- day 4 ----
  {
    id: "diagnosis-tests", topic: "Diagnosis", prompt: "Name a test used to find or diagnose mouth cancer.",
    source: "American Cancer Society, Tests for Oral Cavity and Oropharyngeal Cancers",
    answers: [
      A(["exam", "oral exam", "physical exam", "check up"], 1, "Exam"),
      A(["biopsy"], 2, "Biopsy", "The only way to know for sure."),
      A(["x ray", "xray", "x rays"], 3, "X-ray"),
      A(["ct", "ct scan", "cat scan"], 4, "CT scan"),
      A(["mri"], 4, "MRI"),
      A(["pet", "pet scan"], 6, "PET scan"),
      A(["ultrasound"], 6, "Ultrasound"),
      A(["endoscopy", "scope"], 6, "Endoscopy"),
      A(["laryngoscopy", "pharyngoscopy"], 8, "Laryngoscopy", "A scope to see the throat and voice box."),
      A(["brush biopsy", "exfoliative cytology"], 8, "Brush biopsy"),
      A(["fine needle aspiration", "fna", "needle biopsy"], 9, "Fine needle aspiration", "A thin needle samples a neck lump."),
      A(["hpv test", "p16"], 9, "HPV (p16) test", "Run on throat cancer tissue to see if HPV caused it."),
      A(["panendoscopy"], 10, "Panendoscopy", "Looking at the mouth, throat, voice box and food pipe at once."),
    ],
  },
  {
    id: "treatments", topic: "Treatment", prompt: "Name a treatment for mouth or throat cancer.",
    source: "American Cancer Society, Treating Oral Cavity and Oropharyngeal Cancer",
    answers: [
      A(["surgery"], 1, "Surgery"),
      A(["chemo", "chemotherapy"], 2, "Chemotherapy"),
      A(["radiation", "radiation therapy", "radiotherapy"], 2, "Radiation"),
      A(["immunotherapy"], 5, "Immunotherapy"),
      A(["targeted therapy", "targeted drugs"], 6, "Targeted therapy"),
      A(["cetuximab", "erbitux"], 9, "Cetuximab", "A targeted drug."),
      A(["pembrolizumab", "keytruda", "nivolumab", "opdivo"], 9, "Pembrolizumab or nivolumab", "Immunotherapy drugs."),
      A(["neck dissection"], 8, "Neck dissection", "Surgery to remove lymph nodes in the neck."),
      A(["proton therapy"], 7, "Proton therapy"),
      A(["reconstruction", "reconstructive surgery"], 6, "Reconstructive surgery"),
      A(["glossectomy"], 9, "Glossectomy"),
      A(["mandibulectomy"], 10, "Mandibulectomy", "Removing part of the jawbone."),
      A(["transoral robotic surgery", "tors", "robotic surgery"], 9, "Transoral robotic surgery", "Surgery through the mouth with robotic arms."),
    ],
  },
  {
    id: "bad-breath", topic: "Everyday", prompt: "Name a cause of bad breath.",
    source: "Cleveland Clinic, Bad Breath (Halitosis)",
    answers: [
      A(["garlic", "onions", "onion", "food"], 1, "Garlic, onions and other food"),
      A(["not brushing", "poor hygiene", "not flossing", "bad hygiene"], 2, "Not brushing or flossing"),
      A(["smoking", "tobacco"], 3, "Smoking"),
      A(["coffee"], 3, "Coffee"),
      A(["dry mouth"], 4, "Dry mouth"),
      A(["gum disease"], 4, "Gum disease"),
      A(["tonsil stones"], 5, "Tonsil stones"),
      A(["tongue coating", "coated tongue", "bacteria on tongue"], 5, "Bacteria on the tongue"),
      A(["sinus infection", "postnasal drip"], 6, "Sinus infection or postnasal drip"),
      A(["acid reflux", "gerd", "heartburn"], 6, "Acid reflux"),
      A(["diabetes", "ketoacidosis"], 8, "Uncontrolled diabetes", "Can cause a fruity smell."),
      A(["sulfur compounds", "volatile sulfur compounds"], 10, "Volatile sulfur compounds", "The gases mouth bacteria make, which do most of the smelling."),
    ],
  },
  {
    id: "lip-parts", topic: "Anatomy", prompt: "Name a part of the lips.",
    source: "StatPearls, Anatomy, Head and Neck, Lips",
    answers: [
      A(["upper lip", "top lip"], 1, "Upper lip"),
      A(["lower lip", "bottom lip"], 1, "Lower lip", "Gets the most sun, so most lip cancers start here."),
      A(["cupids bow"], 5, "Cupid's bow", "The double curve of the upper lip."),
      A(["corner", "corners", "corner of mouth"], 3, "Corners"),
      A(["commissure", "commissures"], 9, "Commissure", "The anatomical name for the corner of the mouth."),
      A(["philtrum"], 8, "Philtrum", "The groove between the nose and the upper lip."),
      A(["vermilion", "vermilion border", "vermillion"], 9, "Vermilion", "The red part of the lip, and its edge."),
      A(["labial frenulum", "frenulum"], 9, "Labial frenulum", "The fold inside joining the lip to the gum."),
      A(["orbicularis oris"], 10, "Orbicularis oris", "The ring muscle around the mouth."),
    ],
  },
  {
    id: "hpv-not-cancer", topic: "HPV", prompt: "Name something HPV can cause besides cancer.",
    source: "CDC, About HPV",
    answers: [
      A(["warts", "wart"], 2, "Warts"),
      A(["genital warts"], 3, "Genital warts"),
      A(["common warts", "hand warts"], 4, "Common warts"),
      A(["plantar warts", "foot warts"], 6, "Plantar warts"),
      A(["precancer", "abnormal cells", "dysplasia", "abnormal pap"], 6, "Precancer (abnormal cells)"),
      A(["papilloma", "oral papilloma", "mouth warts", "oral warts"], 7, "Oral papilloma", "A wart-like growth in the mouth."),
      A(["recurrent respiratory papillomatosis", "rrp", "warts in throat"], 10, "Recurrent respiratory papillomatosis", "Warts that grow in the throat and airway."),
    ],
  },
  {
    id: "face-bones", topic: "Anatomy", prompt: "Name a bone in your jaw or face.",
    source: "StatPearls, Anatomy, Head and Neck, Mandible; StatPearls, Maxilla",
    answers: [
      A(["jaw", "jawbone", "jaw bone"], 1, "Jawbone"),
      A(["cheekbone", "cheek bone"], 2, "Cheekbone"),
      A(["nose", "nasal bone"], 3, "Nasal bone"),
      A(["mandible"], 6, "Mandible", "The lower jaw, the only bone in the skull that moves."),
      A(["maxilla", "upper jaw"], 7, "Maxilla", "The upper jaw. It also forms the front of the roof of the mouth."),
      A(["zygomatic", "zygoma", "zygomatic bone"], 9, "Zygomatic bone", "The cheekbone."),
      A(["palatine", "palatine bone"], 10, "Palatine bone", "Forms the back of the hard palate."),
      A(["hyoid", "hyoid bone"], 9, "Hyoid", "A U-shaped bone in the neck that anchors the tongue. Touches no other bone."),
      A(["skull"], 1, "Skull"),
    ],
  },
  {
    id: "stains", topic: "Everyday", prompt: "Name a food or drink that stains teeth.",
    source: "American Dental Association, MouthHealthy (Tooth discoloration); Cleveland Clinic, Teeth Stains",
    answers: [
      A(["coffee"], 1, "Coffee"),
      A(["tea", "black tea"], 2, "Tea"),
      A(["red wine", "wine"], 2, "Red wine"),
      A(["soda", "cola", "pop"], 3, "Soda"),
      A(["berries", "blueberries", "blackberries"], 4, "Berries"),
      A(["tomato sauce", "tomatoes", "pasta sauce"], 6, "Tomato sauce"),
      A(["curry", "turmeric"], 6, "Curry and turmeric"),
      A(["beets", "beetroot"], 6, "Beets"),
      A(["soy sauce"], 7, "Soy sauce"),
      A(["balsamic vinegar", "balsamic"], 8, "Balsamic vinegar"),
      A(["tobacco", "cigarettes", "smoking"], 3, "Tobacco"),
    ],
  },
];

export const PER_DAY = 7;
export const TIME_LIMIT_S = 30;
/** Day 1 is this date (local time): 3 Dec 2026, launch day (Ian, 2 Dec). Before it, the game shows day 1. */
export const EPOCH = new Date(2026, 11, 3);

export function dayNumber(now = new Date()): number {
  const start = new Date(EPOCH.getFullYear(), EPOCH.getMonth(), EPOCH.getDate()).getTime();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  return Math.max(1, Math.round((today - start) / 86400000) + 1);
}

/**
 * The local calendar day as a running count (days since 1 Jan 1970, local midnight). Saves and streaks use this, not
 * dayNumber: before Day 1, dayNumber is clamped to 1, so a game played early was saved as Day 1 and blocked the real
 * Day 1 (found 3 Dec 2026).
 */
export function calendarDay(now = new Date()): number {
  return Math.round(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) / 86400000);
}

/**
 * Which set of seven each day plays, in order. Day 1 (3 Dec 2026) opens on set 2: set 1 was played on 2 Dec while
 * the game showed Day 1 early, and set 4 (the face bones) is the one the launch reel shows, so it comes last.
 */
const SET_ORDER = [1, 2, 0, 3];

export function promptsForDay(day: number): MouthfulPrompt[] {
  const days = Math.floor(PROMPTS.length / PER_DAY);
  const d = SET_ORDER.length === days ? SET_ORDER[(day - 1) % days] : (day - 1) % days;
  return PROMPTS.slice(d * PER_DAY, d * PER_DAY + PER_DAY);
}

export type Tier = "common" | "good" | "rare" | "deep";
export function tierOf(points: number): Tier {
  return points <= 2 ? "common" : points <= 4 ? "good" : points <= 7 ? "rare" : "deep";
}
