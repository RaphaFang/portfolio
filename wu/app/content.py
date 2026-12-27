"""Everything the site says about you that is not inside a project page. Change text here."""

PROFILE = {
    "name": "Lexi Wu",
    "full_name": "Yangyang (Lexi) Wu",
    "tagline": "MSc in Data-Driven Business Development. Data analysis and AI visibility.",
    "about": [
        "I like questions that sit between business and data: what do customers do, what do they hear about a company, "
        "and what should change? I work mostly with Python, SQL and Excel.",
        "I graduated from the University of Southern Denmark in June 2026. My thesis is about which companies AI models "
        "name when a buyer asks for advice. You can try the results of most projects below yourself.",
    ],
    "links": [("LinkedIn", "https://www.linkedin.com/in/yangyang-wu-09435b321")],  # add ("GitHub", "https://...") here
}

# visual: the small picture on the homepage card, a macro in templates/visuals.html
PROJECTS = [
    {
        "slug": "ai-visibility", "title": "Which companies does AI name?", "topic": "Language models", "year": 2026, "date": "May 2026",
        "tech": ["Python", "Language models", "Statistics"],
        "summary": "I asked four AI models what business buyers ask, 384 times, and counted which companies came up.",
        "lead": "When a buyer asks an AI model for a supplier, which companies does it name?",
        "role": "Solo project", "course": "Master's thesis, University of Southern Denmark",
        "visual": "visibility", "visual_caption": "Answers that name the case company, out of 96 for each model.",
        "hero": "answers from four AI models", "hero_shape": "grid", "hero_data": "answers",
        "hero_caption": "Each dot is one answer. From the top: GPT-4o, Gemini, Claude, Mistral. The big ones name the case company.",
    },
    {
        "slug": "discover-your-ai-visibility", "title": "Discover your AI Visibility", "topic": "Language models", "year": 2026, "date": "Dec 2026", "new": True,
        "tech": ["Go", "DuckDB", "Docker", "Language models"],
        "summary": "My thesis as a web service: it tests what AI models tell a company's buyers, and explains the result.",
        "lead": "My thesis as a small web service. It tests what AI models tell a company's buyers, and explains the result.",
        "role": "Personal project", "course": "",
        "visual": "discover", "visual_caption": "The sample report. The company and its numbers are invented.",
        "hero": "companies on a shortlist", "hero_shape": "curve", "hero_data": "companies",
        "hero_caption": "The 60 companies that AI models named most. A few take most of the places.",
    },
    {
        "slug": "card-purchases", "title": "Checking 116,000 card purchases", "topic": "Data analysis", "year": 2025, "date": "May 2025",
        "tech": ["SQL", "SQLite"],
        "summary": "Which purchases on a university's payment cards may break its own rules? Seven rules, seven queries.",
        "lead": "Which purchases on a university's payment cards may break its own rules?",
        "role": "Course project", "course": "From the course Data Analytics in Accounting, University of Southern Denmark",
        "visual": "purchases", "visual_caption": "Purchases by size. They pile up just below the $5,000 limit.",
        "hero": "116,000 card purchases", "hero_shape": "curve", "hero_data": "weeks",
        "hero_caption": "What the university's cards spent each week of 2014.",
    },
    {
        "slug": "ev-charging", "title": "How people charge at a fast charger", "topic": "Data analysis", "year": 2026, "date": "Jan 2026",
        "tech": ["Python", "Dash", "Plotly"],
        "summary": "How empty do drivers arrive, how long do they stay, and what slows them down? 1,878 charging sessions.",
        "lead": "How empty do drivers arrive, how long do they stay, and what slows them down?",
        "role": "Group of four, with anonymous members 1, 2 and 3. I worked on customer behaviour", "course": "From the course Data Visualization, University of Southern Denmark",
        "visual": "charging", "visual_caption": "Charging sessions by hour of arrival, from midnight to midnight.",
        "hero": "electric car charging", "hero_shape": "curve", "hero_data": "hours",
        "hero_caption": "When 1,878 cars arrived at a Swiss charging station, by hour of the day.",
    },
    {
        "slug": "bank-customers", "title": "What goes with a happy bank customer?", "topic": "Statistics", "year": 2025, "date": "June 2025",
        "tech": ["R", "Statistics"],
        "summary": "540 customers rated their bank on 24 statements. Which impressions go with satisfaction and loyalty?",
        "lead": "Which impressions of a bank go together with satisfied and loyal customers?",
        "role": "Group of four, with anonymous members 1, 2 and 3", "course": "From the course Methodologies for Business Research, University of Southern Denmark",
        "visual": "bank", "visual_caption": "The link with satisfaction, with all four in one model.",
        "hero": "540 bank customers", "hero_shape": "curve", "hero_data": "satisfaction",
        "hero_caption": "How satisfied 540 bank customers are, from 1 on the left to 5 on the right.",
    },
    {
        "slug": "green-hair-products", "title": "Who wants to buy green hair products?", "topic": "Statistics", "year": 2023, "date": "June 2023",
        "tech": ["SPSS", "Survey", "Statistics"],
        "summary": "I asked people in four Nordic countries what would make them buy green hair products, and tested what really goes with it.",
        "lead": "What goes with the wish to buy green hair products: the product itself, other people, or how easy it is?",
        "role": "With anonymous member 1", "course": "Bachelor's dissertation, KEDGE Business School",
        "visual": "hair", "visual_caption": "Who would sway them: share of 102 people who agree.",
        "hero": "reasons to buy green", "hero_shape": "grid", "hero_data": "reasons",
        "hero_caption": "102 people, shown four times. The big dots would be swayed by friends, family, advertising and, at the bottom, celebrities.",
    },
    {
        "slug": "common-tongue", "title": "Common Tongue", "topic": "Business ideas", "year": 2025, "date": "May 2025",
        "tech": ["User research", "Survey"],
        "summary": "An app idea: read a restaurant menu in your own language, and understand what the dish is.",
        "lead": "An app idea: read a restaurant menu in your own language, and understand what the dish is.",
        "role": "Group of three, with anonymous members 1 and 2. I worked on the user research and the decision-making", "course": "From the course Idea and Opportunity Development, University of Southern Denmark",
        "visual": "menu", "visual_caption": "The idea in one picture. Drawn for this site.",
        "hero": "menus nobody can read", "hero_shape": "text", "hero_data": "",
        "hero_caption": "One word, four languages. This one is a drawing, not data.",
    },
]

EXPERIENCE = [
    {"when": "September to December 2025", "what": "Marketing Intern, 9altitudes", "where": "Kolding, Denmark",
     "text": "Designed a survey about how customers see the company, and adapted it to nine European markets together with the local marketing teams. Cleaned and analysed the answers, and wrote the process down so that it can be repeated."},
    {"when": "April to September 2023", "what": "Sales Excellence Intern, Siemens Gamesa Renewable Energy", "where": "Vejle, Denmark",
     "text": "Read the monthly staff survey of the offshore sales team, summed up the answers and passed on what to improve. Made training material with the help of AI tools, and a film and a quiz for a sales conference with almost 300 colleagues."},
    {"when": "February to June 2021", "what": "Sales Assistant (intern), Shanghai Qiyuan Gas Development", "where": "Shanghai, China",
     "text": "Followed up on customer orders, prepared export documents for shipments to South Korea, and kept customers, the factory and the shipping companies in step."},
    {"when": "February 2017 to June 2019", "what": "Founder, online retail between China and Japan", "where": "Own business",
     "text": "Sold beauty and personal care products on my own. Chose the products, set the prices, found the customers, negotiated with suppliers and handled international shipping."},
]

EDUCATION = [
    {"when": "September 2024 to June 2026", "what": "MSc Economics and Business Administration, Data-Driven Business Development", "where": "University of Southern Denmark, Kolding",
     "text": "Thesis: AI-Driven Discoverability of Digital Transformation Service Providers."},
    {"when": "September 2019 to March 2024", "what": "International BBA, KEDGE Business School", "where": "France",
     "text": "Exchange at Lund University and Aarhus University. Dissertation on what goes with buying green hair products."},
]

CERTIFICATES = [{"when": "2026", "what": "HubSpot Sales Hub Software", "where": "HubSpot Academy", "text": ""}]

LANGUAGES = [
    {"name": "Mandarin Chinese", "level": "Native"},
    {"name": "English", "level": "Fluent"},
    {"name": "Danish", "level": "Passed the state exam Prøve i Dansk 3 (PD3), level B2", "new": True},
]

SKILLS = [
    ("Data", "Python, SQL, Excel, R, SPSS"),
    ("Charts", "Plotly, Dash, Power BI"),
    ("Methods", "Survey design, regression, comparing language models"),
    ("Business", "Market research, marketing, working across countries"),
]


def _group(names, belongs):
    return [(name, [p for p in PROJECTS if belongs(p, name)]) for name in names]


# The three ways to sort the project list
GROUPS = {
    "topic": _group(dict.fromkeys(p["topic"] for p in PROJECTS), lambda p, name: p["topic"] == name),
    "tech": _group(["Python", "SQL", "R", "SPSS", "Go", "Language models", "User research"], lambda p, name: name in p["tech"] or (name == "SQL" and "DuckDB" in p["tech"])),
    "year": _group(sorted({p["year"] for p in PROJECTS}, reverse=True), lambda p, name: p["year"] == name),
}
