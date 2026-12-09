# LLM tells

The habits that make text read as machine-written, grouped by how durable they are. Use this list to revise a draft
and to fill in a profile's **Avoid** list. It is not a detector: people write all of these, and a target corpus
may use some of them on purpose. Remove a tell when the target doesn't use it, and keep it when the target does.

Sources: WikiProject AI Cleanup's "Signs of AI writing" (2025; it treats signs as observations, not rules, and asks
for several signs together), the Reuters Institute's piece on how AI prose diverges from human writing, corpus
studies of post-2023 vocabulary ("delve", "intricate", "commendable" spiked), and stylometry work finding that AI
*writers* leave a consistent footprint (lower lexical diversity and entropy) while AI *editors* mostly don't.
Vocabulary tells change with each model generation. Structural tells last longer.

## 1. Structure and rhythm (most durable, most important)

- **Even sentence lengths.** Most sentences fall between 15 and 25 words, with few very short or very long ones.
  Human prose swings in length.
- **Even paragraph lengths.** Most paragraphs run three or four sentences. Some targets prefer one or two, and
  others write long paragraphs.
- **Negative parallelism.** "It's not X, it's Y." "Not just X, but Y." "This isn't about X; it's about Y."
- **Triads.** Lists of three: three adjectives, three parallel clauses, three bullets.
- **Trailing commentary.** A clause hung off the end of a sentence to say what it means: ", highlighting the
  importance of…", ", underscoring…", ", ensuring…", ", paving the way for…".
- **Signposting and summary.** "Let's explore…", "Here's a breakdown", "In summary", "Overall", "Ultimately", and a
  closing paragraph that restates the opening.
- **Transition-word openers.** "Moreover", "Furthermore", "Additionally", "However" at the start of many sentences.
  Human writers mostly link sentences through their content rather than through connectives.
- **Balanced hedging.** "While X, Y." "Both… and…". Every claim gets a counterweight, so no position is taken.
- **The same template every time.** A heading, a framing sentence, bullets with a bold lead-in and a colon, then a
  wrap-up.

## 2. Formatting

- **Bold lead-ins on bullets** ("**Speed:** It is fast.").
- **Headings in Title Case** where the target uses sentence case.
- **Too many lists and headings** for the genre: a three-paragraph answer split into sections.
- **Em dashes** used heavily, often in pairs and with spaces around them. Many targets use almost none, and others
  use a lot.
- **Emoji, decorative symbols and arrows** in headings or bullets.
- **Curly quotes and dashes** in a target that uses straight quotes and hyphens, or the other way round.

## 3. Word choice (changes fastest)

- **Inflated verbs:** delve, navigate, leverage, harness, foster, embark, underscore, showcase, bolster,
  streamline, elevate, unlock, unleash, empower, garner, resonate.
- **Inflated adjectives:** pivotal, crucial, vital, paramount, robust, seamless, holistic, multifaceted, nuanced,
  intricate, meticulous, transformative, groundbreaking, cutting-edge, vibrant, dynamic, enduring.
- **Inflated nouns:** landscape, realm, tapestry, testament, interplay, synergy, plethora, myriad, journey.
- **Stock phrases:** "plays a crucial role", "stands as a testament", "in today's fast-paced world", "a wide range
  of", "at the heart of", "when it comes to", "it's important to note", "it's worth noting".
- **Puffery and vague attribution:** "renowned", "world-class", "breathtaking", "experts agree", "studies show"
  (with no study named), "is widely regarded as".
- **Boosters:** truly, really, incredibly, deeply, significantly, absolutely.
- **Words in fashion:** newer models swap "delve" for words like "core", "modern" and "key". Look for any word the
  draft uses far more often than the target does, not only the words on this list.

## 4. Tone and stance

- **Uniform enthusiasm**, and politeness that doesn't fit the genre (exclamation marks, "Great question").
- **Chat framing in a document:** "I hope this helps", "Let me know if…", "Feel free to…", "Certainly!".
- **Talking about the text itself:** "In this article we'll…", "This guide will walk you through…".
- **Editorialising** in genres that report facts: telling the reader what is significant, inspiring or important
  instead of showing it.
- **Generic examples** where the target would name a specific form, program, date, amount or place.
- **Missing the target's own hedges and commitments.** Legal and regulatory text says "must", "may" and "should"
  with precise meanings, while LLM text drifts toward "can" and "it's recommended".

## 5. Coherence

- **Neat on the surface, loose underneath.** Every paragraph is well formed, but the argument doesn't build:
  paragraphs could be reordered without loss.
- **Restating instead of advancing.** The second sentence of a paragraph says the first one again in other words.
- **Overly safe topic sentences.** A paragraph opens with a general claim and then lists examples. Many targets
  lead with the specific fact or the instruction instead.

## Fixing them

Remove the tell *and* rebuild the sentence the way the target would write it. Deleting "crucial" and leaving the
sentence otherwise intact usually leaves a hole. Pull the replacement from the profile's **Swaps** list or from a
sample, not from a synonym. For rhythm, the fix is structural: merge some sentences, split others, and cut the
summary sentence.
