# Cocoa Compass Presentation Script (about 6 minutes)

**Slides:** Cocoa Compass Final Presentation

**Before you present:** Open `dashboard/interactive_dashboard.html` in a browser and press **Reset all filters**. Keep the dashboard open for the live demo. If the demo does not work, use the screenshot on slide 11. Practice once with a timer.

| # | Slide | Time |
|---|---|---|
| 1 | Cocoa Compass | 0:00–0:15 |
| 2 | What separates a great chocolate bar from an average one? | 0:15–0:35 |
| 3 | From raw file to findings | 0:35–0:55 |
| 4 | Most bars are good. Few are great. | 0:55–1:15 |
| 5 | Simple recipes win. Vanilla costs the most. | 1:15–1:45 |
| 6 | There’s a sweet spot around 70%. | 1:45–2:05 |
| 7 | Where the beans grew barely matters. | 2:05–2:25 |
| 8 | Ratings rose as makers dropped vanilla. | 2:25–2:45 |
| 9 | A great bar is complex, rich and creamy. | 2:45–3:05 |
| 10 | One page to explore every bar | 3:05–3:30 |
| 11 | Three questions, three clicks | 3:30–4:15 |
| 12 | Can we predict a great bar? Only a little. | 4:15–4:35 |
| 13 | What this data can’t tell us | 4:35–5:00 |
| 14 | How to pick a great bar | 5:00–5:25 |
| 15 | Five lessons from one dataset | 5:25–5:45 |
| 16 | Questions? | 5:45–6:00 |

## What to say

### 1. Cocoa Compass  `0:00–0:15`

Hi, I’m Yacine. This project is called Cocoa Compass. I studied 2,530 dark chocolate reviews to ask one question: what makes a great bar?

### 2. What separates a great chocolate bar from an average one?  `0:15–0:35`

The data includes the maker, bean origin, cocoa percentage, ingredients, tasting notes, and a rating from 1 to 5. I call a bar “great” when the rating is 3.5 or higher.

### 3. From raw file to findings  `0:35–0:55`

First, I cleaned the data and made the choices repeatable in code. Then I ran statistical tests, made charts, built an interactive dashboard, and trained a small model. The full project is on GitHub.

### 4. Most bars are good. Few are great.  `0:55–1:15`

Most bars score between 3 and 3.5. Only 39% reach 3.5 or higher. The average is 3.20, and no bar scores above 4. This means the differences are small, so I should not overstate them.

### 5. Simple recipes win. Vanilla costs the most.  `1:15–1:45`

The clearest recipe result is vanilla. Bars with vanilla average 3.03. Bars without it average 3.24. This difference is statistically significant. Lecithin looked negative by itself, but the effect disappeared after controlling for vanilla and year. That is why it is important to test variables together.

### 6. There’s a sweet spot around 70%.  `1:45–2:05`

Cocoa percentage does not work in a straight line. Ratings are highest near 70%. Bars at 85% or more average 2.80, compared with 3.24 for bars near 70%. Very dark chocolate was not automatically better in this dataset.

### 7. Where the beans grew barely matters.  `2:05–2:25`

Origin was the surprise. Across 21 origins, the average ratings were not significantly different. Origin explains only 0.8% of the rating differences. In this dataset, the maker and recipe matter more than the country on the label.

### 8. Ratings rose as makers dropped vanilla.  `2:25–2:45`

Ratings increased over time, while vanilla became much less common. Vanilla appeared in 72% of reviewed bars in 2006 and only 1% in 2021. After I included ingredients in the model, year was no longer significant.

### 9. A great bar is complex, rich and creamy.  `2:45–3:05`

High-rated bars were more often described as complex, smooth, rich, or creamy. Low-rated bars more often had words like bitter, metallic, rubbery, or off. These are descriptions from the reviewer, so they show a connection, not proof of cause.

### 10. One page to explore every bar  `3:05–3:30`

The dashboard lets people explore the data without writing code. It has filters for cocoa, year, origin, region, maker location, and ingredients. The summary cards, charts, map, tasting notes, and table update together. Reset returns everything to the full dataset.

### 11. Three questions, three clicks  `3:30–4:15`

**Live demo. Keep this short.**

First, choose **Vanilla: With**. The average falls to 3.03.

Second, press **Reset**, then set the cocoa minimum to **85%**. The average falls to about 2.80.

Third, press **Reset**, click **Madagascar**, and then choose **Venezuela**. The cards barely change. That gives a simple, visual example of the origin result.

If there is time, hover over one point to show the bar name, maker, and tasting notes. Then return to the slides.

### 12. Can we predict a great bar? Only a little.  `4:15–4:35`

I also trained a small random forest model. Its ROC AUC was 0.61, where 0.50 means guessing. So it found some patterns, but it was weak. Accuracy alone can be misleading because a model can look accurate by always saying “not great.”

### 13. What this data can’t tell us  `4:35–5:00`

There are important limits. One reviewer supplied the ratings. The sample is also heavily U.S.-based, and some origins have few reviews. Vanilla may be connected to the type of maker rather than causing a lower score. I compare groups, not individual companies, and I show uncertainty where possible.

### 14. How to pick a great bar  `5:00–5:25`

Based on this dataset, I would start near 70% cocoa and read the ingredient list. I would not pay extra only because a bar lists an exotic origin. The next step would be to add maker details and ratings from a second reviewer.

### 15. Five lessons from one dataset  `5:25–5:45`

My main lessons are simple: document cleaning choices, report null results, test variables together, check accessibility, and compare models with a baseline. I built the pipeline, analysis, charts, dashboard, model, and report.

### 16. Questions?  `5:45–6:00`

Thank you. I’m happy to answer questions.

## Short answers for likely questions

- **Why use 3.5 as the cutoff?** It is the reviewer’s “highly recommended” level.
- **Why not use tasting notes in the model?** The reviewer writes the notes with the rating, so that would give the model the answer.
- **Why keep bars with missing ingredients?** Their ratings and origins are still useful. I leave them out only of ingredient analyses.

## Quick timing advice

Keep the live demo under 45 seconds. If you are running late, move directly from slide 13 to slide 14 and skip the five lessons slide. Speak from the short paragraphs above instead of reading every number on the slides.
