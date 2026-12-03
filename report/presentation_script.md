# Presentation Script (8 minutes, solo)

**Slides:** Cocoa Compass Final Presentation — <https://claude.ai/artifact/BhwDZV47wKWeoU66bKza7S> (export to PDF or PowerPoint from the deck's Share › Export menu and save a copy here as `report/presentation.pdf`).

**Before you present:** open `dashboard/interactive_dashboard.html` in a browser tab and press *Reset all filters*; bring an HDMI/USB-C adapter (in person) or headphones (online); rehearse once with a timer. The live demo is the part most likely to run long — the screenshot on slide 11 is the backup.

| # | Slide | Time |
|---|---|---|
| 1 | Cocoa Compass | 0:00–0:20 |
| 2 | What separates a great chocolate bar from an average one? | 0:20–0:55 |
| 3 | From raw file to findings | 0:55–1:40 |
| 4 | Most bars are good. Few are great. | 1:40–2:00 |
| 5 | Simple recipes win. Vanilla costs the most. | 2:00–2:40 |
| 6 | There’s a sweet spot around 70%. | 2:40–3:05 |
| 7 | Where the beans grew barely matters. | 3:05–3:40 |
| 8 | Ratings rose as makers dropped vanilla. | 3:40–4:05 |
| 9 | A great bar is complex, rich and creamy. | 4:05–4:30 |
| 10 | One page to explore every bar | 4:30–5:10 |
| 11 | Three questions, three clicks | 5:10–6:25 |
| 12 | Can we predict a great bar? Only a little. | 6:25–6:55 |
| 13 | What this data can’t tell us | 6:55–7:35 |
| 14 | How to pick a great bar | 7:35–7:55 |
| 15 | Five lessons from one dataset | 7:55–8:15, trim if over time |
| 16 | Questions? | 8:15 |

## What to say

### 1. Cocoa Compass  `0:00–0:20`

Hi, I’m Yacine. My project is Cocoa Compass: I used 2,530 expert reviews of dark chocolate bars to ask what separates a great bar from an average one. I did this project on my own, so I built every part: the data cleaning, the statistics, the charts, the interactive dashboard, and a small prediction model.

### 2. What separates a great chocolate bar from an average one?  `0:20–0:55`

The data is the Flavors of Cacao database: 2,530 reviews of plain dark chocolate from 580 makers. For every bar we know who made it and where, where the beans grew, the cocoa percentage, the ingredients, a few tasting notes, and a rating from 1 to 5. A rating of 3.5 or more means “highly recommended”, and that is my definition of a great bar. The question: which of these things actually go with a high rating?

### 3. From raw file to findings  `0:55–1:40`

Here is the workflow. First I cleaned the data in a script, so it can always be rebuilt from the raw file. The main problems were cocoa stored as text, ingredients written two different ways, and place names that mixed countries, islands and even a city. I didn’t delete any rows. Then I ran nine statistical analyses, built eight charts and the dashboard, trained a small model, and finished with a bias review. Everything is on GitHub.

### 4. Most bars are good. Few are great.  `1:40–2:00`

First, the big picture. Most bars are rated “recommended”, around 3 to 3.5. Only 39% reach 3.5 or more, and nobody ever got above 4. So the scale is compressed, and any factor we find will move ratings by tenths of a point, not whole points.

### 5. Simple recipes win. Vanilla costs the most.  `2:00–2:40`

The clearest result is about the recipe. Bars with vanilla average 3.03, bars without average 3.24. That’s the biggest ingredient effect, and it stays significant in a regression that controls for cocoa, year, region and maker location. Alternative sweeteners carry a similar penalty. Lecithin, an emulsifier, looked bad by itself, but once I controlled for vanilla and year it was no longer significant. That was a good lesson in not trusting one-variable tests. Added cocoa butter makes no difference at all.

### 6. There’s a sweet spot around 70%.  `2:40–3:05`

Cocoa percentage matters, but not in a straight line. Ratings peak around 70% and drop for very dark bars: 85% and up average only 2.80. The overall correlation is weak, minus 0.15, because most bars sit right around 70%. The chi-square test agrees: 42% of bars in the 70 to 74% band are highly recommended, against 30% above 75%.

### 7. Where the beans grew barely matters.  `3:05–3:40`

This was the surprise. Chocolate is sold on its origin, Madagascar, Venezuela, Ecuador. But across the 21 origins with enough reviews, the averages are statistically the same. The ANOVA p-value is 0.62, the non-parametric test agrees, and every confidence interval overlaps the overall average. Note the axis starts at 2.9 so you can see the intervals; the whole spread is less than 0.16 points. A null result is still a result: what the maker does matters more than where the beans came from.

### 8. Ratings rose as makers dropped vanilla.  `3:40–4:05`

Ratings have gone up over time. Part of the reason shows in the middle panel: in 2006, 72% of reviewed bars had vanilla; by 2021 it was 1%. When I put year and ingredients in the same regression, year is no longer significant. I used three panels with a shared axis instead of a dual-axis chart, and the bottom panel shows that some years have few reviews, so those points are less reliable.

### 9. A great bar is complex, rich and creamy.  `4:05–4:30`

Finally, what does a great bar taste like? I tested each common tasting note. Bars described as complex, rich, creamy or smooth are far more likely to be highly rated; words like off, bitter or metallic almost never appear on a great bar. One caveat: the reviewer writes the notes and the score together, so this tells us how scores are described rather than what causes them.

### 10. One page to explore every bar  `4:30–5:10`

Now the application. The dashboard is a single web page that anyone can open by double-clicking, even offline. The purpose is to let someone answer their own questions without code. On the left are the filters: two sliders for cocoa percentage, two for review year, drop-downs for bean origin and maker location, checkboxes for growing region, and options to include or exclude lecithin, vanilla and cocoa butter. Reset puts everything back. At the top, five summary cards: number of bars, average rating, share highly recommended, average cocoa and number of makers, each showing the difference from the whole dataset. Below are the linked charts and a sortable table, and an About the data button explains the rating scale. Everything updates together when you change a filter.

### 11. Three questions, three clicks  `5:10–6:25`

LIVE DEMO. Switch to the browser with dashboard/interactive_dashboard.html already open (backup: this screenshot). 1) Set Vanilla to With: point at the cards, 353 bars, average 3.03, minus 0.16 versus all bars, 27% highly recommended. The chip above the cards shows the active filter. 2) Press Reset all filters, drag the cocoa Min slider to 85: about 87 bars, average 2.80. Point at the orange line in the scatter dropping on the right. Hover one dot to show the tooltip with maker, bar name and tasting notes. 3) Reset, click Madagascar on the map: 177 bars, 3.27. Click Venezuela in the drop-down: 253 bars, 3.23. The cards barely change, which is the ANOVA result you can feel. If time allows, sort the table by cocoa. Then switch back to the slides.

### 12. Can we predict a great bar? Only a little.  `6:25–6:55`

As an extension I trained a model to predict a highly recommended bar from things you know before tasting it. A baseline that always says “not great” is 61% accurate and completely useless, so I used ROC AUC. The random forest reaches 0.61: better than guessing, but weak. It relies on review year, vanilla and distance from 70% cocoa, which matches the statistics. Together with a regression R squared of about 7%, this tells me the dataset doesn’t capture what really makes chocolate great: the beans, the fermentation and the maker’s craft.

### 13. What this data can’t tell us  `6:55–7:35`

Some limits. All ratings come from one reviewer, so “great” means great to that palate. The sample is 45% U.S. makers and mostly five origins. These are associations: vanilla might partly stand for older, more commercial makers. Real small businesses are named in the data, so I only compare groups. Bars made in cacao-growing countries scored slightly lower, but that group is small and the reviewer’s taste comes from U.S. and European craft styles, so I treat it as a feature of this dataset, not of those producers. And in the charts I show uncertainty and sample sizes so they don’t overstate anything.

### 14. How to pick a great bar  `7:35–7:55`

So what do I recommend? If you want a great bar: aim for about 70% cocoa, read the ingredients and look for a short list without vanilla, and don’t pay extra just for an exotic origin. The next step would be adding data about the makers themselves and a second reviewer, to check the results aren’t just one palate.

### 15. Five lessons from one dataset  `7:55–8:15, trim if over time`

What I learned: cleaning decisions are part of the analysis; a non-significant result can be the headline; testing variables together can change the story; accessibility can be measured; and accuracy alone can hide a useless model. Since I worked alone, every component here is mine, and the GitHub history shows each milestone.

### 16. Questions?  `8:15`

Thank you, happy to take questions. Likely questions: Why 3.5 as the cut-off? It is the reviewer’s own “highly recommended” level. Why not use tasting notes in the model? They are written with the rating, so they would leak the answer. Why keep the 87 bars without ingredients? Their ratings and origins are still valid; they are only left out of ingredient analyses.

## Rubric checklist

- **Content (10):** purpose of the application (slides 1–2, 10), its page and every widget — sliders, drop-downs, checkboxes, ingredient options, Reset, summary cards, clickable map, hover tooltips, sortable table, About dialog (slides 10–11 and the live demo). Keep code out of the talk.
- **Division of labor:** sole author — say so on slides 1 and 15; the GitHub commit history shows each milestone.
- **Preparedness (5):** rehearse transitions to and from the browser; have the dashboard already open.
- **Timing (5):** target 8:00. If running long, shorten slide 15 (it is marked as the one to trim).