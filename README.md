# ReWear: AI-assisted resale listings

> **Give your clothes a second story.** ReWear turns a piece you no longer wear into a ready-to-post resale listing. The AI suggests the details and writes the draft; the seller reviews, prices and approves every listing.

**Group 5:** Manshi Patel & Shruti Patel · *Generative AI for Business* · Final project, December 2026

| | |
|---|---|
| 🎬 **Demo: final presentation video (9:20)** | **[▶ Watch / download](media/ReWear_Final_Presentation_Video.mp4)** ([direct MP4](https://github.com/ShrutiPatel0311/ReWare/raw/main/media/ReWear_Final_Presentation_Video.mp4)) |
| 📣 **Promo video for a non-technical audience (4:53, optional)** | **[▶ Watch / download](media/ReWear_Promo_Video.mp4)** ([direct MP4](https://github.com/ShrutiPatel0311/ReWare/raw/main/media/ReWear_Promo_Video.mp4)) |
| 📊 **Slides** | [`docs/presentation/ReWear_Final_Presentation.pptx`](docs/presentation/ReWear_Final_Presentation.pptx) |
| 🧪 **Evaluation** | [`evaluation/`](evaluation/) (code + results, reproducible in about 2 minutes) |

![ReWear home page](docs/screenshots/01_home.png)

---

## Contents

1. [The problem](#1-the-problem)
2. [The solution](#2-the-solution)
3. [How to run and use it](#3-how-to-run-and-use-it)
4. [The data](#4-the-data)
5. [Evaluation results](#5-evaluation-results)
6. [Demo and promo videos](#6-demo-and-promo-videos)
7. [Reflection](#7-reflection)
8. [AI tools we used](#8-ai-tools-we-used)
9. [Repository structure](#9-repository-structure)
10. [Sources and citations](#10-sources-and-citations)

---

## 1. The problem

Most closets are full of clothes nobody wears. A widely reported 2018 study found that people don't wear at least 50% of their wardrobes [[2]](#10-sources-and-citations). The US sent about 11.3 million tons of textiles to landfill in 2018 [[3]](#10-sources-and-citations), and an estimated USD 500 billion of value is lost every year to clothing that is barely worn and rarely recycled [[4]](#10-sources-and-citations).

Reselling is the obvious second life for these clothes, but **every resale app starts with an empty form**. Before a single coat can sell, the owner has to photograph it, name it, pick a category, write a description, choose hashtags and set a price. The result:

- **Listings never get written.** One listing feels like a chore, so the other five pieces go back in the closet.
- **Listings are inconsistent.** Vague descriptions and wrong categories mean buyers scroll past.
- **Businesses can't scale it.** Thrift stores and campus resale programs need a consistent title, category and description for hundreds of items.

**Who has the problem:** college students and young professionals (full closets, little time), casual sellers (want a professional result without learning the craft), and secondhand businesses (need consistency at volume).

> *"Maya"*, the end-of-semester student in our presentation, is an illustrative scenario, not user research. We did not measure listing time, so we make no time-saving claim.

## 2. The solution

ReWear is a **resale workspace with a human-in-the-loop AI assistant**. It is a co-pilot for the listing, not an autopilot: it removes the blank page, but the seller makes every decision.

### Workflow

| Step | What happens | Status |
|---|---|---|
| **1. Sell Wishlist** | Save each piece you might sell (name, type, colour, optional photo). Each piece shows a status: *Not listed · Draft ready · Ready to post*. Saved in the browser. | ✅ Built |
| **2. Choose a workflow** | **Manual mode**: a template baseline that runs fully offline. **Live AI mode**: the item is sent to our server for suggested attributes, follow-up questions and a written draft. | ✅ Built |
| **3. Seller review** | Title, category and colour are pre-filled; the seller confirms condition, size, brand and flaws. Every field is editable. | ✅ Built |
| **4. Missing-information check** | ReWear refuses to draft until title, category, colour, condition and size are filled in. It asks instead of guessing. | ✅ Built |
| **5. Editable draft** | Title, description and hashtags. The seller sets the price (ReWear never predicts a price), edits, approves and copies or exports the listing as `.txt`. The app records whether each approved listing came from manual or AI mode. | ✅ Built |
| **Auto-tagging** | A trained tagger predicts category, colour and occasion from an item's title. | 🧪 Evaluated offline, not yet connected to the app |
| **Confidence routing** | Tags with ≥ 0.80 confidence are pre-filled; less-confident tags are flagged for the seller. | 🧪 Designed and tested offline |
| **Grounding check** | Automatically compare the draft against the confirmed facts and send it back if it invents anything. | 📝 Proposed |

✅ Built = working in the final build shown in the demo video. The runnable app in this repo (`app/ReWear_Resell_Studio.html`) covers the wishlist, seller review, and draft, price and approve steps offline (without the workflow toggle, missing-information check or export); see [How to run](#3-how-to-run-and-use-it).

<table>
<tr>
<td><img src="docs/screenshots/02_wishlist.png" alt="Sell wishlist" width="400"></td>
<td><img src="docs/screenshots/06_step1_review.png" alt="Step 1: seller review" width="400"></td>
</tr>
<tr>
<td align="center"><em>Sell Wishlist with status per piece</em></td>
<td align="center"><em>Step 1: seller reviews pre-filled details</em></td>
</tr>
<tr>
<td><img src="docs/screenshots/07_missing_size.png" alt="Missing information check" width="400"></td>
<td><img src="docs/screenshots/08_step2_draft.png" alt="Step 2: editable draft" width="400"></td>
</tr>
<tr>
<td align="center"><em>Drafting is blocked until size is filled in</em></td>
<td align="center"><em>Step 2: editable draft; the seller sets the price</em></td>
</tr>
</table>

### Why it is *agentic*, not just one prompt

A single prompt writes something even when facts are missing. ReWear's workflow makes a decision at each step:

1. **Is the information sufficient?** If not, ask the seller (built: required-field check; live mode also shows the model's follow-up questions).
2. **Is each predicted tag confident?** At ≥ 0.80 pre-fill it, otherwise flag it (tested offline).
3. **Does the draft use only confirmed facts?** If not, send it back (proposed).
4. **Human approval.** ReWear never sets a price and never posts anything on its own.

### Architecture

```
Seller (browser, laptop or phone)
   │
   ▼
Frontend: HTML · CSS · JavaScript  ──►  localStorage (wishlist, approved listings)
   │  Manual mode: template baseline, fully offline
   │
   │  Live AI mode
   ▼
Local server: POST /api/analyze  → suggested category, colour, follow-up questions
              POST /api/draft    → title, description, hashtags
   │
   ▼
LLM API (called by the server with the developer's own API key)

Offline, separate component (Python):
  TF-IDF + logistic-regression tagger, evaluated on 41,491 products   [not wired in yet]

Proposed next: database, cloud hosting, tagger → live path, grounding check
```

## 3. How to run and use it

### A. Run the app (no install needed)

1. Clone or download this repository.
2. Open **`app/ReWear_Resell_Studio.html`** in any modern browser (Chrome, Edge, Safari, Firefox).
3. That's it: the app runs fully offline in the browser, with no server and no API key.

**Try this walkthrough:**

1. **Home**: read the problem and the three steps (wishlist → resell studio → human approval).
2. **Sell wishlist** → **Add a piece**: e.g. *Camel wool coat*, type *Coat*, colour *Camel*, optional photo.
3. **Resell studio** → choose the piece, add a brand, size and a flaw note (e.g. "tiny mark near hem").
4. Click **Review details & draft listing**. Check the suggested category, colour and condition, and confirm the size. Every field is editable.
5. Enter **Your asking price**, edit the draft, and click **Approve & copy listing**. The listing is copied to your clipboard and the piece shows as *Ready to post* in the wishlist.

Data is stored only in your browser's `localStorage`. Clearing site data resets the demo. `app/earlier_versions/` holds the Update 1 prototype for comparison.

### B. About the final build shown in the demo video

The demo video shows our final build, which adds three things on top of the app in this repository: a **workflow toggle** (Manual template baseline or **Live AI assistant**), a **missing-information check** that blocks drafting until size and condition are filled in, and **export** of approved listings as `.txt`. Live AI mode calls a local server (`POST /api/analyze`, `POST /api/draft`) that uses an LLM API with the developer's own key. That build and its server are not included in this repository, so they can't be run from here; the screenshots in this README and the [demo video](media/ReWear_Final_Presentation_Video.mp4) show them working. If the server isn't running, the app shows *"AI unavailable"* and the seller can switch back to Manual mode.

### C. Reproduce the evaluation

Requires Python 3.10+ (tested with Python 3.13).

```bash
cd evaluation
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python evaluate_tagger.py ../data/styles.csv
```

It prints the results and writes `evaluation_results.json` (takes about 1.5 minutes on a laptop CPU). Random seed is fixed at 42. We re-ran it on 2026-12-04 and again on 2026-12-11 (scikit-learn 1.10.0, pandas 3.0.5, numpy 2.5.3), and both runs reproduced the committed `evaluation_results.json` exactly.

## 4. The data

| | |
|---|---|
| **Dataset** | *Fashion Product Images (Small)* by Param Aggarwal, Kaggle [[1]](#10-sources-and-citations) |
| **License** | MIT, as listed for this dataset in public dataset catalogs (e.g. [Innovatiana](https://www.innovatiana.com/en/datasets/fashion-product-images-small)) |
| **File in this repo** | [`data/styles.csv`](data/styles.csv): product metadata only (44,446 rows, 4.1 MB). Images are not included. |
| **Private or confidential?** | No. Public product listings, with no personal data. No synthetic data was needed. |

**Columns used:** `productDisplayName` (input title, e.g. *"Nike Men Black Sports Shoes"*) → `articleType` (category), `baseColour` (colour), `usage` (occasion).

**Cleaning and split** (all in [`evaluation/evaluate_tagger.py`](evaluation/evaluate_tagger.py)):

| Step | Rows |
|---|---|
| Loaded (22 malformed rows with extra commas skipped) | 44,424 |
| Kept Apparel, Footwear, Accessories; dropped missing values and `usage = NA`; dropped labels with < 20 items so every class appears in train and test | **41,491** |
| Train (80%, stratified by category, seed 42) | 33,192 |
| Held-out test (20%) | **8,299** |
| Classes | category 72 · colour 39 · occasion 7 |

More detail: [`data/README.md`](data/README.md).

## 5. Evaluation results

**Question:** can a model reliably fill in the tags a seller would otherwise type by hand?

**Model:** TF-IDF features (word 1–2-grams + character 3–5-grams) → logistic regression (C = 5), one model per tag.
**Baselines:** (1) always predict the most common label; (2) our Update 1 keyword rules (pick a label whose name appears in the title).
**Metrics:** accuracy and macro-F1 (because about 3 in 4 items are Casual, accuracy alone hides rare classes), plus how a 0.80 confidence threshold splits the work between the AI and the seller.

### Accuracy on 8,299 held-out items

| Tag | Most-common label | Update 1 keyword rules | **ReWear tagger** | Tagger macro-F1 |
|---|---|---|---|---|
| Category (72 classes) | 17.0% | 48.4% | **97.5%** | 0.97 |
| Colour (39 classes) | 22.0% | 88.6% | **92.6%** | 0.86 |
| Occasion (7 classes) | 77.0% | 81.4% | **95.1%** | 0.64 |

- **Category** gains the most: titles rarely contain the exact label name, so keyword rules fail and a learned model succeeds.
- **Colour** improves less, because colour words usually do appear in titles.
- **Occasion** looks strong on accuracy but its macro-F1 is only 0.64: **Party scores F1 0.00** (4 test items) and **Smart Casual 0.27** (11 test items). Casual 0.97, Ethnic 0.97, Formal 0.85, Sports 0.85, Travel 0.57.

### Is it memorising duplicate titles?

58.6% of test titles never appear in the training set. On those unseen titles alone, accuracy is still **96.8%** (category), **91.1%** (colour) and **94.2%** (occasion).

### Confidence routing: when to trust the AI

| Tag | Share pre-filled at ≥ 0.80 confidence | Accuracy when confident | Accuracy when unsure (sent to seller) |
|---|---|---|---|
| Category | 95.0% | **99.1%** | 68.2% |
| Colour | 88.8% | **97.4%** | 54.7% |
| Occasion | 91.2% | **98.0%** | 64.2% |

**This is the result that shaped the product.** When the tagger is confident it is right 97–99% of the time; when it is unsure it is right only about half to two-thirds of the time. So confident tags can be pre-filled and the rest should go to the seller. Human review is what makes the system trustworthy, not an extra step.

### Example errors

| Title | True | Predicted |
|---|---|---|
| Portia Women Silver Flats | Flats | Heels |
| Nike Men Deep Red White Sports Shoes | White | Red |
| Park Avenue Men Grey Tie | Casual | Formal |
| Clarks Men Black Leather Loafers | Smart Casual | Casual |

Several "errors" are arguably label noise (a tie predicted *Formal*, a "Red White" shoe predicted *Red*).

Full output: [`evaluation/evaluation_results.json`](evaluation/evaluation_results.json).

### Limitations (please read)

- **Titles, not photos.** The tagger was tested on product titles. Tagging from a seller's photo is a different, harder task that we have not measured.
- **Not yet in the app.** The evaluated tagger is a separate Python component. The app uses templates (manual mode) or an LLM (live mode).
- **No end-to-end results yet.** We designed, but have not run, a test that compares manual and live AI mode on the same items (time per listing, fields corrected, unsupported claims in drafts, a 1–5 quality rubric). We do not report estimates in their place.
- **No cost measurement.** Cost per listing = AI tokens × provider price + hosting ÷ listings. We have not measured token usage.
- **The 0.80 threshold was chosen, not tuned.** A threshold sweep is future work.

## 6. Demo and promo videos

- 🎬 **Demo: final presentation (9:20)**: [`media/ReWear_Final_Presentation_Video.mp4`](media/ReWear_Final_Presentation_Video.mp4) ([direct MP4](https://github.com/ShrutiPatel0311/ReWare/raw/main/media/ReWear_Final_Presentation_Video.mp4)). Covers the problem, a live walkthrough of the app, the architecture, the agentic workflow, evaluation results, business recommendations and lessons learned. Narrated with an AI text-to-speech voice (see [Section 8](#8-ai-tools-we-used)).
- 📣 **Promo (4:53)**: [`media/ReWear_Promo_Video.mp4`](media/ReWear_Promo_Video.mp4) ([direct MP4](https://github.com/ShrutiPatel0311/ReWare/raw/main/media/ReWear_Promo_Video.mp4)). A short launch video that explains ReWear to a non-technical audience. It was produced for Update 2, so it shows the Update 2 version of the app.
- 📊 **Slides**: [`docs/presentation/ReWear_Final_Presentation.pptx`](docs/presentation/ReWear_Final_Presentation.pptx), with speaker notes on every slide.

> Both videos are stored in [`media/`](media/). On the file page, click **View raw** (or use the direct MP4 link) to play or download. The demo video was re-encoded from 104 MB to fit GitHub's 100 MB file limit; content is unchanged.

## 7. Reflection

### What worked

- **Narrowing the scope.** Update 1 tried to do everything: a digital wardrobe, an Outfit Lab for styling, and resale. Focusing on one job, turning a piece into a listing, let us build it properly and evaluate it against baselines.
- **Measuring instead of assuming.** Replacing our simulated keyword rules with a trained tagger, and testing both on 8,299 held-out items, moved category accuracy from 48% to 97.5% and gave us real evidence instead of a demo that only *looked* smart.
- **Letting the evaluation change the design.** The confidence analysis showed that unsure predictions are wrong a third to half of the time. That turned human review from a nice-to-have into the core of the product.
- **Keeping a manual baseline.** Manual mode works offline, gives a fallback when the AI service is down, and gives us something to compare live AI mode against.
- **Reproducibility.** A fixed seed and a single script meant we could re-run the evaluation before the final and get identical numbers.

### What didn't work

- **Keyword rules.** Our Update 1 approach reached only 48% on category, because product titles rarely contain the exact label name.
- **Rare occasions.** With 4 Party items and 11 Smart Casual items in the test set, the tagger never got Party right (F1 0.00). High accuracy hid this until we looked at macro-F1.
- **Integration.** The evaluated tagger never made it into the app, so the thing we tested and the thing we demo are still different components.
- **A prototype can look finished before it's measured.** Our Update 1 prototype looked complete, but every AI feature was simulated.
- **Facts needed checking.** One statistic in our early materials (an "82% of wardrobe unworn" figure) didn't match the headline of the source we linked, so the final presentation and this README use the source's own "at least 50%" figure.

### What we would do differently

- **Define the evaluation on day one,** including the end-to-end test with real sellers, so results are ready when the build is.
- **Narrow the scope earlier,** before building features (Outfit Lab) we later dropped.
- **Test on photos,** since sellers start from a photo, not a clean product title.
- **Wire the tagger into the app before polishing the UI,** and build confidence routing and the grounding check into the live path.
- **Handle class imbalance** (rebalancing or merging rare occasions) and tune the confidence threshold instead of picking 0.80.
- **Track cost per listing** from the first live API call.

### In our own words

The biggest lesson for us was that a prototype can look finished long before it has been measured. Our Update 1 app looked convincing, but none of its AI was real. Running a proper evaluation changed what we built. Once we saw that the tagger's unsure predictions were wrong a third to half of the time, human review stopped being an extra step and became the centre of ReWear. If we started again, we would write the test before designing the interface.

## 8. AI tools we used

AI tools were used throughout, as the course encourages. Every AI output was reviewed by us, and anything that could be tested was tested (see "How we verified").

| Tool | What we used it for |
|---|---|
| **Claude (Anthropic)**, via Claude projects | Helped build and refine the HTML/CSS/JS prototype; wrote the evaluation script (`evaluate_tagger.py`) and interpreted its results; drafted the presentation deck, narration script, speaker notes and Q&A preparation; produced the final and promo videos (slide rendering, screen captures, editing); drafted this README. |
| **ChatGPT (OpenAI)** | Early brainstorming of the ReWear concept and features (Update 1). |
| **LLM behind Live AI mode** | Powers `/api/analyze` (suggested attributes, follow-up questions) and `/api/draft` (title, description, hashtags). |
| **Kokoro TTS** (open-source, via `kokoro-onnx`) | AI-generated narration voice for the final presentation video [[8]](#10-sources-and-citations). |

**How we verified AI output**

- **Evaluation code:** re-ran `evaluate_tagger.py` on 2026-12-04 and 2026-12-11; both runs exactly matched the committed results. We checked for leakage by scoring unseen titles separately and compared against two baselines.
- **App:** every screenshot and the demo video are real captures of the running app, and we tested each feature (wishlist, required-field check, approve, export, AI-unavailable fallback) by hand.
- **Facts and statistics:** checked against the original sources listed below; one mismatched figure was corrected in the presentation.
- **Generated listings:** the product design itself requires a person to review and approve every AI draft.

## 9. Repository structure

```
.
├── README.md                     ← you are here
├── app/
│   ├── ReWear_Resell_Studio.html ← runnable app (rules and templates, offline)
│   └── earlier_versions/
│       └── ReWear_Update1_Prototype.html
├── evaluation/
│   ├── evaluate_tagger.py        ← tagger + baselines + confidence analysis
│   ├── evaluation_results.json   ← results reported above
│   └── requirements.txt
├── data/
│   ├── styles.csv                ← Kaggle Fashion Product Images (Small), metadata
│   └── README.md
└── docs/
    ├── presentation/ReWear_Final_Presentation.pptx
    └── screenshots/              ← real captures of the app
media/
├── ReWear_Final_Presentation_Video.mp4  ← demo (9:20)
└── ReWear_Promo_Video.mp4               ← promo (4:53)
```

No API keys, credentials or personal data are committed. `.gitignore` excludes `.env` files.

## 10. Sources and citations

**Data**

1. Aggarwal, P. *Fashion Product Images (Small)*. Kaggle (MIT License). https://www.kaggle.com/datasets/paramaggarwal/fashion-product-images-small

**Problem statistics**

2. FashionUnited (2018, Aug 16). "People do not wear at least 50 percent of their wardrobes, says study" (study by Movinga). https://fashionunited.com/news/fashion/people-do-not-wear-at-least-50-percent-of-their-wardrobes-says-study/2018081622868
3. U.S. Environmental Protection Agency. *Textiles: Material-Specific Data*. https://www.epa.gov/facts-and-figures-about-materials-waste-and-recycling/textiles-material-specific-data
4. Ellen MacArthur Foundation (2017). *A New Textiles Economy: Redesigning fashion's future*, as reported by Circular Online: "One truck of textiles landfilled or burned every second, says new MacArthur report." https://www.circularonline.co.uk/news/one-truck-textiles-landfilled-burned-every-second-says-new-macarthur-report/

**Software**

5. Pedregosa, F. et al. (2011). "Scikit-learn: Machine Learning in Python." *Journal of Machine Learning Research*, 12, 2825–2830. https://scikit-learn.org
6. pandas development team. *pandas*. https://pandas.pydata.org · NumPy: Harris, C. R. et al. (2020). "Array programming with NumPy." *Nature*, 585, 357–362. https://numpy.org
7. Google Fonts. *Archivo* typeface (used in the app UI). https://fonts.google.com/specimen/Archivo
8. hexgrad. *Kokoro-82M* text-to-speech model. https://huggingface.co/hexgrad/Kokoro-82M · thewh1teagle. *kokoro-onnx*. https://github.com/thewh1teagle/kokoro-onnx

**AI assistants**

9. Anthropic. *Claude*. https://claude.ai
10. OpenAI. *ChatGPT*. https://chatgpt.com
