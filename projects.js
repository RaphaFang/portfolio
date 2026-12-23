/* All project text lives here. To add a project: add an entry and put media/<id>.png beside it.
   Every figure below comes from the named repository. */
const projects=[
{id:'energy',repo:'energy_trading_environment',name:'Danish electricity trading',year:'2026',status:'Thesis, in progress',role:'Solo project',stack:'Python, DuckDB, scikit-learn, LightGBM, linear programming',
 line:'Forecasts electricity prices a day ahead, and tests how much a trader can really know before the market closes.',
 alt:'Two charts. Left: the model explains 0.757 of the variation in day-ahead price and about zero of the imbalance spread. Right: the spread loses almost all its autocorrelation within a day.',
 cap:'R² for west Denmark, and how quickly the imbalance spread forgets its own past. The spread is the imbalance price minus the day-ahead price.',
 body:[
 ['The question','Electricity in Denmark is sold a day ahead. Bids close at noon, and the final imbalance price appears only after delivery. In October 2025 the day-ahead market also moved from hourly to 15-minute prices.','I wanted to know how much a small trader could earn with only the information available at noon, and how much the change to 15 minutes matters.'],
 ['Price forecast','The final model averages Ridge, Lasso and LightGBM, retrained on the latest 12 months. I compared 44 setups against a Lasso model trained once.',{table:[['Average error (EUR/MWh)','Before','After','Change'],['West Denmark (DK1)','20.09','17.60','−12.4%'],['East Denmark (DK2)','23.10','18.70','−19.0%']]}],
 ['The result that did not work','Predicting the imbalance spread failed. Three rounds and twenty variants all ended close to zero, using the same features that predict the price well.','The spread remembers its past for about an hour, and bids are placed at least twelve hours ahead. The limit is the information, not the model.'],
 ['How I checked it',{list:['Found and removed two features that used data published after bidding closed.','Kept a final test period separate. One variant seemed to capture 16% of the possible profit, then dropped below 1% there.','Repeated training with eight random seeds. One result that seemed significant changed sign between seeds, so I rejected it.']}],
 ['What’s next','The next step is to measure how much money a better forecast could add for a heat plant with storage. If the gap is under 10%, reinforcement learning is not worth building.']]},
{id:'reports',repo:'News-and-Market-Sentiment-Analytics',name:'Reading Danish annual reports',year:'2026',status:'Course project',role:'Solo project',stack:'Python, Ollama, Qwen 27B, vector search, XBRL',
 line:'Tests whether a language model running locally can pull reliable facts out of Danish company reports.',
 alt:'Overall accuracy per setting. The local model scores about 96 percent on 100 reports and 78 to 82 percent on 10 long reports. Claude Opus 5.5 scores 99.3 and 97.3.',
 cap:'Overall accuracy on 100 reports and on a separate set of 10 long reports.',
 body:[
 ['The question','Danish companies file annual reports in different layouts, mostly in Danish. Reading them by hand is slow, and sending them to an outside service is not always possible.','I tested whether an open model on local hardware is accurate enough, and whether giving it only the relevant passages helps.'],
 ['What I did',{list:['Collected an index of about 2 million filings and drew a sample of 100 reports.','Asked 17 questions of each report, from profit and equity to risks and outlook.','Required a quoted sentence as evidence for every answer.','Compared reading the full text with retrieving the best passages first.']}],
 ['How it was scored','Many filings include machine-readable figures (XBRL), which gave me an independent answer key for the numbers. For most of the other questions the reference was a stronger model, Claude Opus 5.5. I checked 90 of its answers by hand and 96.7% were right.'],
 ['Results','On 100 reports, every local setting reached about 96%. Retrieval gave the same accuracy in less time: 2.1 hours in total against 3.5.','On 10 long reports the local model fell to between 78% and 82%.'],
 ['Limits','The long-report set is small, so that drop shows a direction and not an exact size. Because Claude supplied most of the text references, its own score on those questions is not a fair comparison.']]},
{id:'stock',repo:'Stock-Insights--DONE',name:'Stock Insights',year:'2024',status:'Finished',role:'Solo project',stack:'Kafka, Spark, FastAPI, MySQL, Docker, AWS',
 line:'A streaming pipeline that turns live Taiwan stock trades into moving averages on a web chart.',
 alt:'Diagram of three servers: Kafka and MySQL receive live trades, Spark aggregates them, and FastAPI pushes results to a browser chart.',
 cap:'How data moves through the three servers.',
 body:[
 ['The goal','I wanted to learn how to run a data pipeline across several machines, using live data that does not wait for you.'],
 ['How it works',{list:['Trades arrive over a WebSocket and go straight into Kafka.','Spark combines all trades within a second into one price, then computes 5, 10 and 15 second moving averages.','Results return to Kafka, and FastAPI pushes them to the browser.','A queue collects records and writes them to MySQL in batches.']}],
 ['Why it is built this way','There can be more than ten trades per second. Spark combines them first, so every later step handles one record per second for each stock.','Kafka sits between all the parts. Processing, storage and display can then run on separate servers.']]},
{id:'vocab',repo:'lang_db',name:'Vocabulary trainer',year:'2026',status:'Personal tool',role:'Solo project',stack:'Python, PostgreSQL, pgvector, sentence embeddings',
 line:'A command-line tool that stores the words I am learning and decides when I should see each one again.',
 alt:'Line chart of the chance of remembering a word. Each successful review makes the curve fall more slowly, with gaps of 3, 11, 35, 101 and 269 days.',
 cap:'Output of the project’s scheduler for one word, assuming every review goes well.',
 body:[
 ['Why I built it','I learn words in more than one language. I wanted a tool that schedules reviews well and also makes me write with the words, not only recognise them.'],
 ['How it works',{list:['Reviews follow FSRS-5, a published memory model, which I implemented in Python.','The schedule can be refitted to my own review history.','Each word is stored with an embedding, so the database can find words with related meanings across languages.','Writing practice picks ten related words, because related words are easier to use in one paragraph.']}],
 ['A design choice','Similar words are never stored. The database looks them up by distance each time, so new words are included immediately and there is no list to keep up to date.']]},
{id:'taipei',repo:'Taipei-Day-Trip--DONE',name:'Taipei Day Trip',year:'2024',status:'Finished',role:'Solo project, front end and back end',stack:'FastAPI, MySQL, Redis, JavaScript, Docker, GitHub Actions',
 line:'A travel booking site where visitors browse attractions by metro station, book a trip and pay by card.',
 alt:'Taipei Day Trip home page with a search box over a photo of Taipei 101 and a row of metro station names.',
 cap:'The home page, with search and the list of metro stations.',
 body:[
 ['What it does',{list:['Search attractions by name, or filter by metro station.','Sign up, sign in with Google, or reset a password by email.','Add trips to a cart, pay by card and see past orders.']}],
 ['How it is built','The back end is an asynchronous REST API in FastAPI with MySQL. Carts are kept in Redis with an expiry time, so abandoned ones clear themselves.','The front end is plain HTML, CSS and JavaScript, without a framework. Sign-in uses a token stored in a cookie.','Payment goes through TapPay. GitHub Actions deploys the site in Docker.']]}];
const other=[
{repo:'Crypto-Insights',year:'2025',name:'Bitcoin Insights',line:'Streams live Bitcoin trades from Binance and computes a 10-second average price with 2 to 5 seconds of delay.',stack:'Kafka, Flink, Java, ClickHouse, Grafana'},
{repo:'sdu-ds-2026-spring',year:'2026',name:'Estimating body fat',line:'Regression models that estimate body fat from tape measurements, with separate models for men and women.',stack:'R, linear regression, robust regression'},
{repo:'sdu-25-final-team-project',year:'2025',name:'Life expectancy anomalies',line:'Team project on life expectancy by country. My part detects sudden and long-term breaks in each country’s trend.',stack:'Python, pandas, Plotly'}];
