# Site Plan: Leonzon SeedGrower (prototype)

The agreed pages, flow and content for the prototype. The visual design will be planned separately. Terms used here are defined in [GLOSSARY.md](./GLOSSARY.md). Every made-up item is listed in [CONTENT-REVIEW.md](./CONTENT-REVIEW.md) for the client to check.

## Design canvas

The visual design lives on the Doop canvas **"Leonzon SeedGrower - Website"**, Doop ID **`OLMxzL1ABi`**. Design new pages and changes there.

## Main goal

Turn visits into **Enquiries**, mostly by phone call or text. The site never takes orders or payments.

## Menu

**Home · Seed Varieties · About · FAQ · Contact**

- The header shows a **Call** button on every page.
- On phones, a bar fixed to the bottom of the screen shows **Call** (`tel:`) and **Text** (`sms:`) on every page.
- Email and social media links are left out until the client provides them. No "coming soon" placeholders.

## Pages

### Home
1. **Hero:** "Quality rice seeds for Nueva Ecija farmers", with Call and View varieties buttons
2. **Featured varieties:** 222, Super-222, 216, 402, plus "See all 9"
3. **Why choose us:** 3–4 points (certified seed, local to Sto. Domingo, support after the sale)
4. **How to enquire:** pick a variety, call or text, then arrange pickup or delivery
5. **FAQ preview:** 3 questions, linking to the FAQ page
6. **Contact strip:** address, phone, Call and Text

### Seed Varieties (`/varieties`)
- Subtitle includes *Binhi*
- One card per Variety, in a single list with no grouping (name, type, maturity, best season), each linking to its variety page
- A comparison table of all varieties: maturity, yield, season, type
- No filters, prices or stock status

### Variety page (`/varieties/<slug>`), one for each of the 9 varieties
Varieties: 534, 222, Dx, Il29, Super-222, 604, 600, 402, 216

1. Details table: display name, official name, type, days to maturity, average yield, best season, seed class, bag sizes, key traits, short description. Unknown values are marked *to be confirmed*.
2. Enquiry block: "Ask about <Variety> this season", with
   - Call
   - Text, which opens the messaging app with this text written in: "Hi Leonzon SeedGrower, I'd like to ask about variety <Variety>."
   - A link to the enquiry form at `/contact?variety=<slug>`
   - "Ask about availability this season" (no price, no stock status)
3. Other varieties: 3 cards
4. Back link to Seed Varieties

### About
1. Our story (sample text)
2. Our mission (the client's own words from the brief)
3. What we do: grow, certify, sell, support
4. Our commitment to farmers (the client's own words from the brief)
5. Visit us: address, short map, Call

### FAQ
1. Are your seeds certified?
2. Which variety is best for my farm or season?
3. What bag sizes do you sell?
4. How much do your seeds cost? (prices change by season, call or text)
5. Do you deliver, or do I pick up in Mabini?
6. Do you sell in bulk to seed distributors?
7. When should I order for the wet or dry season?
8. How do I pay?

### Contact (`/contact`)
- Phone 0907 090 5231 (Call and Text), address, business hours (sample), map of Mabini, Sto. Domingo at barangay level
- **Enquiry form:**
  - Name (required)
  - Mobile number (required)
  - Town / barangay
  - I am a: Farmer / Seed distributor / Other
  - Varieties interested in (more than one allowed, pre-filled from `?variety=`)
  - Approximate quantity in bags
  - Season: Wet / Dry / Not sure
  - Message
- **After submitting** (the prototype sends nothing), the form is replaced by:
  "Salamat! We've received your enquiry about <varieties>. We'll call or text you at <mobile> within one working day. Need an answer now? Call 0907 090 5231." It is followed by a Call button and a link to Seed Varieties.

### Page not found
A short message with links to Seed Varieties and Call.

### Footer (every page)
Address, phone, business hours, menu links, © Leonzon SeedGrower.

## Rules that apply everywhere
- **Price on request:** the site shows no prices.
- **No stock status.** Every variety says "Ask about availability this season".
- **Language:** English, with a few Tagalog words: *Tumawag* (Call), *Mag-text* (Text), *Magtanong* (Enquire), *Salamat!* (Thank you), *Binhi* (Seed).
- **Positioning:** the business is presented as an **Accredited seed grower** (to be confirmed).
- **The Catalogue contains only rice seed Varieties.** Milled rice could be added later as a separate category.
- Seed distributors use the same enquiry form as farmers and get no separate page.

## Out of scope for this plan
Visual design, tech stack, hosting, analytics, connecting the form to a real destination (no email address yet), and translating the whole site.
