"""What a new site starts with. After that, staff edit everything in the panel.

The aims, address and legal form come from the constitution (Bidhan, 2083). The
team comes from the first website. Nothing here claims past projects, partners
or results, because the organisation was registered on 29 December 2026."""
from . import models as m

SETTINGS = {
    "name": "Nepal Centre for Agricultural Innovation and Climate Resilience",
    "name_nepali": "नेपाल कृषि नवप्रवर्तन तथा जलवायु उत्थानशील केन्द्र",
    "headline": "Farming that holds up in a changing climate",
    "intro": "We are a non-profit in Itahari, Sunsari. We bring engineering, climate data and farmers' own "
             "experience together, and share free tools that anyone in Nepal can use.",
    "about": """The Nepal Centre for Agricultural Innovation and Climate Resilience (NCAICR) is a non-profit, \
non-political and non-governmental organisation. It was registered on 29 December 2026 under Nepal's Association \
Registration Act, 2034. Our central office is in Itahari Sub-Metropolitan City, Ward 5, Sunsari, and we can work \
across Nepal.

## Why we started

Farmers in the Koshi plains and hills plan around the monsoon. When rain comes late, or a month's worth falls in a \
few days, the usual planting dates stop working. Research that could help often stays in reports. We want to test \
practical answers with farmers and publish what we learn, including what does not work.

## Where we are now

We are a new organisation. We are building our team, looking for local partners and preparing our first field \
projects. The projects on this website are marked as proposed, ongoing or completed, so you can always see which \
is which.

## How we are run

Our constitution sets up a general assembly of members, which approves the yearly plan and budget and appoints the \
auditor. A nine-member executive committee runs the organisation between assemblies. Any surplus goes back into our \
work and is never shared among members.""",
    "lab_intro": "The NCAICR Research Lab is where students, engineers, scientists and farmers work on shared "
                 "questions. We are forming the first group now. Members can study one of the themes below, help "
                 "build our public tools, or design a small field trial.",
    "email": "ncaicr.org@gmail.com",
    "phone": "+977 9843708569",
    "address": "Itahari-05, Sunsari, Koshi Province, Nepal",
}

TEAM = [
    ("Er. Shree Hari Poudel", "President", "committee", "shree-hari-poudel.webp"),
    ("Niru Khatiwada", "Vice President", "committee", "niru.webp"),
    ("Niroj Thapa", "Secretary", "committee", "niroj.webp"),
    ("Anil Pandey", "Treasurer", "committee", "anil.webp"),
    ("Aayush Neupane", "Member", "committee", None),
    ("Shristi Poudel", "Member", "committee", None),
    ("Melina Khannal", "Member", "committee", None),
    ("Sushila Parajuli", "Member", "committee", "sushila.webp"),
    ("Bisakha Rai", "Member", "committee", "bisakha.webp"),
    ("Er. Abhishek Pandey", "Executive Director", "staff", "IMG_9084.jpg"),
    ("Er. Akrish Acharya", "Project Coordinator", "staff", "akrish-acharya.webp"),
]

WORKSHEETS = [
    ("Seasonal risk calendar", "Map each crop stage against heat, heavy rain and dry spells. One-page fillable PDF.",
     "seasonal-risk.pdf"),
    ("Irrigation field log", "Record water use and the time spent irrigating a plot. One-page fillable PDF.",
     "irrigation-log.pdf"),
    ("Farm trial comparison", "Compare the costs, labour and harvest of two plots. One-page fillable PDF.",
     "farm-trial.pdf"),
]

FOCUS = [
    ("Agricultural innovation", "Develop, test and spread modern technology and scientific methods, from farm "
     "machinery and irrigation to farm structures."),
    ("Climate-resilient farming", "Reduce the effects of climate change and help farms adapt, including disaster "
     "risk reduction and early planning."),
    ("Food, soil and water", "Support sustainable production and food security while protecting soil, water and "
     "other natural resources."),
    ("Research and skills", "Carry out studies, transfer technology, and build the skills of farmers, young people "
     "and agricultural entrepreneurs."),
    ("Rural enterprise and energy", "Encourage farm businesses, processing and storage, and the use of solar, "
     "bioenergy and other renewable energy in farming."),
    ("Inclusion and cooperation", "Raise awareness and widen the participation of women, youth, Dalit, Indigenous "
     "and marginalised communities, together with public and local institutions."),
]

PROJECTS = [
    {
        "picture": "tools", "title": "Free digital tools for Nepali farmers", "status": "ongoing", "location": "Online, all Nepal",
        "summary": "A crop calendar, climate risk outlook, irrigation planner and other calculators, free on this "
                   "website and built on published data.",
        "body": """Most farm calculators are made for other countries. They use hectares instead of ropani and \
kattha, and weather from places far away.

We are building tools around Nepal's land units, crops and weather stations. Each one names its data sources and \
says where the numbers stop being reliable.

## What is ready

- Crop calendar for the Terai, mid-hills and high hills
- 14-day climate risk outlook
- Irrigation planner
- Fertiliser calculator
- Solar pump sizing

## Help us improve them

If a planting month looks wrong for your area, tell us through the contact page. Local corrections are the most \
useful thing you can send.""",
    },
    {
        "picture": "solar", "title": "Solar irrigation for small farms",
        "summary": "Compare the cost and reliability of solar pumping with the pumps farmers already use, and check "
                   "that the water source can keep up in the dry season.",
        "body": """## The question

Can a small farm water its winter vegetables with a solar pump at a lower yearly cost than diesel or grid power, \
without drawing down its water source?

## What we would measure

- Litres pumped and hours run each day
- Water level in the well or pond through the dry season
- Cost of panels, installation, repairs and fuel
- Who does the irrigation work, and how long it takes

## What we need

A farmer group or cooperative with a shared water source, and a funding or equipment partner.""",
    },
    {
        "picture": "mulch", "title": "Keeping moisture in the soil",
        "summary": "Compare vegetable beds with and without a layer of crop residue, and record soil moisture, "
                   "watering and weeding time over one season.",
        "body": """## The question

How much watering and weeding does a residue mulch save on a small vegetable plot in the dry months?

## How the trial would work

Each farmer keeps two beds of the same crop side by side. One gets a layer of crop residue. We record soil moisture, \
each watering, weeding time and the harvest, using our farm trial worksheet.

## What we need

Ten or more growers willing to keep records for one season, and a school or college to help with measurements.""",
    },
    {
        "picture": "calendar", "title": "Local crop calendars with farmers",
        "summary": "Sit down with growers to record when they plant now, when they used to plant, and which weeks "
                   "carry the most risk.",
        "body": """## The question

How have planting dates changed within one village, and which weeks have become the riskiest?

## How it would work

Small group meetings with older and younger farmers, held separately for women and men where that helps people speak \
freely. We compare their calendars with rainfall records and add local corrections to our public crop calendar.

## What we need

A ward office or cooperative to host the first meetings.""",
    },
]

LAB = [
    ("Climate and rainfall data", "When does the monsoon become reliable enough to transplant?",
     "Work with rainfall records and forecasts to give clearer planting and risk information. Useful skills: "
     "Python, statistics, GIS or hydrology."),
    ("Water and irrigation", "How can small farms irrigate more land with the same water?",
     "Study pumps, solar irrigation, drip systems and field water use. Useful skills: agricultural, civil or "
     "mechanical engineering."),
    ("Soil and crop trials", "Which low-cost practices keep yields steady in a bad season?",
     "Design simple side-by-side trials with farmers. Useful skills: agronomy, soil science or field recording."),
    ("Farm machinery and energy", "Which tools save the most time for the people who do the work?",
     "Test and adapt small machines, storage and renewable energy. Useful skills: design, fabrication or energy "
     "engineering."),
    ("People and livelihoods", "Who benefits when a farm changes how it works?",
     "Look at labour, gender, markets and migration beside the technical results. Useful skills: social research, "
     "economics or interviewing."),
]

APPLY_NOTE = """

## What happens next

We read every application. If there is a fit, we contact you by email or phone to arrange a short conversation. \
Applying does not guarantee a place."""

OPENINGS = [
    {
        "kind": "internship", "title": "Internship applications",
        "summary": "For students and recent graduates in agriculture, engineering, environment, IT, social science "
                   "or communication.",
        "location": "Itahari, with some work from home", "commitment": "Agreed with each intern",
        "support": "Confirmed in writing before you start",
        "body": """Interns work beside our team on real tasks and finish with something they can show.

## You might

- Help plan and record a field trial
- Collect and check data for our public tools
- Improve this website or build a new calculator in Python
- Write clear articles for farmers in Nepali or English
- Help prepare project proposals and community meetings

## Who should apply

Students and recent graduates of any level. Curiosity, honesty with data and steady work matter more to us than \
grades. We encourage women and people from marginalised communities to apply.""" + APPLY_NOTE,
    },
    {
        "kind": "lab", "title": "Join the research lab",
        "summary": "Become one of the first members of the NCAICR Research Lab as a student, researcher, engineer or "
                   "mentor.",
        "location": "Itahari and online", "commitment": "Part-time, agreed with each member",
        "support": "A volunteer role for now",
        "body": """We are forming the first research group. Choose the theme that fits you best and tell us the \
question you would like to work on.

## Ways to join

- **Student researcher:** work on a thesis, paper or field trial within a theme
- **Researcher or engineer:** lead a study or build a tool
- **Mentor:** guide a student or review a study design

## What we ask

Keep honest records, share credit fairly, and get people's consent before you collect information about them.""" + APPLY_NOTE,
    },
    {
        "kind": "volunteer", "title": "Volunteer with us",
        "summary": "Give a few hours to field days, translation, photography, design or data entry.",
        "location": "Itahari and nearby, or online", "commitment": "Flexible", "support": "Unpaid",
        "body": """You don't need a farming background. We need people who can explain things clearly, translate \
between Nepali, Maithili, Tharu, Limbu and English, take honest photos in the field, or help at events.""" + APPLY_NOTE,
    },
]

POSTS = [
    {
        "picture": "office", "title": "NCAICR is now a registered organisation", "kind": "news", "date": "2026-12-29", "author": "NCAICR",
        "body": """The Nepal Centre for Agricultural Innovation and Climate Resilience was registered on 29 December \
2026 under the Association Registration Act, 2034.

Our central office is in Itahari-05, Sunsari. Our constitution lets us work across Nepal on agricultural innovation, \
climate-resilient farming, soil and water, research and training, and rural enterprise.

Our first steps are to build the team, form a small research group and find local partners for our first field \
projects. If you farm, study, teach or work in local government and want to take part, please write to us.""",
    },
    {
        "picture": "plots", "title": "Which plot used more water?", "kind": "article", "date": "2026-12-28", "author": "NCAICR",
        "body": """Two neighbours irrigate tomatoes on the same day. One runs a pump for 20 minutes, the other for 40. \
Which plot used more water?

Time alone cannot tell us. A pump that gives 30 litres a minute moves 600 litres in 20 minutes. A smaller pump at 10 \
litres a minute moves only 400 litres in 40 minutes.

## Compare depth, not minutes

To compare fields fairly, divide the litres by the plot area in square metres. The answer is the depth of water in \
millimetres, the same unit used for rain. If 600 litres go onto 100 square metres, the plot received 6 mm.

## Try it on your farm

Time how long your pump takes to fill a 200-litre drum. If it takes 5 minutes, the flow is 40 litres a minute. Enter \
that flow in our irrigation planner to see how long to run the pump this week, and use the irrigation field log from \
our resources page to keep a record.""",
    },
]

PRIVACY = """We collect only what we need, and we don't sell or share it for advertising.

## Forms

When you apply or write to us, we keep the details you enter and your CV. Only our staff can open them, and only \
staff who review applicants can open applications. We use them to answer you and assess your application. Ask us at \
any time to correct or delete them.

## AI agriculture consultant

Your question is sent to Anthropic, the company that runs the Claude AI model, to write the answer. Please don't \
include names, phone numbers or other private details. We keep the conversation in your browsing session for up to \
two weeks so that you can ask follow-up questions, and you can clear it on the page. Our staff do not review it.

## Tools and cookies

We count how often each tool is used each day, without recording who used it. We use only the cookies the website \
needs to work: one that protects forms, and one that remembers your session. We briefly keep your internet address \
to stop spam. There are no advertising or tracking cookies.

## Contact

Write to ncaicr.org@gmail.com with any question about your information."""

STATIC_PRIVACY = """This version of the website has no forms, accounts or advertising, and we set no cookies.

## Applications and messages

You apply and write to us by email. We keep your email and CV to answer you and assess your application. Only NCAICR \
staff who handle applications read them. We don't sell them or share them for advertising. Ask us at any time to correct or \
delete them.

## Farming tools

The calculators run in your own browser, and what you enter stays there. The climate page asks the weather service \
Open-Meteo for the forecast of the weather station you choose, so Open-Meteo sees your internet address.

## Hosting

GitHub hosts this website and may record visitors' internet addresses for security.

## Contact

Write to ncaicr.org@gmail.com with any question about your information."""

ROWS = [
    (m.FocusArea, [{"title": t, "text": x, "icon": i} for (t, x), i in
                   zip(FOCUS, ("tractor", "shield", "soil", "research", "shop", "people"))]),
    (m.Project, PROJECTS),
    (m.LabTheme, [{"title": t, "question": q, "text": x, "icon": i} for (t, q, x), i in
                  zip(LAB, ("data", "water", "soil", "tractor", "people"))]),
    (m.Opening, OPENINGS),
    (m.Post, POSTS),
    (m.Page, [{"title": "Privacy", "body": PRIVACY}]),
]
