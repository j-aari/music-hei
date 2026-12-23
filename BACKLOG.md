# Backlog and decisions

Things that were deliberately deferred or scoped down, and why, so the reasoning does not have to be reconstructed later.

## Switzerland and the United Kingdom shown before they hold an ECHE

Added 12 November 2026 on request: Swiss and UK music institutions are shown as a separate group, marked "From 2027", even though the page is otherwise limited to ECHE holders (ZHdK in Zürich was noticed missing).

**Why:** both countries associate to Erasmus+ on 1 January 2027, and readers look for these institutions now. Keeping them in their own group, outside the counts, keeps the ECHE list itself clean.

**How to apply:** the list is in `data/associating.json` (AEC member HEIs plus Leeds Conservatoire; Lucerne Festival Academy and London Performing Academy of Music left out as not HEIs; Kalaidos Musikhochschule and university music departments that are not AEC members are not included). After each ECHE list update, check whether any of them now has an ECHE; move those into the main list (annotation) and delete them from `associating.json`. When all have moved, the group disappears from the page by itself.

## Strategy documents: selected countries only, not all 186 institutions

Strategy/internationalisation-strategy/annual-report links (`data/strategies.json`) are collected for a chosen subset of countries (starting with the pilot 10, then Italy, then Germany), not for all 186 institutions.

**Why:** the publication rate is low even when searching primarily for the Erasmus Policy Statement, which is a mandatory ECHE annex and therefore exists for every institution in principle. In Italy (73 institutions), only 30% had a publicly linkable document; a further 34% could be shown to exist (referenced on the institution's own site) without a working link, and 36% surfaced nothing at all. Germany (26 institutions) showed a similar pattern (23% published, 23% mentioned without a link, 54% not found).

At this hit rate, extending the search to all 186 institutions would mostly measure which institutions keep a tidy, well-indexed website rather than which institutions have a strategy. The `not_found` category is dominated by generic Erasmus/mobility administration pages with no EPS-specific document or mention (the same pattern in both countries checked so far) — i.e. absence of evidence, not evidence of absence.

**How to apply:** keep strategy data scoped to countries picked one at a time by explicit request, each with its own status distribution reported before moving on. If coverage is ever extended further, say so explicitly on the page (the coverage line already does this: "Strategy data covers N of 186 institutions") rather than implying full coverage.

## Removed: "Institutions relative to population" section

The section showing institution counts per country relative to population (absolute and per million inhabitants) was removed from the page (`site/index.html`, `site/js/app.js`, `site/css/style.css`).

**Why:** the per-million-inhabitants ratio didn't answer any question a reader of this page actually has, and it was misleading because it treats very different kinds of institutions as equivalent. It made Finland's single, large university-of-the-arts music unit look sparse next to Italy's many small, separate conservatoires, when the difference is how music education is organised in each country, not how much of it there is.

**How to apply:** `data/population.json` and `scripts/fetch_population.py` are kept in the repository (not deleted) because population data may be useful later for a different, better-justified ratio — for example Erasmus+ mobility funding per capita. Don't re-add an institutions-per-population display without a specific question it answers.

## Removed: "Areas far from a music institution" section

The coverage section (map of areas with no institution within 300 km, plus a per-country table) was removed from the page (`site/index.html`, `site/js/app.js`, `site/css/style.css`).

**Why:** the feature was judged unnecessary for the page.

**How to apply:** `scripts/build_coverage.py`, `data/coverage.json` and `data/reference/` are kept in the repository and `scripts/update.py` still regenerates the data, so the section can be restored from git history if needed. Don't re-add it without a specific question it answers.

## Erasmus+ mobility profile: classes, not counts; 2014–2022

The panel shows mobility types and a four-class scale per institution (`data/mobility.json`), not exact counts or ratios.

**Why:** the question is what mobility each institution offers and roughly how much, not a comparison per capita or per student. The data has no institution identifiers, so institutions are matched by name, and organisation names are missing from part of the rows; exact counts would look more precise than they are. Class limits come from the data (quartiles among the institutions on the page; thirds for traineeships, where quartile limits overlap), not from chosen round numbers. Short-term student mobility is kept in `mobility.json` but hidden on the page: 150 of 186 institutions have none in the data (2021–2022 only), so the row would be mostly empty. Show it again once more years are complete. 2023–2024 exist in the source but are incomplete until the projects close.

**How to apply:** when extending the years, move `LAST_YEAR` in `scripts/build_mobility.py` only once the year is at least two to three years old, and re-run `find_mobility_names.py` to catch new name forms. Keep "Not in data" distinct from "not offered". Four institutions could not be found (Friedrich Gulda School of Music, Evangelische Hochschule für Kirchenmusik Halle, IESM Aix-en-Provence, Conservatorio Tchaikovsky Nocera Terinese).

## International office contact per institution

The details panel shows, after the address, the general e-mail address of the institution's international office, or a link to the office's contact page when no general address is published (`data/contacts.json`).

**Why:** the ECHE list has no contact details (only name, address, website and codes), and a visitor looking for a partner usually needs exactly this.

**How to apply:** only general office addresses (for example international@…, erasmus@…), never the names or e-mail addresses of individual people, so the data stays current when staff change and no personal data is published. Every address has the page it was found on (`source`) and the date it was checked. Suggestions come from `scripts/find_contacts.py`; every entry was checked against its source page. In September 2026: 134 addresses, 25 contact pages, 27 institutions with neither (their sites publish only personal addresses, block automated access or were unreachable); the panel says "No general address found on the website" for those. Re-check about once a year, and fill the gaps one country at a time.

## Networks: AEC and EUA checked, IASJ and ELIA not yet

The details panel lists the networks an institution belongs to, discipline networks first and umbrella organisations second (`data/networks.json`), with a coverage line naming the networks whose member lists have been checked and those that have not.

**Why:** an empty list must not read as "not a member of any network". Only the AEC (European Association of Conservatoires) and the EUA (European University Association) have been checked (September 2026): 151 of 186 institutions are AEC members, 6 are EUA members. The AEC list on its website is paginated inconsistently (some members repeat, others are skipped), so it was completed with the site's keyword search by city; the result, 311 members, matches the site. ELIA's site blocks automated access and IASJ has no public member list at a stable address.

**How to apply:** add a network by setting `mapped: true` only after its whole member list has been matched; until then keep it in `networks` with `mapped: false` so the coverage line names it. Match by website address where the list has one (EUA), otherwise by name and city, and check by hand: several institutions are listed under English or older names (for example the KMH as "Royal College of Music in Stockholm", PESMD Bordeaux as "RésoNAnces").

The Networks filter has "AEC member", "Not an AEC member" and "EUA member". "Not an AEC member" (35 of 186) is the more interesting group, and it is a real value only because the whole AEC list has been checked; a network may get a "not a member" option only once it is fully mapped.

### Next: IASJ (to be mapped)

Map the International Association of Schools of Jazz next: jazz schools and departments, which ties in with a colleague's wish to see pop and jazz institutions. Find a stable, complete member list first; match by name and city as with the AEC, then set `mapped: true`.

### Waiting: ELIA

ELIA (European League of Institutes of the Arts) stays `mapped: false`: its website blocks automated access (HTTP 403), so the member list cannot be retrieved reliably. Revisit if ELIA publishes a list that can be downloaded, or if checking by hand country by country is worth it.

## Level 3: music units of general universities (in progress)

A systematic gap, not single cases: where the ECHE is held by a parent university, the name search cannot find the music unit (Malmö, Göteborg, all of Serbia). Found through the AEC member list, which names many units under their own name, and checked against the ECHE list country by country.

**Done (29 September 2026):** Sweden (Malmö/Lund, Göteborg, Ingesund/Karlstad, Piteå/Luleå, Örebro), Norway (Agder, NTNU, Bergen/Grieg Academy, Stavanger, Tromsø, USN Rauland, NLA, Kristiania), Serbia (Novi Sad, Niš, Kragujevac; the Faculty of Music in Belgrade is level 2 because its parent is the University of Arts). Denmark had no gap: Det Jyske Musikkonservatorium and Syddansk Musikkonservatorium hold an ECHE themselves and were already on the page at level 1. Uppsala University was not added: it offers musicology but has no music school (checked 29 September 2026).

**How to apply:** next regions are the rest of the former Yugoslavia and then the countries in `TIER3_COUNTRIES` order of gap size; add each country to `TIER3_COUNTRIES` in `scripts/build_site.py` only once it has been gone through, because the scope text names them. For a unit: `tier: 3`, `institution_type: general_university_music_unit`, `unit_name`, `unit_city`, `unit_website`, and `display_name` for the parent's correct spelling; geocode the unit's city, not the parent's address. Mobility data is not shown for units (it covers the whole university), international-office contacts have not been collected for them yet, and EUA membership belongs to the parent and is not shown.

### Found on the way: level 1 and 2 institutions missing from the page

The AEC list also shows institutions that hold an ECHE under their own name but were missed by the name search, so they are level 1 or 2, not level 3. Examples: Joseph Haydn Privathochschule (A EISENST05), Robert Schumann Hochschule Düsseldorf (D DUSSELD06), Popakademie Baden-Württemberg (D MANNHEI09), ARTS² Mons (B MONS24), IMEP Namur (B NAMUR13), Orpheus Instituut (B GENT40), Siena Jazz (I SIENA05), the Pôles supérieurs in Paris–Boulogne-Billancourt (F PARIS365) and Aubervilliers–La Courneuve (F BOBIGNY05), Cefedem Normandie (F ROUEN44), George Enescu Iași (RO IASI01, arts university), ArtEZ (NL ENSCHED04, arts university). Go through the unmatched AEC members in `data/raw/networks/aec_members.json` and classify these in `annotations.json`; also check why the name search missed them.

## Taxonomy version 2

`data/disciplines.json` gained popular-music (pop/rock), music-production and music-therapy (colleague's feedback: popular music is one of the most common fields in Europe). World music and historical performance are aliases of global-music and early-music, not separate identifiers; there were no duplicate identifiers to merge. KMH's "Performance – Music Production" moved from music-technology to music-production in `programmes.json`.

### AEC member list gone through (29 September 2026)

All 311 AEC members were classified; 166 were already on the page. Of the other 145: 38 music units inside an ECHE holder were added at level 3 (Belgium 1, Bosnia and Herzegovina 2, Bulgaria 1, Croatia 2, Cyprus 1, Estonia 1, Finland 7, Germany 3, Greece 1, Hungary 1, Ireland 2, Lithuania 2, Luxembourg 1, Montenegro 1, Netherlands 4, Portugal 4, Slovenia 1, Turkey 3); 18 hold an ECHE themselves and are missing from the page (level 1 or 2, listed above plus Le Pont Supérieur F NANTES72, HEAR F STRASBO51, Centre des Musiques Didier Lockwood F MELUN07, CEFEDEM Auvergne-Rhône-Alpes F LYON128, Escuela Superior de Música Reina Sofía via Fundación Albéniz E SANTAND38, Katarina Gurska E MADRID252); 18 are not ECHE holders (non-degree conservatoires, festivals and centres, a national agency, a US college campus); 70 are outside the programme (United Kingdom and Switzerland until 2027, Ukraine, Moldova and countries outside Europe); 1 was a duplicate AEC entry (Hochschule für Musik Saar). Level 3 now has 54 units. The scope text says that outside Norway, Serbia and Sweden only AEC members are included.

### Missing ECHE holders added; why the name search missed them (29 September 2026)

15 of the 18 were added: 11 at level 1 (Joseph Haydn Privathochschule, Orpheus Instituut, IMEP, PSPBB, Pôle Sup'93, Le Pont Supérieur, Robert Schumann Hochschule, Popakademie, Siena Jazz, Escuela Superior de Música Reina Sofía via Fundación Albéniz, Centro Superior Katarina Gurska) and 4 at level 2 (ARTS² Mons, HEAR, ArtEZ, George Enescu Iași). Centre des Musiques Didier Lockwood and both Cefedems stay excluded: they do not award a higher education degree in music, and AEC membership does not change that; `excluded.json` now says they are AEC members.

Why the name search missed them: 8 have no music word in the legal name (a composer, a person or a foundation: Haydn, Schumann, Katarina Gurska, Fundación Albéniz, Orpheus; an acronym or brand: IMEP, ARTS2, ArtEZ). These cannot be caught by a general rule; the AEC list is the safety net. 7 were fixable and the rules now catch them: `find_candidates.py` gained weak patterns for "jazz", "Popakademie / pop academy" and the French "pôle supérieur", and `find_arts_umbrella.py` now recognises "Universitatea Națională de Arte" and "Haute école des arts". The rerun added exactly those five candidates and no false ones.

International-office contacts were collected for the original 186 institutions only; `contacts.json` lists them in `meta.searched`, and the panel says "Not collected yet" for the others instead of "No general address found".


## Study programmes: field-level collection for all institutions (done 9 October 2026)

`data/programmes.json` started as a 10-institution pilot with every programme named. From 8 October 2026 it is extended to all institutions, batch by batch in `site.json` order, at **field level**: one row per discipline and level, with the programme name and page that show it. The details panel lists the fields in a collapsible "What can be studied here" list, and the sidebar has a "Field of study" filter (a colleague's question: where can you study popular music?).

**Why field level:** the filter only needs to know which fields an institution offers and at which level. Naming every programme (as in the pilot) took two to three times longer per institution and adds little for the reader, who follows the link to the institution's own page anyway.

**How to apply:** follow `scripts/programmes/README.md`. Uncollected institutions have no value in the filter, so they drop out when a field is selected; the coverage line under the filter says how many are in. Batch 1 (Austria and Belgium, 18 institutions) is in `data/programmes_batches/01.json`. All 256 institutions were collected in 16 batches (8–9 October 2026); partial records are listed in the README. Next: re-check the partial ones, and refresh the whole set yearly, since Italian course lists change between academic years.

## Theatre and visual arts added to the page (19 December 2026)

The page had been a music page in every respect, but 24 of its institutions are arts universities that teach other fields under the same Erasmus Charter. Extending the page to theatre and visual arts was therefore mostly a matter of recording what those institutions already are.

**What was decided.** A unit in another field gets a row of its own, keyed `ERASMUSCODE#field`, sharing the holder's address, website, contacts and strategy documents and carrying its own name and source link. The alternative — one row per institution with a list of fields — was rejected because it breaks the type filter and the map marker, both of which describe a single unit. The field is a top-level selector, not one filter among others, because mixing 256 music institutions with 18 theatre units in one list makes both harder to read.

**What was done.** 24 arts universities gone through against their own faculty descriptions; 18 theatre units and 19 visual arts units recorded, each with a source URL and `verified: false`; 43 institutions' other fields recorded in `other_fields` without being shown.

**Known gaps, in order of size.**

1. The theatre and visual arts lists only contain arts universities already on the music list. Institutions that teach only theatre or only visual arts, and units inside general universities, are missing entirely. Closing this means repeating for each field the work done for music: a name search over the whole ECHE list, plus a membership list to check against — ELIA for the arts, and for theatre probably E:UTSA. ELIA blocks scraping, which is why it is still unchecked.
2. Dance, design, film, architecture, circus and crafts are recorded in `other_fields` but not shown. Dance (13) and design (12) are the two that would be worth a view of their own first.
3. Nothing below institution level transfers to the other fields: the Erasmus+ mobility data is filtered to the field of music, the study programmes come from a music taxonomy (`disciplines.json`), and AEC and IASJ are music networks. The page hides all of these for theatre and visual arts units rather than showing a music figure under a theatre heading. Strategy documents, EUA membership and contacts are institution-level and do transfer.
4. No institution has confirmed its entry. `verified: false` on every unit says so, and the page's scope text says the source is the institution's own description of its faculties.

**Caveats recorded in the annotations.** Ankara (the faculty name may cover stage arts, but theatre could not be confirmed from the source), Istanbul (the stage arts department covers ballet; a separate theatre programme could not be confirmed), Amsterdam (Breitner Academie is art teacher education, not a free fine arts academy).

## Dance and design added (19 December 2026)

The field model built for theatre and visual arts was meant to make adding a field cheap, and it did: `FIELD_LABELS` in `build_site.py` grew by two entries and the page's JavaScript did not change at all, because the selector, the type labels, the titles and the scope texts are all generated from the data.

**What was done.** The 25 dance and design records sitting in `other_fields` were promoted to `additional_units`: 13 dance, 12 design. Unit names were researched from the institutions' own pages and set where a distinct named unit exists (KHiO's avdeling Dans and avdeling Design, Codarts' Rotterdam Dance Academy, ArtEZ Academy of Theatre & Dance, ArtEZ Academy of Art & Design, Folkwang's Fachbereich Gestaltung, UdK Berlin's Fakultät Gestaltung, KABK in The Hague); 13 of the 25 are `null`, meaning the source establishes the field but not a separately named unit, and the row shows the institution's name. One error was found and fixed on the way: the ArtEZ theatre unit had been recorded as "ArtEZ Academy of Theatre", but the academy's own name is "ArtEZ Academy of Theatre & Dance".

**A caveat that got stronger, and was reworded.** For theatre and visual arts the scope text said the coverage was "not yet complete". For design that is too mild: Europe has hundreds of design schools and this page shows twelve, all of them conservatoire-adjacent. The scope text for every non-music field now opens by saying what the list is not — "13 dance units are listed, and this is not a list of Europe's dance schools" — before explaining why. Whether a design view this thin is worth having at all is a judgement the page should let the reader make, not hide.

**Still in `other_fields`:** film (7), architecture (4), circus (2), applied arts, art education, crafts, heritage, media (1 each). Film is the only one with enough records to be worth a view, and it would have the same weakness.

**Not done:** ELIA (arts) and Cumulus (design) membership lists, which are the way to find the institutions this method cannot reach. ELIA blocks scraping.

## The other fields searched directly from the ECHE list (23 December 2026)

Theatre and visual arts had been a by-product of the music list, and the counts showed it: 18 and 19, against a Europe that plainly has more. Searching the ECHE list itself by institution name settled the question.

**Result.** 144 institutions added that are on nobody's music list: theatre 25 → 42, dance 19 → 23, visual arts 19 → 79, design 12 → 80. They are not scattered; they are whole national networks, exactly like the conservatoire networks that make up the music list — 27 Accademie di Belle Arti (AFAM), the Spanish ESAD and EASD systems, the French écoles supérieures d'art et de design and écoles des beaux-arts, the German Akademien der Bildenden Künste, 6 Akademia Sztuk Pięknych.

**A gap in the earlier work, found and closed.** 13 institutions were already on the page as music institutions while their own official ECHE name named a second field — Hochschule für Musik und Theater in Hamburg, München, Leipzig, Rostock and Hannover, Hochschule für Musik und Tanz Köln, CNSMD Paris and Lyon, Estonian Academy of Music and Theatre, Lietuvos muzikos ir teatro akademija, and three more. The December work had gone through the 24 multidisciplinary arts universities but not the tier-1 music institutions. The Commission's own legal name was the source.

**Method and its limit.** The name search returns a floor, not a survey. Calibrated against music — 127 name matches against 256 institutions actually on the page — it reaches roughly half a field, and music is the field *least* often found inside a general university, so for visual arts and design the share is worse. 1 182 ECHE holders have "university" in the name; a Faculty of Fine Arts inside one is invisible to this method. The scope text in each view now says this instead of the earlier wording, which claimed the lists were units of music institutions and is no longer true.

**Classification.** Same rule as music: ECHE holdership settles that the institution is a recognised HEI, so the only question is whether it belongs to the field, and the tier follows the nature of the parent organisation. 140 came out tier 1, 1 tier 2 (Kunstuniversität Linz), 3 tier 3 (HTWG Konstanz, Hochschule Reutlingen, IADT Dún Laoghaire). Three name matches were rejected as not being institutions of the field: a lycée hôtelier in Meaux, an ITS Academy in Puglia, a school of linguistic mediation in Matera. New records use a generalised `institution_type` (`independent_hei`, `arts_university_unit`, `general_university_unit`), since `field` now carries the discipline; the music records keep theirs.

**Two things left undone at first, both now closed (23 December 2026).**

1. **Geocoding.** Every institution on the page now has a map position. The last one missing, Escuela Superior Internacional de Diseño de Murcia (E MURCIA78), failed because the source gives its city as "Espinardo-Murcia"; it uses the position of Espinardo, at city precision.
2. **Diacritics.** 42 names that lacked special characters, in all fields, got a `display_name` (for example `Hochschule für Musik Karlsruhe`). `scripts/report_diacritics.py` still lists names that are plain ASCII, but those left are mostly correct as they are.

**Open: a possible duplicate.** E MURCIA77 (International Design High School) and E MURCIA78 (Escuela Superior Internacional de Diseño de Murcia) have separate Erasmus codes but the same street address and website, so they may be one school counted twice in the design view. Both are kept until this has been checked.
