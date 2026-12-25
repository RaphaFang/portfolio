/* Every project on the site. id = its folder in projects/.
   status: '' | 'new' | 'soon'. date is shown on the cards and the project page. course = the class at the University of Southern Denmark it was made for. topic and tech and year decide the three ways of listing them. */
const topics=['LLM','Machine learning','Data engineering','Web applications','Statistics'];
const projects=[
{id:'reports',name:'Reading Danish annual reports',status:'new',date:'Dec 2026',year:'2026',role:'Solo project',topic:'LLM',tech:['Python','Language models','Vector search'],repo:'News-and-Market-Sentiment-Analytics',report:true,course:'News and Market Sentiment Analytics',
 line:'Can a language model on my own computer pull reliable facts out of company reports?'},
{id:'texttrace',name:'TextTrace',status:'new',date:'Dec 2026',year:'2026',role:'Team of three. I prepared the data and trained the detector.',topic:'Machine learning',tech:['Python','scikit-learn','Streamlit'],repo:'TextTrace',report:true,course:'Applied Machine Learning and Data Visualization',
 line:'Was a text written by a person or by AI? See which words give it away.'},
{id:'diabetes',name:'Diabetes prediction',status:'',date:'Oct 2026',year:'2026',role:'Team of three. I did the modelling.',topic:'Machine learning',tech:['Python','scikit-learn'],repo:'sdu-ds-2026-fall/tree/main/AML/kaggle',course:'Applied Machine Learning',
 line:'First place in a small Kaggle competition. Answer the survey and see what the model says.'},
{id:'bitcoin',name:'Bitcoin Insights',status:'',date:'Aug – Oct 2025',year:'2025',role:'Solo project',topic:'Data engineering',tech:['Kafka','Flink','ClickHouse','Python','FastAPI','DuckDB'],repo:'Crypto-Insights',
 line:'An alert when the price of Bitcoin moves unusually far from its average.'},
{id:'kolding',name:'Kolding Pulse',status:'',date:'May 2025',year:'2025',role:'Hackathon team. I worked on parking.',topic:'Data engineering',tech:['Python','FastAPI','DuckDB'],repo:'hackathon_2026',
 line:'A dashboard about the city centre of Kolding: who is there, how long they stay and how full the car parks may be.'},
{id:'taipei',name:'Taipei Day Trip',status:'',date:'Jun – Jul 2024',year:'2024',role:'Solo project, front end and back end',topic:'Web applications',tech:['Python','FastAPI','SQL','JavaScript'],repo:'Taipei-Day-Trip--DONE',
 line:'Browse sights in Taipei by metro station, book a trip and check out.'},
{id:'bodyfat',name:'Estimating body fat',status:'',date:'May 2026',year:'2026',role:'Solo project',topic:'Statistics',tech:['R','Regression'],repo:'sdu-ds-2026-spring/tree/main/817_statistic_modeling/project',report:true,course:'Statistical Modelling for Data Science',
 line:'Two formulas that estimate body fat from a tape measure, one for men and one for women.'},
{id:'genes',name:'Genes and cancer relapse',status:'',date:'May 2026',year:'2026',role:'Team of three. I did almost all of it.',topic:'Statistics',tech:['R','Multivariate statistics'],repo:'sdu-ds-2026-spring/tree/main/805_multivariate_statistical_analysis/team_project',report:true,course:'Multivariate Statistical Analysis',
 line:'Two statistical tests, the same patients, and different answers.'},
{id:'lifeexpectancy',name:'Life expectancy anomalies',status:'',date:'Dec 2025',year:'2025',role:'Team of five. I did the anomaly detection and joined the parts into one app.',topic:'Statistics',tech:['Python','pandas','DuckDB'],repo:'sdu-25-final-team-project',report:true,course:'Programming for Data Science',
 line:'Pick a country and find the years when it moved differently from the rest of the world.'},
{id:'energy',name:'Danish electricity trading',status:'soon',date:'2027',year:'2027',role:'Personal project',topic:'Machine learning',tech:['Python','LightGBM','DuckDB'],
 line:'Forecasting prices and bidding in the Danish electricity market.'},
{id:'vocabulary',name:'Vocabulary trainer',status:'soon',date:'2027',year:'2027',role:'Personal tool',topic:'Web applications',tech:['Python','SQL','Vector search'],
 line:'Stores the words I am learning and decides when I should see each one again.'}];

/* The three ways of listing: by topic, by technology and by year. The choice is shared by the home page and the list on the left. */
const techs=[['Python',['Python','pandas','scikit-learn','LightGBM']],['Backend and web',['FastAPI','JavaScript']],['Databases',['DuckDB','SQL','ClickHouse','Vector search']],['Streaming',['Kafka','Flink']],['Language models',['Language models']],['R and statistics',['R','Regression','Multivariate statistics']]];
const newest=p=>p.status=='soon'?0:Date.parse('1 '+p.date.split(' – ').at(-1));
const groups=by=>by=='tech'?techs.map(([t,has])=>[t,projects.filter(p=>p.tech.some(x=>has.includes(x)))]):
 by=='year'?[...new Set(projects.map(p=>p.year))].sort().reverse().map(y=>[y,projects.filter(p=>p.year==y).sort((a,b)=>newest(b)-newest(a))]):
 topics.map(t=>[t,projects.filter(p=>p.topic==t)]);
const order=()=>{try{const by=sessionStorage.by;return['tech','year'].includes(by)?by:'topic'}catch{return'topic'}};
const setOrder=by=>{try{sessionStorage.by=by}catch{}document.dispatchEvent(new CustomEvent('order',{detail:by}))};
