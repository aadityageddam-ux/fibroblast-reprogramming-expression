# AI-use record

## How I worked with AI

At the start of the project, I asked Codex to work with me as a collaborator. I asked questions when I wanted to understand a choice, and I asked Codex to ask me questions when it needed my input. When I wanted something done, I asked for a few ways to approach it and an explanation of why each option might work. I chose the direction and asked Codex to wait for my approval before making changes. Some suggestions had mistakes, and some options added very little to the project. In those cases, I had to get creative and come up with a solution that fit what I wanted to show.

## AI tools and how I used them

I used **OpenAI Codex (GPT‑6.2 Sol, high reasoning effort)** throughout the project. Codex helped write and revise the Python scripts, check the expression values against the published data, make and revise the figures, refine the poster text, and run a clean rebuild. I also asked Codex to use three research agents to find aging and genomics posters that met my requirements for clear figures, where each visual explained part of the study design or showed a distinct result.

## Key prompts

### Prompt 1 — Organizing the Python workflow

**Decision.** The original figures were saved as PNGs. I needed a workflow that let a grader rebuild them from the published GEO data and let me revise the figures during poster design. The options included a single Python script, a notebook, and separate scripts for data preparation and plotting.

**Actual prompt**

> Which one is most robust and gives us the most flexibility to make changes

**Reasoning.** I chose separate scripts for data preparation and plotting, with one command to run both. The grader could run the full analysis from the source data. When I only wanted to change a figure’s labels or layout, the plotting script could use the saved expression table.

### Prompt 2 — Checking the data and regenerated figures

**Decision.** Once the Python workflow was set up, I needed to check that it selected the right samples and reproduced the results in the two original figures. I wanted to do that before changing the figures for the poster.

**Actual prompt**

> A. Verify the data and compare both regenerated plots with the existing PNGs

**Reasoning.** A plot can look right even if a sample is assigned to the wrong donor or stage. I wanted all 30 extracted expression values checked against the published GEO matrix. I also wanted to compare the plotted points, donor pairings, and axis ranges with the original figures. That gave me a verified version to work from when I started revising the poster.

### Prompt 3 — Choosing visuals that earned their space

**Decision.** Codex suggested several supporting graphics, including a diagram showing how the GEO data became the plots. I had to decide whether those graphics gave readers enough information to justify the space they would take up.

**Actual prompt** (apostrophe corrected)

> I don't want marginaly useful graphics only things that add certain value, think what could replace this or improve this to show this specific conten

**Reasoning.** The workflow diagram repeated steps that the Methods already explained. I wanted each visual to help readers understand the study or see a result. I ended up choosing a paired-dot plot for Figure 3 because it showed how *S100A4* compared with the matched mock controls for each donor. That added a comparison alongside Figure 1, which showed how *S100A4* changed from baseline.

### Prompt 4 — Revising the Introduction using the ARO poster

**Decision.** I used the ARO poster, a previous poster I worked on, as a guide for how to organize the text in each section and design the overall layout. For the Introduction, I wanted to follow the way that poster moved from the problem and background to the study question.

**Actual prompt**

> ok rewrite our introduction following that ARO structure, make it flow naturally in complete sentences, keep the shorter research question and cite everything correctly

**Reasoning.** I wanted someone seeing the poster for the first time to understand why the project focused on skin fibroblasts and what the two genes could tell them. I chose to start with collagen loss as a concrete example of a change that happens with aging. From there, the Introduction could explain partial reprogramming and the two genes before ending with the shorter research question. I also wanted the citations close to the claims they supported.

### Prompt 5 — Verifying the clean run

**Decision.** Before finalizing the README, I wanted to test whether a grader could follow the run instructions and reproduce the results from a fresh copy of the project.

**Actual prompt**

> 1. collaborating with me and in chat lets finalize read me and verify a clean run first

**Reasoning.** I asked Codex to run the analysis in a temporary folder with no existing Python environment or saved results. That way, the test started with the same files a grader would have. The run recreated the expression table and all five figures, and each output matched the saved version exactly.

## What I decided and what Codex helped with

**What I decided.** I chose the research question, reviewed the 15-sample map, and decided which comparisons to include. I worked through what the results meant and how to explain them. For example, I kept the *S100A4* comparison with baseline separate from the matched-control comparison because they answered different questions. I also gave specific feedback on the figures. For Figure 3, I chose one row per donor and asked for filled and open circles to distinguish Day 10 from recovery.

**What Codex helped with.** Codex helped turn those decisions into Python code, check the extracted values against the GEO matrix, and generate the figures. It also helped refine the poster text and ran the clean rebuild. I reviewed the outputs as they came back and asked for changes when a figure or paragraph needed to explain something more clearly.

## What I checked or corrected

- **Figure 3 was hard to read at first.** An early version used different shapes for different donors. Each donor already had its own row, so I asked to use circles throughout. Filled circles show Day 10, and open circles show recovery.
- **I checked what “lower after recovery” meant.** For donor O2, *S100A4* was slightly above its own baseline but below its matched mock control. I kept those comparisons separate in the Results so readers could tell which samples were being compared.
- **I verified that the results could be reproduced.** I reviewed the sample map, and Codex checked all 30 extracted expression values against the published GEO matrix. The first clean run hit a certificate error while installing packages. Codex retried using the Windows certificate store. The run then rebuilt the expression table and all five figures from a fresh copy of the project, and they matched the saved versions exactly.
