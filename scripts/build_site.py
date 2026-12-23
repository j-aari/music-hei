"""Vaihe 5: generoi data/site.json yhdistämällä upstream.json, annotations.json ja geo.json.

Mukaan vain annotoidut laitokset (aktiiviset annotaatiot); orphaned-osio ohitetaan.
Taiteenala (field) on yksikön ominaisuus, ei ECHE-haltijan: yksi haltija voi tuottaa useita rivejä,
yksi per ala (annotaation additional_units). Musiikkirivi säilyttää laitoksen oman id:n, jotta
musiikkinäkymä ja jaetut linkit eivät muutu; muiden alojen rivit saavat id:n muodossa "<key>#<field>".
Generoitu tiedosto, ylikirjoitetaan joka kerta. Sivu lataa vain tämän.

Nimi: _verified-nimi jos saatavilla, muuten upstreamin nimi; pelkät versaalit (tai pienet) siistitään
luettavaan muotoon. Annotaation valinnainen kenttä display_name ohittaa tämän (esim. kun diakriitit
puuttuvat upstreamista: "Universitat" -> "Universität"). Verkko-osoitteet normalisoidaan
(https:// lisätään jos puuttuu); puuttuva osoite jää tyhjäksi (null), osoitteita ei arvata.
Annotaation valinnainen kenttä website_override korvaa upstreamin webpage-kentän, kun se on
todistettavasti väärä (esim. väärä TLD tai hyödytön yleisosoite); käytä säästeliäästi ja perustele notes-kentässä.
"""

import json
import sys
from collections import Counter, defaultdict
from datetime import date

from common import (ASSOCIATING, CITY_NAMES, CONTACTS, DISCIPLINES, GEO, NETWORKS, PROGRAMMES, SITE, SITE_PUBLIC, STRATEGIES, UPSTREAM, UPSTREAM_META, load_annotations, load_upstream, nice_case, normalize_url,
                    publish, today)

# Sivun tekstit ovat englanniksi; laitosten nimet säilyvät alkuperäiskielellä.
TIER_LABELS = {
    1: "Independent music institution",
    2: "Music unit of an arts university",
    3: "Music unit of a general university",
}
# Taiteenalat, jotka sivulla näytetään. Ala on yksikön ominaisuus; "other_fields" (tanssi, muotoilu,
# elokuva...) on kirjattu annotaatioihin mutta ei vielä näytetä.
# Järjestys ratkaisee alavalitsimen napit: musiikki ensin, sitten esittävät taiteet ja visuaaliset alat
FIELD_LABELS = {
    "music": "Music",
    "theatre": "Theatre",
    "dance": "Dance",
    "visual-arts": "Visual arts",
    "design": "Design",
}
DEFAULT_FIELD = "music"
FIELD_WORD = {"music": "music", "theatre": "theatre", "dance": "dance",
              "visual-arts": "visual arts", "design": "design"}
# Otsikossa isot alkukirjaimet, leipätekstissä pienet: "European Visual Arts Institutions" / "which visual arts institutions"
FIELD_TITLE_WORD = {"music": "Music", "theatre": "Theatre", "dance": "Dance",
                    "visual-arts": "Visual Arts", "design": "Design"}
# Sivun otsikko ja ingressi vaihtuvat alan mukaan: valittu ala on sivun tila, ei yksi suodatin muiden joukossa.
FIELD_TITLES = {f: f"European {w} Institutions with an Erasmus Charter" for f, w in FIELD_TITLE_WORD.items()}
FIELD_LEDES = {
    f: f"Which {w} institutions in Europe hold an Erasmus Charter for Higher Education, and where are they?"
    for f, w in FIELD_WORD.items()
}
# Monialaiset: laitokset, joilla on yksikkö useammalla kuin yhdellä sivun alalla. Oma näkymänsä, ei ala.
MULTI = {
    "id": "multi",
    "label": "Multidisciplinary",
    "title": "European Arts Universities Teaching More Than One Field",
    "lede": "Which institutions teach more than one of these fields side by side under the same Erasmus Charter?",
}
# Taso 3: kaikki AEC:n jäsenluettelon yksiköt on käyty läpi; nämä maat lisäksi kokonaan (rajausteksti kertoo tämän)
TIER3_COUNTRIES = ["Norway", "Serbia", "Sweden"]
# Partneritiedot eivät ole virallista tietoa: lähde ja vastuulauseke näytetään sivulla
PARTNER_SOURCE_NAME = "the exchange-destination list published by the University of the Arts Helsinki"
PARTNER_SOURCE = f"Partner information is taken from {PARTNER_SOURCE_NAME}."
DISCLAIMER = ("This page is an informal compilation of public data and is not an official publication of the "
              "European Commission or of any of the institutions listed.")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def scope_text(fetched, all_items):
    """Aikasidonnainen rajausteksti (BRIEF.md): määrät lasketaan sivun datasta (ei käsin), hakupäivä, tasot,
    tason 3 kattavuus (AEC-jäsenet + TIER3_COUNTRIES kokonaan), Britannia ja Sveitsi.

    Koskee musiikkinäkymää, joten laskennassa ovat vain musiikkirivit."""
    d = date.fromisoformat(fetched)
    items = [i for i in all_items if i["field"] == "music"]
    counts = Counter(i["tier"] for i in items)
    countries = len({i["country_code"] for i in items})
    full = f"{', '.join(TIER3_COUNTRIES[:-1])} and {TIER3_COUNTRIES[-1]}"
    return (
        f"The list has {len(items)} institutions in {countries} countries. Included are holders of the Erasmus Charter "
        "for Higher Education (ECHE) where music is an independent degree-awarding institution "
        f"({counts[1]}) or the music unit of an arts university ({counts[2]}), and music units of general universities "
        f"and universities of applied sciences whose parent holds the ECHE ({counts[3]}). "
        "For these units the coverage is based on the member list of the AEC (European Association of Conservatoires); "
        f"{full} have also been gone through in full, so elsewhere units that are not AEC members may still be missing. "
        f"Data retrieved {d.day} {MONTHS[d.month - 1]} {d.year} from the European Commission's ECHE list. "
        "Music institutions in the United Kingdom and Switzerland, which associate with Erasmus+ on 1 January 2027, "
        "are listed separately and marked “From 2027” until they have been awarded an ECHE."
    )


def scope_text_2027(n):
    """Erillisryhmän (Sveitsi ja Britannia, ei vielä ECHE:a) rajausteksti."""
    return (
        f"Shown separately, marked “From 2027”: {n} music institutions in Switzerland and the United Kingdom, which "
        "associate with Erasmus+ on 1 January 2027 and do not hold an ECHE yet. They are the higher education institutions "
        "among the AEC members in the two countries, plus Leeds Conservatoire. They are not included in the counts above "
        "and will move into the main list once they have been awarded an ECHE."
    )


def tier_labels_for(field):
    """Tasojen nimet alakohtaisina: ilman tätä teatteriyksikkö lukisi "Music unit of an arts university"."""
    if field == DEFAULT_FIELD:
        return {str(k): v for k, v in TIER_LABELS.items()}
    w, label = FIELD_WORD[field], FIELD_LABELS[field]
    return {"1": f"Independent {w} institution",
            "2": f"{label} unit of an arts university",
            "3": f"{label} unit of a general university"}


def multi_scope_text(n, fields):
    names = ", ".join(FIELD_WORD[f] for f in fields[:-1]) + f" and {FIELD_WORD[fields[-1]]}"
    return (
        f"{n} institutions on this page teach more than one of these fields: {names}. The Erasmus Charter is held by the "
        "institution as a whole, so each of its units is listed here under its own field. The list covers only the fields "
        "this page already carries, so an institution that also teaches film or architecture is not shown as such."
    )


def scope_text_field(field, n, n_nogeo=0):
    """Muiden alojen kuin musiikin rajausteksti: kattavuus on toistaiseksi osittainen."""
    w = FIELD_WORD[field]
    extra = ""
    if n_nogeo:
        extra = (f" {n_nogeo} of them have no map position yet, so the map shows fewer than the list.")
    return (
        f"{n} {w} institutions and units are listed, and this is still not the whole of Europe's {w} "
        "education. They were found two ways: as units of the arts universities that are on this page as "
        f"music institutions, and by searching the whole ECHE list for institutions whose own official name "
        f"says {w}. What that misses is a {w} faculty inside a university whose name does not say so, and "
        "those are many, so treat this as a floor rather than a survey. Every entry carries a source, and no "
        "institution has confirmed its entry." + extra
    )


def load_associating(warnings):
    """Käsin koottu erillisryhmä (data/associating.json): Erasmus+ -ohjelmaan 2027 liittyvät maat, ei vielä ECHE:a."""
    if not ASSOCIATING.exists():
        return []
    src = json.loads(ASSOCIATING.read_text(encoding="utf-8"))
    out = []
    for key, a in src["institutions"].items():
        has_geo = a.get("lat") is not None
        if not has_geo:
            warnings.append(f"{key}: ei koordinaatteja (associating.json)")
        out.append({
            "id": key, "erasmus_code": None, "oid": None, "name": a["name"], "name_lang": None, "name_upstream": None,
            "country": a["country"], "country_code": a["country_code"], "city": a["city"], "street": a.get("street"),
            "postal_code": a.get("postal_code"), "website": normalize_url(a.get("website")), "parent_name": a.get("parent_name"),
            "tier": a["tier"], "institution_type": a["institution_type"], "languages_of_instruction": a.get("languages_of_instruction"),
            "partner_of_siba": a.get("partner_of_siba"), "public_note": a.get("public_note"),
            "lat": a.get("lat"), "lon": a.get("lon"), "geo_precision": a.get("geo_precision") if has_geo else None,
            "charter": "from_2027", "aec_member": a.get("aec"),
            "field": a.get("field", DEFAULT_FIELD), "holder_id": key,
        })
    return out


def fix_cities(items):
    """Yhtenäistää kaupunkien nimet (data/city_names.json): puuttuvat erikoismerkit ja saman kaupungin eri asut.

    Muut asut jäävät kenttään city_aliases, jotta haku löytää kaupungin laitokset myös niillä (Vienna -> Wien)."""
    names = json.loads(CITY_NAMES.read_text(encoding="utf-8")) if CITY_NAMES.exists() else {}
    for i in items:
        by_source = names.get(i["country_code"], {})
        i["city"] = by_source.get(i["city"], i["city"])
        aliases = sorted(s for s, shown in by_source.items() if shown == i["city"])
        if aliases:
            i["city_aliases"] = aliases


def build():
    up = load_upstream()
    ann, _orphaned = load_annotations()
    geo = json.loads(GEO.read_text(encoding="utf-8")) if GEO.exists() else {}
    meta_in = json.loads(UPSTREAM_META.read_text(encoding="utf-8")) if UPSTREAM_META.exists() else {}
    warnings = []

    items = []
    for key, a in ann.items():
        r = up.get(key)
        if r is None:
            warnings.append(f"{key}: annotaatio ilman upstream-riviä (pitäisi olla orphaned; aja update.py)")
            continue
        v = r.get("_verified") or {}
        cc = r["countryCodeIso"] or r["countryCode"]

        name_src = v.get("organisationLegalName") or r["organisationLegalName"]
        name = a.get("display_name") or nice_case(name_src, cc)
        # Musiikkiyksikkö ECHE-haltijan sisällä (taso 3, joskus 2): sivulla näytetään yksikkö, emo-organisaatio erikseen.
        # Emon katuosoite ei ole yksikön osoite, joten se jätetään pois, jos yksikkö on eri kaupungissa.
        unit = a.get("unit_name")
        parent_name = name if unit else None
        if unit:
            name = unit
        webpage_raw = a.get("website_override") or v.get("webpage") or r["webpage"]
        webpage = normalize_url(webpage_raw)
        if webpage_raw and not webpage:
            warnings.append(f"{key}: verkko-osoite hylätty (ei näytä osoitteelta): {webpage_raw!r}")

        g = geo.get(key)
        has_geo = bool(g) and "lat" in g and not g.get("country_mismatch") and not g.get("city_mismatch")
        if not has_geo:
            warnings.append(f"{key}: ei käyttökelpoisia koordinaatteja")

        base = {
                "id": key,
                "holder_id": key,
                "field": a.get("field", DEFAULT_FIELD),
                "erasmus_code": r["erasmusCode"],
                "oid": r["oid"],
                "name": name,
                "name_lang": v.get("organisationLegalNameLang") if v.get("organisationLegalName") else None,
                # Nimi komission listan muodossa (versaalit säilyvät); vain jos se eroaa näytettävästä nimestä, myös pelkän kirjainkoon osalta
                "name_upstream": r["organisationLegalName"] if r["organisationLegalName"].strip() != name else None,
                "country": r["countryName"],
                "country_code": cc,
                "city": a.get("unit_city") or nice_case(v.get("city") or r["city"], cc),
                "street": None if a.get("unit_city") else nice_case((v.get("street") or r["street"] or "").strip(" ,"), cc) or None,
                "postal_code": None if a.get("unit_city") else v.get("postalCode") or r["postalCode"],
                "website": normalize_url(a["unit_website"]) if a.get("unit_website") else webpage,
                "parent_name": parent_name,
                "tier": a["tier"],
                "institution_type": a["institution_type"],
                "languages_of_instruction": a.get("languages_of_instruction"),
                "partner_of_siba": a.get("partner_of_siba"),
                "public_note": a.get("public_note"),  # julkinen englanninkielinen huomautus; classification_note ja notes ovat sisäisiä
                "lat": g["lat"] if has_geo else None,
                "lon": g["lon"] if has_geo else None,
                "geo_precision": g["precision"] if has_geo else None,
                "charter": "eche",
        }
        items.append(base)

        # Monialainen taidekorkeakoulu: sama ECHE-haltija, useita yksikköjä eri aloilla.
        # Yksikkörivi perii haltijan tiedot; vain ala, nimi ja id vaihtuvat.
        for u in a.get("additional_units") or []:
            f = u["field"]
            if f not in FIELD_LABELS:
                warnings.append(f"{key}: tuntematon ala {f!r} (additional_units)")
                continue
            unit_name = u.get("unit_name")
            holder = parent_name or name  # ECHE-haltijan nimi, ei saman haltijan musiikkiyksikön nimi
            item = dict(base)
            item["id"] = f"{key}#{f}"
            item["field"] = f
            item["name"] = unit_name or holder
            item["parent_name"] = holder if unit_name and unit_name != holder else None
            item["name_upstream"] = None  # yksikön nimi ei ole ECHE-listan nimi
            item["unit_source_url"] = u.get("source_url")
            # Ohjelma-, strategia- ja verkostotiedot ovat haltijatasolla (holder_id)
            items.append(item)
    later = load_associating(warnings)
    fix_cities(items + later)
    items.sort(key=lambda i: (i["field"], i["country"], i["name"].casefold()))
    later.sort(key=lambda i: (i["field"], i["country"], i["name"].casefold()))

    fetched = meta_in.get("fetched")
    if not fetched:
        fetched = today()
        warnings.append("upstream.meta.json puuttuu: hakupäiväksi asetettu tämä päivä (aja fetch_upstream.py)")
    music = [i for i in items if i["field"] == "music"]
    holder_fields = defaultdict(set)
    for i in items:
        holder_fields[i["holder_id"]].add(i["field"])
    multi_count = sum(1 for v in holder_fields.values() if len(v) > 1)
    counts = Counter(i["tier"] for i in music)
    field_counts = Counter(i["field"] for i in items)
    # Uudet laitokset ovat geokoodaamatta, kunnes geocode.py on ajettu; rajausteksti kertoo sen
    nogeo_counts = Counter(i["field"] for i in items if i.get("lat") is None)
    site = {
        "meta": {
            "fetched": fetched,
            "generated": today(),
            "upstream_file": UPSTREAM.name,
            "upstream_source": meta_in.get("source"),
            "counts": {"tier1": counts[1], "tier2": counts[2], "tier3": counts[3], "total": len(music), "from_2027": len(later)},
            "fields": [f for f in FIELD_LABELS if field_counts.get(f)],
            "field_labels": FIELD_LABELS,
            "field_counts": {f: field_counts.get(f, 0) for f in FIELD_LABELS},
            "default_field": DEFAULT_FIELD,
            "field_scope_text": {f: scope_text_field(f, field_counts[f], nogeo_counts.get(f, 0))
                                 for f in FIELD_LABELS if f != DEFAULT_FIELD and field_counts.get(f)},
            "tier3_countries": TIER3_COUNTRIES,
            "tier_labels": {str(k): v for k, v in TIER_LABELS.items()},
            "tier_labels_by_field": {f: tier_labels_for(f) for f in FIELD_LABELS if field_counts.get(f)},
            "field_titles": {f: FIELD_TITLES[f] for f in FIELD_LABELS if field_counts.get(f)},
            "field_ledes": {f: FIELD_LEDES[f] for f in FIELD_LABELS if field_counts.get(f)},
            "multi": {**MULTI, "count": multi_count,
                      "scope_text": multi_scope_text(multi_count, [f for f in FIELD_LABELS if field_counts.get(f)])} if multi_count else None,
            "scope_text": scope_text(fetched, items),
            "scope_text_2027": scope_text_2027(len(later)) if later else None,
            "partner_source": PARTNER_SOURCE,
            "partner_source_name": PARTNER_SOURCE_NAME,
            "disclaimer": DISCLAIMER,
        },
        "institutions": items + later,
    }
    SITE.write_text(json.dumps(site, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if SITE_PUBLIC:  # kopio julkaistavaan kansioon, jotta site/ on itsenäinen
        SITE_PUBLIC.parent.mkdir(parents=True, exist_ok=True)
        SITE_PUBLIC.write_text(SITE.read_text(encoding="utf-8"), encoding="utf-8")
    if STRATEGIES.exists():  # käsin ylläpidetty tiedosto; vain kopioidaan mukaan, ei generoida
        publish(STRATEGIES)
    if CONTACTS.exists():  # käsin tarkistettu, kuten strategiat
        publish(CONTACTS)
    if NETWORKS.exists():  # käsin tarkistettu, kuten strategiat
        publish(NETWORKS)
    if PROGRAMMES.exists() and DISCIPLINES.exists():  # käsin kerätty; sivu tarvitsee taksonomian alojen nimiin
        publish(PROGRAMMES)
        publish(DISCIPLINES)
    return site, warnings


def main():
    site, warnings = build()
    m = site["meta"]
    print(f"site.json: musiikki {m['counts']['total']} laitosta (taso 1: {m['counts']['tier1']}, taso 2: {m['counts']['tier2']}, taso 3: {m['counts']['tier3']}), "
          f"+ {m['counts']['from_2027']} vuodesta 2027, haettu {m['fetched']}  ->  {SITE}")
    print("Alat: " + ", ".join(f"{m['field_labels'][f]} {m['field_counts'][f]}" for f in m['fields']))
    import build_excel  # Excel-tiedosto samasta datasta, jotta se pysyy sivun kanssa ajan tasalla
    out, n, p, st = build_excel.build()
    if out:
        print(f"Excel: {n} laitosta, {p} ohjelmariviä, {st} strategiadokumenttia  ->  {out}")
    no_web = [i["id"] for i in site["institutions"] if not i["website"]]
    print(f"Ilman verkko-osoitetta: {len(no_web)} {no_web if no_web else ''}")
    if warnings:
        print(f"\nVaroitukset ({len(warnings)}):")
        for w in warnings:
            print("  " + w)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
