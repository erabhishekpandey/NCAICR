// Public information. See README.md for examples of each optional record.
export const site = {
  email: 'ncaicr.org@gmail.com',
  secondEmail: '',
  phone: '9843708569',
  social: {facebook:'', youtube:'', instagram:'', linkedin:''},
  // Each row contains name, role, and optional path to a portrait.
  team: [
    ['Er. Shree Hari Poudel','President','assets/team/shree-hari.webp'],
    ['Niru Khatiwada','Vice President','assets/team/niru.webp'],
    ['Niroj Thapa','Secretary','assets/team/niroj.webp'],
    ['Anil Pandey','Treasurer','assets/team/anil.webp'],
    ['Aayush Neupane','Member',''],
    ['Shristi Paudel','Member',''],
    ['Melina Khannal','Member',''],
    ['Sushila Parajuli','Member','assets/team/sushila.webp'],
    ['Bisakha Rai','Member','assets/team/bisakha.webp'],
    ['Er. Abhishek Pandey','Executive Director','assets/team/abhishek.webp'],
    ['Er. Akrish Acharya','Project Coordinator','assets/team/akrish.webp']
  ],
  projects: [],
  events: [],
  partners: [],
  updates: [],
  awards: [],
  statistics: [],
  videos: []
};

export const approach = [
  ['rain','Understand local risks',['Seasonal rainfall and heat','Soil and water conditions','Farmers’ observations','Crop and livelihood risks']],
  ['sprout','Test farming practices',['On-farm comparisons','Soil cover and compost','Water-efficient irrigation','Crop diversity']],
  ['energy','Adapt new technology',['Agricultural engineering','Solar and bioenergy','Tools that reduce manual work','Storage and processing']],
  ['people','Share what works',['Farmer field schools','Cooperative networks','Youth entrepreneurship','Research and policy advice']]
];

export const topics = [
  ['sprout','Agricultural innovation','Which jobs take the most time at planting or harvest? Agricultural engineering starts with those tasks. We focus on tools that farmers can afford, maintain locally and adapt to the size and slope of their fields.'],
  ['rain','Climate adaptation','A late monsoon can change the planting window for an entire village. A local crop calendar can help families discuss what to plant, when to irrigate and how to prepare for drought or floods.'],
  ['drop','Soil, water & food security','Healthy soil helps crops make the most of rain. Priorities include keeping the ground covered, protecting water sources and comparing conservation practices across seasons.'],
  ['book','Research & farmer education','Field demonstrations bring farmers, students and researchers together. A useful trial compares two practices, records their costs and gives growers time to discuss the results.'],
  ['energy','Rural enterprise & clean energy','Processing and storage can help growers reach more buyers. We are interested in solar power, bioenergy and equipment that rural businesses can run and repair locally.'],
  ['people','Inclusion & partnerships','Agricultural decisions should include the people doing the work. Women, young people, Dalit and Indigenous communities, and farmers with limited resources need a voice in setting research priorities.']
];

export const programs = [
  {
    title:'Learning in the field',
    text:'Our field school model starts with a question from a grower. Farmers and students can compare practices side by side and discuss what they would try next season.',
    action:'Ask about field school',
    cards:[
      ['discussion','Farmer field schools','Suggest a crop, a season and a local problem for a practical group session.'],
      ['soil','Hands-on training','Explore soil cover, water use and simple ways to record changes across a growing season.'],
      ['tomato','Enterprise skills','Compare production costs, harvest losses and sales options with other growers.']
    ]
  },
  {
    title:'Ideas for applied research',
    text:'These proposed research areas connect agricultural engineering with everyday decisions about water, energy and crop production.',
    action:'Suggest a research topic',
    cards:[
      ['solar','Energy & irrigation','Compare pumping costs, water use and equipment maintenance across irrigation systems.'],
      ['tomato','Protected cultivation','Explore how growers manage ventilation, heat and water in low-cost crop tunnels.'],
      ['soil','Soil health','Design small field comparisons to study soil cover and moisture retention.'],
      ['discussion','Community research','Develop surveys with farmers and discuss how findings should be shared.']
    ]
  },
  {
    title:'Work with NCAICR',
    text:'Tell us what you would like to contribute. We welcome ideas from growers, cooperatives, students, researchers and entrepreneurs.',
    action:'Get involved',
    cards:[
      ['discussion','Volunteer','Tell us about your interests, skills, availability and preferred location.'],
      ['solar','Propose a prototype','Describe the problem you want to solve, your design and the resources you need.'],
      ['tomato','Host a demonstration','Tell us what your group grows and what you would like to compare on your farm.'],
      ['soil','Pitch an idea','What needs to change, who would benefit, and how could you test the idea?']
    ]
  }
];

export const opportunities = [
  ['people','Farmer groups & cooperatives','National','Identify a crop problem that several members share and invite the group to compare solutions.'],
  ['book','Universities & municipalities','National','Connect student research and local planning with questions from farming communities.'],
  ['sprout','Research networks','International','Compare farm practices across climates and share methods that local teams can use.'],
  ['energy','Development organizations','International','Support accessible training, renewable energy and agricultural enterprise in rural Nepal.']
];

export const concepts = [
  {title:'Solar irrigation for small farms',image:'solar',text:'Compare the cost and reliability of solar pumping with existing irrigation. Record how much water each system uses and whether the source can meet demand through the dry season.'},
  {title:'Keeping moisture in the soil',image:'soil',text:'Compare similar beds with and without a layer of crop residue. Record soil moisture, watering frequency and time spent weeding throughout the season.'},
  {title:'Local crop calendars',image:'discussion',text:'Invite growers to map their planting decisions against rainfall, heat and market access. Compare calendars across generations to identify vulnerable weeks.'},
  {title:'Reducing losses after harvest',image:'tomato',text:'Track bruising and spoilage on the way from farm to market. Compare locally available containers and shade options against the value of produce saved.'}
];

export const innovations = [
  ['solar','Clean energy','Solar-powered irrigation','How do you match a pump to the water available on a farm?','Start with the source, the height the pump must lift water and the crop’s needs. Compare the full cost of panels, installation, storage and repairs. Lower energy costs can encourage over-pumping, so set a water budget before choosing equipment.'],
  ['tomato','Crop protection','Low-cost growing tunnels','What changes when a crop grows under cover?','A tunnel can protect a crop from heavy rain, but it can also trap heat and humidity. Check temperature, airflow and signs of disease alongside yield. Include the cost of replacing the cover and the time spent opening and closing it.']
];

export const guides = [
  ['rain','Seasonal risk calendar','Map crop stages against heat, rain and dry spells.','seasonal-risk'],
  ['drop','Irrigation field log','Track water use and time spent irrigating a plot.','irrigation-log'],
  ['sprout','Farm trial comparison','Compare costs, labor and harvests on two plots.','farm-trial']
];

export const photos = {
  lake:'Women carrying baskets above a mountain lake',
  terraces:'Terraced fields at sunrise',
  farmer:'A farmer checking rice seedlings',
  discussion:'An outdoor discussion with growers',
  soil:'A seedling in a handful of soil',
  solar:'Solar irrigation in the hills',
  tomato:'Tomatoes under cover'
};
