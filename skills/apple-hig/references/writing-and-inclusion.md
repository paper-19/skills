# Writing, inclusion, branding and right-to-left

From HIG → Foundations → Writing (December 2025), Inclusion, Branding and Right to left, paraphrased.

## Writing

### Getting started

- **Define the voice:** who the app talks to, what words they know, and how
  they should feel. Keep a **list of terms** and stick to it.
- **Match the tone to the moment:** direct and plain for errors and serious
  situations; lighter for successes.
- **Be clear:** check that every word is needed; use fewer if possible; read
  it aloud.
- **Write for everyone:** plain language, no jargon, nothing gendered, ready
  for screen readers and translation.

### Best practices

- **Each screen's purpose:** put the most important information first. If
  there's more than one idea, split it across screens.
- **Action-oriented labels:** buttons and links are verbs, clear rather than
  clever. "Send", not "Let's do it!". Links describe their destination, never
  "Click here".
- **Patterns:** reuse the same phrasing for the same situations.
- **Capitalisation:** choose a style **for each kind of element** and apply
  it everywhere. Title case is more formal; sentence case more casual.
- **Multi-step flows:** a consistent vocabulary: "Get Started" to begin,
  "Continue" or "Next" for steps, "Done" to finish.
- **Possessives sparingly:** "Favorites", not "Your Favorites". **Avoid "we"**
  ("We're having trouble…" becomes "Unable to load content").
- **Device-appropriate words:** "click" on a Mac, "tap" on touch devices.
  Fit the length to the screen and context.
- **Empty states:** say what to do next, with a button for it. Don't put
  crucial information there, since it disappears.
- **Errors:**
  - prevent them where possible;
  - show them **next to the problem**;
  - don't blame;
  - say how to fix it ("Choose a password with at least 8 characters", not "too short");
  - no "oops" or "uh-oh".

  If wording can't fix a common error, change the interaction.
- **Delivery method:** match urgency and context (notification, alert,
  inline, sheet).
- **Settings labels:** plain. Describe what the setting does when **on**
  (the off case is implied). Link directly to a setting rather than
  describing where it is.
- **Text fields:** label them clearly, with hint or placeholder text showing
  the format ("name@example.com"). Put errors next to the field, phrased as
  instructions ("Use only letters for your name", not "Invalid name").

## Inclusion

- Design from people's goals and perspectives. Being inoffensive isn't the
  same as being inclusive.
- **Welcoming language:**
  - consider how the tone reads (an academic tone excludes);
  - address people as **you**, not "the user";
  - keep "we" for the company;
  - define technical terms or avoid them;
  - avoid colloquialisms and idioms (some have exclusionary origins);
  - be careful with humour.
- **Approachable:** no assumed skills, and a path to learn more. Onboarding
  should be skippable.
- **Gender:** avoid unnecessary gendered references ("Subscribers can post…"
  rather than "his or her"). Use non-gendered figures. Only ask for gender
  when necessary, with inclusive options and pronouns.
- **People and settings:** show diverse people. Avoid stereotyped roles and
  showy affluence.
- **Stereotypes:** check assumptions, such as security questions that assume
  college or car ownership.
- **Disability:** every disability is a spectrum, and anyone can be
  temporarily or situationally disabled. Write people-first, and don't use a
  disability to mean something negative.
- **Languages:** internationalise (language, region, formats). Colours
  differ between cultures. SF Symbols include localised and right-to-left
  variants.

## Branding

- **Voice and tone** of the brand in all copy.
- **The accent colour, judiciously:** for primary actions and status (badges,
  the selected tab), not on every control. Better still, bring the brand into
  the content layer.
- **Custom font:** legible at every size, with Bold Text and scaling
  support. A common split is brand headlines with system body text.
- **Familiar components:** keep their size, placement and behaviour even
  when restyled.
- **Branding defers to content:** don't give screen space to logos alone.
  People know which app they're in.
- **Standard patterns:** expected placement, standard symbols, established
  navigation and modality.
- **The launch screen isn't for branding.** A welcome or onboarding screen can
  carry the brand.
- **Follow Apple's trademark rules:** no Apple trademarks in the app's name
  or images.

## Right to left

- System components flip automatically. Fine-tune the rest.
- **Text:**
  - short text (1–2 lines) aligns with the interface direction;
  - **paragraphs (3 lines or more) align with their own language**;
  - every item in a list uses the same alignment.
- **Numbers:** never reverse the digits within a number. Reverse the
  **order** of numerals that show progress or a sequence (sliders, ratings).
  Arabic may use Western or Eastern numerals, depending on the region.
- **Controls:**
  - flip progress controls and their end images;
  - flip navigation in a fixed order (back points right);
  - **don't** flip controls that point to a real direction or an on-screen area.

  Next to all-caps Latin text, set Arabic and Hebrew about 2 pt larger.
- **Images:** don't flip photos or artwork. Reverse the **order** of
  sequences that carry meaning.
- **Icons:**
  - flip icons for text, reading direction and forward or backward motion;
  - localise icons that contain text;
  - **don't flip** logos, universal marks (the checkmark) or real-world
    objects (clocks, right-handed tools);
  - consider the components of a complex icon separately (a badge or slash
    may stay put).
