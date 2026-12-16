# Job 1 explainer: PDF-SEGMENT (audio script)

Audio: `ravi-explainer-job01-PDF-SEGMENT.mp3` · Infographic: `job01-PDF-SEGMENT.png` · Version proven: v10, fixed in v11.

---

Hadi, this is Ravi. Job one is proven. Both of us ran it, both runs passed, and here is what it is, in about four minutes.

The job is called PDF segment. In one sentence: it cuts one unit's locked transcript into pages and panels.

How does it do that? The worker reads the unit straight through once, like a listener. Then it marks where the meaning turns, and cuts there. Each cut becomes a page. Inside a page there are at most four panels. Every beat lands in exactly one panel, and a page never splits a sentence. If two beats share one panel, the worker has to write down why.

What goes in is the unit's locked transcript. That's the one you locked. It never changes while the job runs, and the job checks that with a fingerprint of the file. What comes out is a small segments file: the pages in order, the panels on each page, and the reason for any shared panel. That file goes to job two, which builds a facts pack for each page.

Now, where does it sit? Picture the whole system as layers. Conversations, then context, then the locked transcript, then the unit PDFs, then the JSON compartments, then assets and render, and finally the live film. This job is the very first step of the PDF layer. Nothing comes before it. The locked transcript is enough. After it come the page facts, the drafts, the panel images, the assembly, a fresh independent check, and at the end, the unit PDF you stamp at eighty.

Here is the new part you asked for: two views of the same job, side by side.

First, the type. That's the job for any video. It doesn't know Section Zero exists. It has empty slots. A slot for the unit. A slot for the transcript. A slot for the standards. It knows it waits for a locked transcript with no change open. It knows it pulls in three groups of standards: transcript, visual and structure. And the number that matters here, how many panels fit on a page, is not written in the type at all. It lives in the standards. The type also fixes its steps: claim, read once, cut, check, seal. It fixes its checks. And its size: a ten minute bucket, an estimate of nine, killed at twenty.

And here is what it became when we gave it Unit six. The unit slot was filled with Unit six. The transcript slot was filled with your locked Unit six transcript, pinned to its exact version. Ten beats, about seventy three seconds. The standards slot gave it four panels per page, which comes from the two by two grid of the approved Units one to five.

So what is Unit six, story-wise? It's the slot machine unit, and it's the next one for your stamp. Our three axes from the workshop map can't tell a houseboat from a patrol boat. They're close on size, age and speed, yet one is a home and the other patrols. So we say, let's choose a different three. The slot machine rolls and lands on price, carrying capacity, and time on board. Then the houseboat's little step is copied back to the origin, it points toward the idea of a house, and that arrow turns into a cluster.

I cut that into three pages. Page one is the limit of the map. Page two is the slot machine and the new axes. Page three is the house arrow. Noema cut it into four pages, splitting it a bit finer.

How did we both satisfy it? My run took about one minute, three pages, eight panels, with two shared panels, each with a reason. Noema's run made four pages and ten panels, with no shared panels. Her time shows a fraction of a minute, but that's only sealing, because her prep was done earlier. Then we swapped. I reran her checks, she reran mine, and each of us read every page against the transcript. Both passed.

And this is what a run shows that a review can't. Same input, two honest answers. First, I wrote the unit as U six, she wrote unit zero six. Both passed, but later jobs join on that name. So version eleven fixes one spelling at creation. Second, eight panels against ten. The job never said when beats should share a panel, and that decides how many images get made. Version eleven now says: share a panel only when the picture stays the same.

One honest note: neither time is a clean sample yet, so the nine minute estimate stays until we time a run from the start.

That's job one. Job two, the page facts, is next.
