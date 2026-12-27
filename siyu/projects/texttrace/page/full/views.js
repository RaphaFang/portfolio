/* The seven views: their names, their empty boxes, and the text behind each information button. */
const KEEP = "Drag over words or points, or click one, and they stay marked in every view. Escape clears them. With the keyboard: Tab to a view, then the arrow keys, Shift and arrows, and Enter.";
const PARTS = "A text is read in parts of 150 words, at most 10, because the model was trained on texts of that length. The answer is the average of the parts so far, where longer parts count more.";
const plot = (label, kind = "") => `<div class="plot"${kind ? ' data-linked tabindex="0" role="group"' : ' role="img"'} data-kind="${kind}" aria-label="${label}${kind ? ". Arrow keys move, Enter keeps, Escape clears." : ""}"></div>`;

export const VIEWS = {
  words: {
    title: "Most notable words", short: "Words",
    html: `<div class="head"><div class="seg" role="group" aria-label="How to show the words"><button type="button" data-style="cloud" aria-pressed="true">Cloud</button><button type="button" data-style="bars" aria-pressed="false">Bars</button></div><p class="key"><span>Human</span><span style="--k:var(--c2)">AI</span></p></div>
      <div id="cloud" tabindex="0" role="group" aria-label="The words that push hardest. Arrow keys move, Enter keeps, Escape clears."></div><p class="foot" id="word-note"></p>`,
    see: "The words that push this text most towards human or towards AI. The harder a word pushes, the larger it is.",
    how: ["The model counts single words, pairs of words, and pieces of 3 to 5 letters. There are 400,000 of these features.",
      "The push of a feature is its value in the text, times the difference between its weight for AI and its weight for human.",
      "The push goes to the words behind the feature. A pair gives half to each word.",
      "What is left, such as the starting value of the model, is spread evenly. So all pushes add up to log(P(AI) / P(human)).",
      "The cloud shows up to 16 words for each side, the bars up to 8."],
    tip: "Point at a word to see how hard it pushes and where it is used. " + KEEP,
  },
  task: {
    title: "How much AI?", short: "Writing task", ai: true, plot: "ruler",
    html: `<p class="answer" id="a-task"></p>${plot("The answer from no AI to all AI, and its place after every word", "ruler")}`,
    see: "Top: the final chance of each step, from no AI to all AI. Bottom: the path of the answer, with one dot for every word. The diamond is the end.",
    how: ["The model with five answers is asked again after every word.", "The steps are numbered: human 0, polished 1, rewritten 2, generated 3, scratch 4. A dot is at the average step, weighted by the chances.",
      "Polished and rewritten texts started with a person. Generated texts come from the generate task of the MIRAGE dataset, and scratch texts were written by AI from scratch.", "The answer is the most likely of the four AI steps.", PARTS],
    tip: "Point at a bar to mark the words where that step was first. " + KEEP,
  },
  hexagon: {
    title: "Which model wrote it?", short: "Model hexagon", ai: true, plot: "hexagon",
    html: `<div class="head"><p class="answer" id="a-model"></p><button type="button" class="btn quiet" id="play">Play</button></div>${plot("The pull of the six models after every word", "hexagon")}`,
    see: "Each corner is one AI model. The path shows how the answer moves while the text is read. The star is the final answer.",
    how: ["A second model, trained on AI texts only, gives the chances of the six AI models after every word.", "The dot is the average of the corners, weighted by the chances. Near the middle it is undecided, near a corner it is sure.", PARTS],
    tip: "Press Play to read the text word by word in all views. " + KEEP,
  },
  verdict: {
    title: "Human or AI, word by word", short: "Human or AI", plot: "area",
    html: `<p class="key" id="k-verdict"></p>${plot("Chance of human and AI after every word", "area")}`,
    see: "The chance of human and of AI after every word. Together they are 100%.",
    how: ["The model with five answers is asked again after every word. The chance of AI is one minus the chance of human.", PARTS,
      "A dotted line shows where the leader changes. A new leader only counts if it stays first for 3 words.",
      "The page says AI when the chance of AI is 50% or more. The test results use the same rule.",
      "The original app names the most likely of its five answers instead. So for a few unsure texts it says human where this page says AI."],
    tip: "Point at the chart to see the word that was read at that moment. " + KEEP,
  },
  models: {
    title: "The six models, word by word", short: "Model shares", ai: true, plot: "area",
    html: `<p class="key" id="k-models"></p>${plot("Chances of the six models after every word", "area")}`,
    see: "The chances of the six AI models after every word. Together they are 100%.",
    how: ["It is the same model as in the hexagon. Each band is the chance of one AI model.", PARTS, "The names at the top show where another model takes the lead for at least 3 words."],
    tip: "Point at the chart to see all six chances after that word. " + KEEP,
  },
  accuracy: {
    title: "How often is it right?", short: "Accuracy", plot: "matrix",
    html: `<div class="head"><div class="seg" role="group" aria-label="Choose a question"><button type="button" data-question="written" aria-pressed="true">Who</button><button type="button" data-question="task" aria-pressed="false">How much</button><button type="button" data-question="model" aria-pressed="false">Model</button></div></div>
      <div class="stats" id="right"></div>${plot("Test results. Rows are what the text was, columns are what the detector said", "matrix")}`,
    see: "Each row is what the text really was. The columns are what the detector said, in percent of the row.",
    how: ["The test has 59,039 texts that the model never saw in training. It read the first 150 words of each.", "The questions about how much AI and which model only use the AI texts.",
      "The dotted frame is the answer for your text. The solid frame shows what one of the example texts really was."],
    tip: "Point at a column to mark the words where that answer was first. Open Test texts to fill the table with only some of the texts.",
  },
  explore: {
    title: "Where does it go wrong?", short: "Test texts",
    html: `<div class="head"><select id="source" aria-label="Texts from"><option value="">All sources</option></select><select id="writer" aria-label="Written by"><option value="">All writers</option></select></div>
      <p id="chosen"></p>${plot("Share of wrong answers for each source, and for each year of two conferences")}<p class="key"><span>ICLR</span><span style="--k:var(--c2)">NeurIPS</span></p>`,
    see: "The share of wrong answers. Top: for each source. Bottom: for each year of the two conferences. The question is the one chosen under Accuracy.",
    how: ["ICLR and NeurIPS are peer reviews from two conferences. The other texts are Reddit posts, answers to questions, and two parts of the MIRAGE dataset.",
      "Only the peer reviews have a year. It is the year of the conference, also for the AI versions.", "Small groups jump around by chance, so check the number of texts."],
    tip: "Choose a source or a writer, click bars or years, or drag over them. The table under Accuracy then only shows those texts.",
  },
};
export const OPEN = ["words", "task", "hexagon", "verdict", "models"];
