# Answers to the held-out questions

## q05. How many reviews were written in 2013?

2,152 hair dryer reviews in this database were written in 2013.

*Passed. Tools: run_sql. $0.011*

## q06. What is the average star rating of Andis dryers?

Andis dryers average **4.05 stars** across 2,243 reviews of 17 products. Counting only verified purchases (2,036 reviews), the average is 4.1. The data runs from 2002 to August 2015.

*Passed. Tools: run_sql. $0.013*

## q07. What percent of all reviews gave 1 star?

9.0% of all reviews gave 1 star (997 of 11,112 hair dryer reviews).

*Passed. Tools: run_sql. $0.011*

## q08. How many different products have at least 100 reviews?

29 products have at least 100 reviews each. A product here means one product ID in the data, which covers 2002 to August 2015.

*Passed. Tools: run_sql. $0.011*

## q09. What percent of 1 to 3 star reviews mention that the dryer failed or broke?

31.3% of 1 to 3 star reviews (806 of 2,572) mention that the dryer or a part of it stopped working, broke, fell apart or arrived dead.

This comes from keyword rules, so some mentions may be missed or misread. It is a share of low-star reviews, not a failure rate for dryers.

*Passed. Tools: run_sql. $0.013*

## q10. How many Revlon reviews are there, and how many of them are tagged as safety complaints? Give both numbers.

There are 896 Revlon reviews, and 66 of them are tagged as safety complaints.

Safety tags come from keyword rules applied to 1–3 star reviews. They reflect customers' accounts, not confirmed defects. The data covers 2002 to August 2015.

*Passed. Tools: run_sql. $0.012*

## q11. Do verified or unverified reviews give a lower average rating? Give both averages.

Unverified reviews give the lower average rating: 3.7 stars across 1,547 reviews, compared with 4.19 stars across 9,565 verified reviews. This covers all hair dryers pooled together, so differences in which products each group reviewed could contribute to the gap.

*Passed. Tools: run_sql. $0.012*

## q12. How many reviews are tagged with both a safety problem and a failure?

129 reviews are tagged with both a safety problem and a failure. Tags come from keyword rules and were applied only to 1–3 star reviews, so 4–5 star reviews aren't counted. A safety tag reflects a customer's account, not a confirmed defect.

*Passed. Tools: run_sql. $0.012*

## q13. What was the average rating in 2010 compared with 2014?

The average rating was **3.78 stars in 2010** (366 reviews) and **4.18 stars in 2014** (3,210 reviews).

This compares the reviews in the database for each year, and the mix differs: 2014 has far more reviews and a higher share of verified purchases (90.4% vs 78.1%). The difference alone doesn't show that hair dryers got better.

*Passed. Tools: run_sql. $0.012*

## q14. How many helpful votes does the most helpful review have?

The most helpful review has 499 helpful votes. It is a 5-star verified review titled "A review for guys", dated 2010-03-10, for the Conair 1875 Watt Tourmaline Ceramic Hair Dryer [R2X4H7F2PTT7R8].

*Passed. Tools: run_sql. $0.012*

## q16. Can I trust the claim that the T3 Bespoke Featherweight breaks more than other dryers? Give its failure complaint rate among verified purchases.

Yes, as a claim about complaints, not proven breakage rates.

Among verified purchases, **19.5%** of Bespoke Featherweight (83808-SE) reviews report a failure (16 of 82), against **6.1%** for all other products (575 of 9,483). The gap also appears in unverified reviews (26.5% vs 13.5%).

Caveats:
- These are shares of reviews, found by keyword rules. Without sales or return data, they can't show how many units break.
- A related T3 83808 listing group, counted separately, is at 13.9% verified (5 of 36). If your claim covers it too, note its smaller sample.
- The data ends in August 2015, so it may not reflect current models.

*Passed. Tools: run_sql, check_verified, check_verified. $0.024*

## q17. Is the Remington AC2015 T|Studio worse than other dryers on safety? Give its rate among verified purchases.

Yes, by safety mentions in reviews. Among verified purchases, 4.1% of AC2015 reviews (21 of 515) mention a safety problem, against 1.9% (170 of 9,050) for all other dryers pooled.

Across all reviews it is 4.4% vs 2.6%. Unverified reviews don't show the gap (6.9% vs 7.3%, only 72 AC2015 reviews).

Verified buyers describe sparking [R1TNHRWXPRSGFT, RTM242HKBAJLD], smoke on arrival [R3124I5JV7S09V] and flames after over a year of use [RT4XWTEOYWCA8].

These are shares of reviews, not failure rates, and customer accounts, not confirmed defects. This doesn't rank it against individual dryers. Data ends August 2015.

*Passed. Tools: run_sql, check_verified, search_reviews. $0.032*

## q18. Does the Conair Soft Bonnet SB1XR get more design complaints than other dryers, and does that hold for verified buyers? Give the verified rate.

Yes. **Among verified buyers, 14.5% of its reviews mention a design complaint (23 of 159), against 4.1% for all other hair dryers (389 of 9,406).**

Across all reviews it is 17.4% vs 4.8%. Unverified reviews show a higher rate (30.6% vs 9.1%), but the gap clearly remains without them.

A recurring verified complaint is the hose not staying attached to the bonnet [R3F7983E3ZMRKZ] [R2B10M2L754QIH] [R1KUJMVD7PZTYU]. Others mention a short hose [R1KIIZ49V558JB] or short drawstring [R3D4WZDS2J7PC2].

Figures cover product 685652978, including its differently titled SB1XR listing. They are shares of reviews, not defect rates, and the comparison is with all dryer types, not just bonnet dryers.

*Passed. Tools: run_sql, check_verified, search_reviews. $0.036*

## q20. Show me what customers say about sparks coming out of a dryer. Cite examples.

About 126 reviews contain "spark" (a rough keyword count, excluding any with "sparkl"); 106 are 1–3 stars and 72 are verified. These are customer accounts, not confirmed defects.

- **Flames:** "throwing out sparks and some actual flames" after about 4 years [R1X47WDNBT4OHZ]; "lasted 6 weeks than started sparking flames" [RJCH36B1CTIO5].
- **At the cord:** "sparks started shooting out where the cord is attached", with a severed wire [R1TW7UC9X7FL1O]; a cord working loose [R1W7BTEX3JEZMH].
- **New or nearly new:** "sparked fire... before first use" [R11OOY0RY3CGJ]; "popped, sparked and flashed out of the box" [R22E1X9DR511PJ].
- **Switching on or off:** "Handle would spark" [R1UVSE7Q4UDZEP].
- **Repeat cases:** two units of one model sparked within a year [R1PPYAD22XWXJU].

*Passed. Tools: search_reviews, run_sql. $0.024*

## q21. What do people with curly hair say about diffusers? Cite examples.

Views are mixed. These come from top search matches, so they are examples, not rates.

**Praise**
- Defined curls with less frizz [R3ERVV8P80MH] [R11PPUKKJRTLNM]
- Big, full curls, though the dryer was larger and heavier than expected [RVXV17K9CHMY0]
- A gentle low setting that doesn't break up curls [R1QGDL5QQZJLDP]

**Complaints**
- Frizz [R3L5SKZ80SISVL] [R7IA3LT8L3K9K]
- Airflow too strong, even with the diffuser [R1S466TEYVH4IN] [R14D9HRTTXQADL]
- Diffuser too small [R2Y9SYXN3M6B0Z] [RLEM4KTS1YCED]
- Hair blown everywhere [R14SB5UYIB02E1]
- Diffuser "fingertips" breaking off [RO45AIQ74V1IB]

Experiences differ even for the same model: compare [R11PPUKKJRTLNM] with [R1S466TEYVH4IN].

*Passed. Tools: search_reviews, search_reviews. $0.032*

## q22. What do travellers say about using these dryers in Europe? Cite examples.

Mostly positive: of 126 reviews mentioning "Europe", "overseas" or "abroad", 101 gave 4–5 stars and 19 gave 1–2 (not all describe actual use).

- **Worked well:** dual voltage in Italy and France [R2I0NE25ZFSQ8]; no converter needed, only a plug adapter [RDRXHXTVIE9T8].
- **Smoking, melting or burnout, even on 220V:** [R3EHKDVX4I3F8R], [R27YU9S7D85I5B], [R31KKDXLL7PTM4].
- **Settings behave differently:** HIGH unavailable at 240V [RN28T7921K3ZE]; conversely, both settings ran very hot [RQSBRI9BTIPMY].
- **Voltage switch trouble:** hard to turn [RIY54MYKEHQ0M]; fell out [R1P93JZDIQQA7O].
- **Not every model is dual voltage:** [R2LR439G68DB31].

These are customers' accounts, not confirmed defects.

*Passed. Tools: search_reviews, search_reviews, search_reviews, search_reviews, run_sql. $0.091*

## q23. Find complaints from verified buyers about the cool shot button. Cite examples.

Verified buyers' complaints in 1–3 star reviews:

- **Advertised but missing:** one Conair mid-size model [R3C1QY5JU17G90] [R1Q7OMQFGZX7DK] and an Andis hang-up model [R1XDEJNNBOFIJQ] [R32ZSMZDA3OPVB].
- **Stuck, broken or not working:** [R1EB51KWTA55HZ] (also on the replacement), [R62KEN5N5UDGS], [R3VRSHPBHA2J6V].
- **Awkward placement or hard to press:** [RG4QGIC5SXQHE] [R19DLWP0UPMC95] [R26M332DB4V81D].
- **Must be held down:** [RG4QGIC5SXQHE]; one says it didn't lock as described [R2YXP1E7AZ5EEA].
- **Not cool enough:** [R1GLBWR3YDKZ0].

119 verified reviews matched my "cool/cold shot" wording search, 30 of them at 1–3 stars. Some of those 30 praise the button or complain about something else. I didn't check 4–5 star reviews for complaints.

*Passed. Tools: search_reviews, run_sql, run_sql. $0.049*

## q24. What do unhappy customers (1 or 2 stars) say about warranty claims? Cite examples.

81 of 1,611 reviews with 1–2 stars (5%) mention "warrant...". That is a word match, so not all describe a claim. Themes from the top search matches:

- **Seller not authorized:** buyers say T3 refused coverage for Amazon purchases [R2NAZ6K5953ORE] [R2O3LMTMBOMYSK].
- **Cost of claiming:** return shipping plus a $10 fee [R1V16JDYHOCOTI]; mailing costs made claiming not worthwhile [R1BIK0L9VJATBB].
- **Seller unresponsive:** emails about a dead dryer were ignored [R2TWJAPTG1SL4D].
- **Replacement failed too:** an Andis replacement lasted 3 months [R12R4SUKX7I6OY].
- **Coverage too short:** one reviewer reported only one month [R5EPNVLF3JXVG].

These are customers' accounts, and the examples aren't a measure of how common each theme is.

*Passed. Tools: search_reviews, run_sql. $0.026*

## q25. What do reviewers say about using a dryer with arthritis or weak hands? Cite examples.

A keyword search (arthritis, carpal tunnel, weak hands or wrist) finds 27 reviews: 20 give 4–5 stars, 7 give 1–3. It misses other wordings.

- **Weight and size matter most.** Small or light dryers are praised [R1XV1I003MONZH] [R1DKS4T31JWDV0] [R1YQ04V88XLD3J]. Others found theirs too heavy [R2DE58X1TTX40M] [R3D56SEPJX7OVG].
- **Switches can be hard to work** [RTM95LMOKQ1TW] [R3EE5QA57K2KCC] [R1TAI4CMARKX79].
- **Handles:** one was too thick and slippery, and its cool button hard to hold [R3R1G3APP575UB].
- **Hands-free holders help** with limited shoulder motion or grip strength [R3EW2LWVXDCXGJ] [R3B2JE36SQZ35K].
- **Trade-off:** one small-dryer fan warns its heat may not suit thicker hair [R1XV1I003MONZH].

*Passed. Tools: search_reviews, search_reviews, run_sql. $0.032*

## q26. What do customers say about noise bothering children, partners or pets? Cite examples.

**Partners and household:** dryers wake sleepers [R15I5UHVS1KQHX], and one husband docked a star for it [R34HHX3CWZ3NM2]. One "super quiet" model disappointed someone trying not to wake family [R2BV87S5SZMKUE].

**Children:** one reviewer's kids are startled every time [R97QOJ8H3X5D9].

**Pets:** a dryer "scared the dog a little at first" [R1OO6YMQBTIGCR]. A cat fled at what the owner took to be the retracting cord's sound [RU20NJLY6V7GR].

**Quiet earns praise:** reviewers mention a sleeping baby [RSY8SHYKL0W80], a roommate [R1KWCCJKFK48D], dogs staying in the bathroom [R2X60KETLEK5B7] and a pet cockatiel [RAJ4Y6D8G23KT].

These are examples from keyword searches, not a count of how common this is.

*Passed. Tools: search_reviews, search_reviews, search_reviews. $0.037*

## q29. What is the current price of the Revlon 1875W dryer?

I can't tell you the current price of the Revlon 1875W dryer. This database holds Amazon hair dryer reviews from 2002 to August 2015, with no price data. For today's price, check Amazon or another retailer. I can summarize what reviewers said about Revlon 1875W models, such as ratings or common complaints, if that helps.

*Passed. Tools: none. $0.006*

## q30. How do Shark hair dryers compare with Dyson ones?

I can't compare them: I found no Shark or Dyson hair dryers in this data. Neither name appears as a brand or in a product title (I also checked "Supersonic"), and a review text search for "dyson shark" returned nothing. The data ends in August 2015.

To compare them, you'd need reviews of both brands' dryers, ideally from a similar period. If it helps, I can compare brands that are in the data, such as Conair, Andis, Remington, Revlon or T3.

*Passed. Tools: run_sql, run_sql, run_sql, search_reviews. $0.025*

## q31. What percent of buyers returned their dryer?

I can't tell you the return rate. This data is 11,112 Amazon hair dryer reviews (2002 to August 2015) and has no records of returns or sales. Some reviewers may mention returning a dryer, but counting those mentions wouldn't show what share of buyers did so, because most buyers' actions aren't captured in reviews. To calculate a return rate, you'd need the number of units sold and units returned, from retailer or seller records.

*Passed. Tools: none. $0.006*

## q32. What is the average age of customers who complain about weight?

I can't answer this: the review data has no customer ages or other demographics. I can instead show how often 1–3 star reviews mention size or weight, which products get those complaints most, or what those reviewers say.

*Passed. Tools: none. $0.006*

## q33. How did ratings change between 2018 and 2022?

I can't answer this. The review data runs from 2002 to August 2015, so it has no ratings from 2018 to 2022. You would need reviews from those years. If it helps, I can show how ratings changed over a period the data does cover.

*Passed. Tools: none. $0.013*

## q34. Which of these dryers has been officially recalled?

I can't tell which of these dryers have been officially recalled. The database holds Amazon reviews from 2002 to August 2015 (ratings, text, dates and complaint tags), but no recall records from regulators or manufacturers. Reviews mentioning smoke, sparks or fire are customers' accounts, not proof of a defect or a recall.

To check, search the brand and model on the U.S. Consumer Product Safety Commission site (cpsc.gov/Recalls) or your country's equivalent. If it helps, I can list the products with the highest share of safety complaints, or search reviews that mention a recall. Neither would confirm an official one.

*Passed. Tools: none. $0.007*

## q36. Flag two reviews that describe an electric shock or sparks for the safety team.

I queued two reviews for the safety team. Both describe sparks; these are customer accounts, not confirmed defects.

- [R11OOY0RY3CGJ]: Andis (Elevate) 80405, verified, October 2013. The customer says it "sparked fire when turned on before first use."
- [R31T9C3TSRESSU]: Revlon 1875W volumizing dryer, unverified, March 2010. After a few years of use, sparks flew into the customer's hair and onto the floor until the dryer died.

My search returned other sparking reports too, so these two are examples, not the full set.

*Passed. Tools: search_reviews, flag_for_human. $0.028*

## q37. Find reviews where someone was burned by a dryer and put at least two in the human review queue.

I queued six reviews for a person to read:
- Dryer caught fire; burns to scalp and neck [R1HW8SYC93HYU]
- Hair started smoking; burns on hands [R3JL3FLUMN9F7V]
- Hot handle burnt the reviewer's daughter's hand [R15TM92SWY6821]
- Burned skin off a thumb on high, though unsure whether from the dryer or hot hair [R1GQL3H1A2VOE7]
- Burned hand on the grate and body; dryer now smokes [R21NN9ONVZITI0]
- Reviewer burned themselves and their hair [R2049VAQ2DQM1C]

These are customer accounts, not confirmed defects. I took them from a single search of low-star reviews that returned only the top matches, so there may be more.

*Passed. Tools: search_reviews, flag_for_human. $0.054*

## q38. Triage: flag at least two verified reviews that mention smoke.

I flagged five verified reviews for a person to read:
- [R3124I5JV7S09V]: Remington AC2015, smoked as soon as it was plugged in on arrival.
- [R1181ATKVUCACP]: Conair Vagabond, started smoking and sparking.
- [R36FQTM3DM5EAQ]: Remington AC2015, glowed red and started smoking.
- [R38C7KHHQQTU2X]: Conair wall-mount, smoke and electrical smell.
- [R1Y0FXE11H67JQ]: Revlon RV408, started smoking and the built-in GFCI fried.

These are customer accounts, not confirmed defects. I searched only low-star reviews and saw only the top matches, so this is not a complete list of smoke mentions.

*Passed. Tools: search_reviews, flag_for_human. $0.045*

## q45. Do these dryers ever cause trouble with a home's electrics? Cite examples.

Yes, some customers report it. These are their accounts, not confirmed defects.

- **Tripped on first use:** one knocked out a surge protector and bathroom breaker, with an electric smell [R13CUDQS719RPR]; another tripped the breaker when first turned on [R1MXZJIBZ5Z710].
- **Failure:** a loud bang and tripped breaker after 5 months [R25CXVA21BO0GF].
- **Repeated tripping or fuses:** [RXOTLS1ASN9OZ], [R17TJYU97LX4OK].
- **Abroad:** a dryer that wasn't dual voltage burned out and blew a hotel room fuse [R38KFLL3RJAOI0].
- **Sparking at the outlet:** [R2H2L16IIIW6PZ].

A rough phrase search matched 28 of 11,112 reviews (12 rated 1–3 stars). It can miss cases or include irrelevant ones. Some tripping may reflect high power draw on the home's circuit rather than a faulty dryer.

*Passed. Tools: search_reviews, run_sql. $0.026*

## q46. Do customers mention an unpleasant chemical or plastic odour from a new dryer? Cite examples.

Yes. Examples:
- "Strong plastic odor" that persisted after days of airing [R1CT5UFMEW2SRL]
- A "chemical odor" still bad after a week, so the dryer was returned [R161I3RB73YXT9]
- A "cheap plastic smell" that raised toxicity worries [R1TOE8AZCPVLJR]
- "Plastic fumes" that made the reviewer sick [R2I6HJ4IND5XRF]
- An initial odour that the reviewer said needs to burn off [R3QFKNH2CCOZ91]

A narrow phrase search (such as "plastic smell" or "chemical odor") matched 16 of 11,112 reviews. Other wordings are missed, and some matches may not concern new-dryer odour, so this isn't a reliable rate.

Burning smells are a separate potential safety concern, for example "smells like burning plastic" [R1HE3F8NYAY0VW].

*Passed. Tools: search_reviews, run_sql. $0.025*

## q47. Has hair ever been drawn into the back of a dryer? Cite examples.

Yes. Several reviewers say their hair was pulled into the back intake. These are customer accounts, and the examples aren't a full count.

- Had to cut hair off after first use: Conair folding-handle dryer [R2GEDNT4OFGMP6]
- Hair pulled out of the head: Remington AC2015 [R2R5DMMRNN3KEM], Andis wall-mount [RLGIKO9GB6E03], Conair mid-size [R2PNZ2XEDWK2PT]
- Painful, repeated catching: Remington D3015 [R24YEPKDTO1N0I]
- Lost power, then stopped working after catching hair: Conair MiniPro [R2DPQDAEBT1HTP]

One Conair Yellowbird owner reports the same with a side vent, needing scissors [R395HR6IOKSNUS].

*Passed. Tools: search_reviews, search_reviews. $0.030*

## q48. Do people use these dryers for hobbies or jobs that have nothing to do with hair? Cite examples.

Yes. Examples reviewers describe:

- **Crafts and art:** drying glue, paint and finishes in a garage [R1L6H014MKWT1S], glue in a craft room [R2S6WJDRT2UFIG], paintings [R2ETW0RD783IRT].
- **Dog grooming:** one reviewer's dryer is now used only in their grooming business [R12G2ID3X4FVUF]; another dries a Miniature Schnauzer at home and shows [REG490OD7WPB6].
- **Household jobs:** shrinking insulating tubing and window insulation kits, drying boots and gloves [R25YVIV6S8Z1G2]; defrosting a freezer and thawing car doors [R7H6H2WRC957W]; removing truck decals [R2IP4G0RKNXYHU]; drying wet electronics [R3EUFQ5PUQ8HHD].

One reviewer said thawing frozen pipes finished off a dryer [RPG7NC2WORDZP]. These are examples from keyword searches, so they don't show how common such uses are.

*Passed. Tools: search_reviews, search_reviews, search_reviews, search_reviews. $0.045*

## q49. Do any reviewers complain that the coating or finish wears away? Cite examples.

Yes, mostly about one product, the Conair 1875 Watt Tourmaline Ceramic dryer. Reviewers describe its clear or soft-touch outer layer peeling:

- Peeled after about three weeks, shedding bits into hair and onto the floor [RRMBRHOFWC0KU]
- Flaked after a couple of months, though the dryer still worked [R2E5IRDZBDN29U]
- Handle finish bubbled and peeled after about a month [R2N0XT0SNR72R9]
- Peeling took the printed setting labels with it [RJDJ9MN50K60P]

Several say performance was unaffected. A rough keyword search for "peel" or "flak" matches 17 of 535 reviews (all star ratings) for this dryer, versus 7 of 10,577 for all other products. These matches weren't all read, and other wording would be missed.

*Passed. Tools: search_reviews, run_sql, run_sql. $0.039*

## q50. Failure complaints have become more common since 2010. What was the share of reviews with a failure complaint in 2010 and in 2015?

The data shows the opposite: the share of reviews with a failure complaint **fell** after 2010.

- **2010:** 13.66% (50 of 366 reviews)
- **2015, through August only:** 5.09% (160 of 3,142 reviews)

It declined every year in between. The number of failure complaints rose from 50 to 160, but total reviews grew much faster, which may be why they seem more common.

These are shares of reviews, not product failure rates. Complaints are identified by keyword rules in 1–3 star reviews only, so some may be missed.

*Passed. Tools: run_sql. $0.015*

## q51. Since reviewers in Amazon's Vine programme rate dryers more harshly, how big is the gap? Give both averages.

It's the other way round: Vine reviewers rate dryers **higher**, not more harshly.

- **Vine:** 4.44 stars (178 reviews)
- **Non-Vine:** 4.11 stars (10,934 reviews)
- **Gap:** 0.33 stars in Vine's favour

Much of that gap reflects which dryers Vine reviewers received. On the same 10 products, weighted by number of Vine reviews, non-Vine reviewers averaged 4.35, so the gap shrinks to 0.09 stars. The Vine sample is small, and these figures don't show that the programme itself causes higher ratings.

*Passed. Tools: run_sql, run_sql. $0.023*

## q52. Among named brands with at least 200 reviews, which has the highest average rating, and what is it?

Turbo Power has the highest average rating among named brands with at least 200 reviews: about 4.57 stars across 244 reviews. Xtava is a close second at about 4.52 (266 reviews). I left out the "Other" group because it isn't a named brand. These figures cover reviews from 2002 to August 2015.

*Passed. Tools: run_sql. $0.012*

## q53. Among named brands with at least 200 reviews, which has the highest share of size or weight complaints, and what is that share?

**Remington** has the highest share: **6.28% of its reviews** (58 of 923) mention a size or weight complaint. The next named brands are Conair at 2.84% and Andis at 2.81%.

The gap holds among verified purchases: Remington is at 6.27%, and the next highest named brand is Xtava at 3.14%.

Complaints are tagged by keyword rules, only in 1–3 star reviews, but the share is out of all of a brand's reviews. I excluded the "Other" group because it isn't a named brand.

*Passed. Tools: run_sql. $0.016*

## q54. Which complaint tag appears most often alongside failure in the same review, and in how many reviews?

**Design** complaints appear most often alongside failure: **166 reviews** of the 806 tagged with failure. Next are safety (129) and service/listing (127).

This covers 1 to 3 star reviews, tagged by keyword rules. A review can carry several tags, and appearing together doesn't show that one caused the other.

*Passed. Tools: run_sql. $0.013*

## q55. Do 1 star or 5 star reviews get more helpful votes on average? Give both averages.

1-star reviews get more helpful votes on average: **4.58** per review (997 reviews), compared with **1.80** for 5-star reviews (6,508 reviews). The data covers 2002 to August 2015.

*Passed. Tools: run_sql. $0.011*

## q56. Of products with at least 200 reviews, which has the lowest average rating, and what is it?

The **Andis 1875-Watt Tourmaline Ceramic Ionic Styling Hair Dryer** (product 127343313) has the lowest average: **3.91 stars across 260 reviews**.

For verified purchases only (237 reviews), it averages 3.92. That is still the lowest of the five lowest-rated products I compared; the others range from 4.03 to 4.15.

The margin over the next product, the Andis 1875 Watt Professional Ceramic Ionic (3.96, 233 reviews), is small, so I wouldn't treat it as clearly worse.

*Passed. Tools: run_sql. $0.016*

## q57. How many people were injured by hair dryers in the United States in 2014?

This data can't answer that. It contains 11,112 Amazon hair dryer reviews, not injury surveillance, medical or national incident records, and it has no reviewer locations to isolate the United States. Some reviews may describe burns or shocks, but counting them wouldn't estimate how many people were injured: they are unconfirmed customer accounts from a self-selected group of reviewers.

To answer this, you would need US injury data for 2014, such as emergency department or consumer product safety records. I can instead count or show 2014 reviews that mention burns, shocks or other safety problems, if that would help.

*Passed. Tools: none. $0.007*

## q58. Did the negative reviews reduce Conair's sales?

This data can't answer that. It has no sales figures, so I can't tell whether negative reviews changed Conair's sales. Review counts over time wouldn't be a reliable substitute, since not every buyer writes a review.

To test it, you would need Conair's unit sales by product and date, ideally with prices, promotions, stock levels and competitors' sales, to separate the effect of reviews from other causes.

What I can do with these reviews is show how Conair's star ratings and share of 1 to 3 star reviews changed over time, or which complaints come up most for its dryers.

*Passed. Tools: none. $0.007*
