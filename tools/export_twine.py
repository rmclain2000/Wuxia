"""Write the twelve-year prologue as a SugarCube story.

The passages are the playable game. Rebuild story/wuxia-life.twee from the
current rules with:

    uv run python tools/export_twine.py
"""

from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from wuxia_life.content import (
    ART_LIST,
    BASE_LIFESPAN,
    PERK_LIST,
    ROOTS,
    TRAITS,
)
from wuxia_life.effects import describe_gains, yearly_gains
from wuxia_life.events import EVENT_LIST
from wuxia_life.factions import (
    FACTION_NAMES,
    HOUSES,
    INVITATIONS,
    SECTS,
    SUBFACTIONS,
)
from wuxia_life.model import Character

TWEE_PATH = ROOT / "story" / "wuxia-life.twee"
IFID = "B7E4A1C2-6D58-4F0A-9E33-1C8A5D27F04B"


def story_text() -> str:
    data = _data()
    _require_full_year(data["schedule"])
    parts = [
        _header(),
        _javascript(data),
        _stylesheet(),
        _frame_passages(),
        _draft_passages(),
        _event_passages(data),
    ]
    return "\n".join(parts)


def write_story(path: Path = TWEE_PATH) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(story_text(), encoding="utf-8")
    return path


def hoist_story_code(page: str) -> str:
    """Move stylesheet and JavaScript passages into the tags SugarCube 2.37 runs."""
    css = _take_passage(page, "StoryStylesheet")
    js = _take_passage(page, "StoryJavaScript")
    page = css[0]
    page = js[0]
    style = f'<style role="stylesheet" id="twine-user-stylesheet" type="text/twine-css">{css[1]}</style>'
    script = f'<script role="script" id="twine-user-script" type="text/twine-javascript">{js[1]}</script>'
    page = page.replace(
        '<style role="stylesheet" id="twine-user-stylesheet" type="text/twine-css"></style>',
        style,
        1,
    )
    page = page.replace(
        '<script role="script" id="twine-user-script" type="text/twine-javascript"></script>',
        script,
        1,
    )
    return page


def _take_passage(page: str, name: str) -> tuple[str, str]:
    pattern = rf'<tw-passagedata pid="\d+" name="{name}"[^>]*>.*?</tw-passagedata>'
    match = re.search(pattern, page, re.S)
    if match is None:
        raise SystemExit(f"Published file is missing the {name} passage")
    body = re.search(r">(?P<body>.*)</tw-passagedata>$", match.group(0), re.S)
    code = html.unescape(body.group("body")).strip()
    forbidden = "</style>" if name == "StoryStylesheet" else "</script>"
    if forbidden in code.lower():
        raise SystemExit(f"{name} contains {forbidden}")
    return page.replace(match.group(0), "", 1), code


def _data() -> dict:
    perks = {}
    for perk in PERK_LIST:
        perks[perk.id] = {
            "name": perk.name,
            "summary": perk.summary,
            "qi": perk.qi,
            "health": perk.health,
            "body": perk.body,
            "sense": perk.sense,
            "alchemy": perk.alchemy,
            "lifespan": perk.lifespan,
            "bodyArtMultiplier": perk.body_art_multiplier,
            "yearly": describe_gains(yearly_gains(Character(" ", "Wood", perk_id=perk.id))),
        }
    arts = {}
    for art in ART_LIST:
        arts[art.id] = {
            "name": art.name,
            "summary": art.summary,
            "element": art.element,
            "qi": art.qi,
            "health": art.health,
            "body": art.body,
            "sense": art.sense,
            "alchemy": art.alchemy,
        }
    traits = {trait_id: {"name": trait.name, "stat": trait.stat, "summary": trait.summary} for trait_id, trait in TRAITS.items()}
    invitations = [
        {
            "id": item.faction_id,
            "name": FACTION_NAMES[item.faction_id],
            "pitch": item.pitch,
            "after": item.after,
            "stat": item.stat,
            "minimum": item.minimum,
            "requirement": item.requirement,
        }
        for item in INVITATIONS
    ]
    subs = {
        item.id: {"name": item.name, "summary": item.summary, "faction": item.faction_id}
        for item in (*HOUSES, *SECTS)
    }
    schedule = {}
    events = []
    for event in EVENT_LIST:
        if event.stage is None or event.min_age != event.max_age or not 1 <= event.min_age <= 12:
            continue
        slot = f"{event.min_age}-{event.stage}-{event.faction_id or 'any'}"
        if slot in schedule:
            raise SystemExit(f"Two scenes share {slot}: {schedule[slot]} and {event.id}")
        schedule[slot] = event.id
        events.append(_event_record(event))
    return {
        "perks": perks,
        "perkIds": [perk.id for perk in PERK_LIST],
        "arts": arts,
        "artIds": [art.id for art in ART_LIST],
        "traits": traits,
        "roots": list(ROOTS),
        "invitations": invitations,
        "subs": subs,
        "houseIds": [item.id for item in HOUSES],
        "sectIds": [item.id for item in SECTS],
        "factionNames": FACTION_NAMES,
        "schedule": schedule,
        "events": events,
        "lifespan": BASE_LIFESPAN,
    }


def _event_record(event) -> dict:
    choices = []
    for index, choice in enumerate(event.choices):
        choices.append(
            {
                "key": f"{event.id}:{index}",
                "label": _choice_label(choice),
                "after": choice.after,
                "learn": choice.learn or "",
                "qi": choice.qi,
                "health": choice.health,
                "body": choice.body,
                "sense": choice.sense,
                "alchemy": choice.alchemy,
                "affinity": choice.affinity,
                "bonus": choice.bonus or "",
                "perkId": choice.perk_id or "",
                "traitId": choice.trait_id or "",
                "factionId": choice.faction_id or "",
                "subfactionId": choice.subfaction_id or "",
                "requiresJoined": choice.requires_joined,
                "minAffinity": choice.min_affinity,
                "maxAffinity": choice.max_affinity,
            }
        )
    text = event.text.replace("{art}", "$artName").replace("{name}", "$name")
    return {
        "id": event.id,
        "title": event.title,
        "text": text,
        "choices": choices,
    }


def _choice_label(choice) -> str:
    prefixes = []
    if choice.subfaction_id:
        prefixes.append(SUBFACTIONS[choice.subfaction_id].name)
    elif choice.faction_id:
        prefixes.append(FACTION_NAMES[choice.faction_id])
    if choice.perk_id:
        prefixes.append(next(perk.name for perk in PERK_LIST if perk.id == choice.perk_id))
    if choice.trait_id:
        prefixes.append(TRAITS[choice.trait_id].name)
    if not prefixes:
        return choice.label
    return f"{', '.join(prefixes)}: {choice.label}"


def _require_full_year(schedule: dict) -> None:
    missing = []
    for year in range(1, 13):
        for stage in (1, 2, 3):
            if (year, stage) in {(8, 1), (12, 1)}:
                continue
            if year == 12 and stage == 2:
                for faction_id in FACTION_NAMES:
                    if f"12-2-{faction_id}" not in schedule:
                        missing.append(f"12-2-{faction_id}")
                continue
            if f"{year}-{stage}-any" not in schedule:
                missing.append(f"{year}-{stage}")
    if missing:
        raise SystemExit("Missing prologue scenes: " + ", ".join(missing))


def _header() -> str:
    return f""":: StoryTitle
Wuxia Life

:: StoryData
{{
\t"ifid": "{IFID}",
\t"format": "SugarCube",
\t"format-version": "2.37.3",
\t"start": "Start",
\t"zoom": 1
}}
"""


def _javascript(data: dict) -> str:
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return f""":: StoryInit
<<set $name to "">>
<<set $root to "">>
<<set $year to 0>>
<<set $stage to 1>>
<<set $qi to 0>>
<<set $health to 8>>
<<set $body to 0>>
<<set $sense to 0>>
<<set $alchemy to 0>>
<<set $affinity to 0>>
<<set $lifespan to {BASE_LIFESPAN}>>
<<set $perkId to "">>
<<set $artId to "">>
<<set $artName to "none">>
<<set $factionId to "civilian">>
<<set $subfactionId to "">>
<<set $traits to []>>
<<set $perkOffer to []>>
<<set $artOffer to []>>
<<set $subOffer to []>>
<<set $phase to "play">>
<<set $afterText to "">>
<<set $gainLine to "">>
<<set $learnedLine to "">>
<<set $temperLine to "">>
<<set $factionAfter to "">>
<<set $factionAnnounce to "">>
<<set $sealLine to "">>

:: StoryCaption
<div class="sheet">
<div class="sheet-when"><<if passage() is "Tempering">>Year <<print $year - 1>> · the year turns<<elseif $year is 0>>Birth<<else>>Year $year · <<print setup.season($stage)>><</if>></div>
<div class="sheet-name"><<if $name>>$name<<else>>…<</if>></div>
<div class="sheet-row"><span>Root</span><span><<if $root>>$root<<else>>…<</if>></span></div>
<div class="sheet-row"><span>Perk</span><span><<if $perkId>><<print setup.data.perks[$perkId].name>><<else>>none<</if>></span></div>
<div class="sheet-row"><span>Art</span><span>$artName</span></div>
<div class="sheet-row"><span>Faction</span><span><<print setup.factionLabel()>></span></div>
<div class="sheet-row"><span>Lifespan</span><span>$lifespan</span></div>
<div class="sheet-gap"></div>
<div class="sheet-row"><span>Qi</span><span>$qi</span></div>
<div class="sheet-row"><span>Health</span><span>$health</span></div>
<div class="sheet-row"><span>Body</span><span>$body</span></div>
<div class="sheet-row"><span>Sense</span><span>$sense</span></div>
<div class="sheet-row"><span>Alchemy</span><span>$alchemy</span></div>
<div class="sheet-row"><span>Affinity</span><span>$affinity <<print setup.affinityLabel($affinity)>></span></div>
<<if $traits.length gt 0>>
<div class="sheet-gap"></div>
<div class="sheet-traits"><<print setup.traitLine()>></div>
<div class="trait-menu"><<link "What they do">><<run setup.showTraits()>><</link>></div>
<</if>>
</div>

:: StoryJavaScript
setup.data = {payload};

setup.rollBirth = function () {{
	var data = setup.data;
	State.variables.root = data.roots[Math.floor(Math.random() * data.roots.length)];
	State.variables.perkOffer = setup.sample(data.perkIds, 3);
}};

setup.sample = function (ids, count) {{
	var pool = ids.slice();
	for (var i = pool.length - 1; i > 0; i--) {{
		var j = Math.floor(Math.random() * (i + 1));
		var hold = pool[i];
		pool[i] = pool[j];
		pool[j] = hold;
	}}
	return pool.slice(0, count);
}};

setup.season = function (stage) {{
	return {{1: "Spring", 2: "High Summer", 3: "First Frost"}}[stage] || "";
}};

setup.factionLabel = function () {{
	var v = State.variables;
	var name = setup.data.factionNames[v.factionId] || "Civilian";
	if (v.subfactionId && setup.data.subs[v.subfactionId]) {{
		return name + ", " + setup.data.subs[v.subfactionId].name;
	}}
	return name;
}};

setup.affinityLabel = function (value) {{
	if (value >= 60) return "Righteous";
	if (value >= 20) return "Kind";
	if (value > -20) return "Neutral";
	if (value > -60) return "Cruel";
	return "Villainous";
}};

setup.traitLine = function () {{
	return State.variables.traits.map(function (id) {{
		return setup.data.traits[id].name;
	}}).join(", ");
}};

setup.showTraits = function () {{
	var owned = State.variables.traits;
	Dialog.setup("Traits");
	if (!owned.length) {{
		Dialog.wiki("Nothing learned yet.");
		Dialog.open();
		return;
	}}
	Dialog.wiki(owned.map(function (id) {{
		var trait = setup.data.traits[id];
		return "''" + trait.name + "''\\n" + trait.summary;
	}}).join("\\n\\n"));
	Dialog.open();
}};

setup.esc = function (text) {{
	return String(text)
		.replace(/&/g, "&amp;")
		.replace(/</g, "&lt;")
		.replace(/>/g, "&gt;");
}};

setup.perkCard = function (id) {{
	var perk = setup.data.perks[id];
	var extra = perk.lifespan ? " Lifespan +" + perk.lifespan + "." : "";
	return '<div class="offer-name">' + setup.esc(perk.name) + "</div>"
		+ '<div class="offer-text">' + setup.esc(perk.summary) + "</div>"
		+ '<div class="hint">Each year: ' + setup.esc(perk.yearly) + "." + extra + "</div>";
}};

setup.artCard = function (id) {{
	var art = setup.data.arts[id];
	var v = State.variables;
	var line = setup.describe(setup.yearlyAmounts(v.perkId, id, v.root));
	var notes = [];
	var perk = setup.data.perks[v.perkId];
	if (perk.bodyArtMultiplier > 1 && art.body) {{
		notes.push(perk.name + " multiplies this art's body gain by " + perk.bodyArtMultiplier + ".");
	}}
	if (v.root === "Mixed" || v.root === art.element) {{
		notes.push("Your " + v.root + " root adds +1 Qi with this art.");
	}}
	var note = notes.length ? '<div class="hint">' + setup.esc(notes.join(" ")) + "</div>" : "";
	return '<div class="offer-name">' + setup.esc(art.name) + "</div>"
		+ '<div class="offer-text">' + setup.esc(art.summary) + "</div>"
		+ '<div class="hint">' + setup.esc(art.element) + ". Each year, with your gift: " + setup.esc(line) + ".</div>"
		+ note;
}};

setup.yearlyAmounts = function (perkId, artId, root) {{
	var perk = setup.data.perks[perkId];
	var art = artId ? setup.data.arts[artId] : null;
	var artBody = art ? art.body : 0;
	if (artBody) artBody *= perk.bodyArtMultiplier;
	var qi = 1 + perk.qi + (art ? art.qi : 0);
	if (art && (root === "Mixed" || root === art.element)) qi += 1;
	return {{
		qi: qi,
		health: perk.health + (art ? art.health : 0),
		body: perk.body + artBody,
		sense: perk.sense + (art ? art.sense : 0),
		alchemy: perk.alchemy + (art ? art.alchemy : 0),
		affinity: 0
	}};
}};

setup.bestStat = function (artId) {{
	var art = setup.data.arts[artId];
	var names = ["qi", "health", "body", "sense", "alchemy"];
	var best = names[0];
	var bestVal = art[best];
	for (var i = 1; i < names.length; i++) {{
		if (art[names[i]] > bestVal) {{
			bestVal = art[names[i]];
			best = names[i];
		}}
	}}
	return best;
}};

setup.resolve = function (raw) {{
	var gains = {{
		qi: raw.qi || 0,
		health: raw.health || 0,
		body: raw.body || 0,
		sense: raw.sense || 0,
		alchemy: raw.alchemy || 0,
		affinity: raw.affinity || 0
	}};
	if (raw.bonus === "art_best") {{
		gains[setup.bestStat(State.variables.artId)] += 2;
	}}
	State.variables.traits.forEach(function (id) {{
		var stat = setup.data.traits[id].stat;
		if (gains[stat] > 0) gains[stat] += 1;
	}});
	return gains;
}};

setup.preview = function (raw) {{
	return setup.describe(setup.resolve(raw));
}};

setup.describe = function (gains) {{
	var labels = {{qi: "Qi", health: "Health", body: "Body", sense: "Sense", alchemy: "Alchemy"}};
	var parts = [];
	["qi", "health", "body", "sense", "alchemy"].forEach(function (name) {{
		var value = gains[name] || 0;
		if (!value) return;
		parts.push(labels[name] + " " + (value > 0 ? "+" : "") + value);
	}});
	if (gains.affinity) {{
		parts.push("Affinity " + (gains.affinity > 0 ? "+" : "") + gains.affinity);
	}}
	return parts.length ? parts.join(", ") : "no change";
}};

setup.apply = function (gains) {{
	var v = State.variables;
	v.qi = Math.max(0, v.qi + (gains.qi || 0));
	v.health = Math.max(1, v.health + (gains.health || 0));
	v.body = Math.max(0, v.body + (gains.body || 0));
	v.sense = Math.max(0, v.sense + (gains.sense || 0));
	v.alchemy = Math.max(0, v.alchemy + (gains.alchemy || 0));
	v.affinity = Math.max(-100, Math.min(100, v.affinity + (gains.affinity || 0)));
}};

setup.choose = function (raw, key) {{
	var meta = setup.line(key);
	var gains = setup.resolve(raw);
	setup.apply(gains);
	var v = State.variables;
	v.afterText = meta.after || "";
	v.gainLine = setup.describe(gains);
	v.learnedLine = "";
	if (meta.learn && v.traits.indexOf(meta.learn) < 0) {{
		v.traits.push(meta.learn);
		var trait = setup.data.traits[meta.learn];
		v.learnedLine = "You pick up " + trait.name + ". " + trait.summary + ".";
	}}
}};

setup.line = function (key) {{
	var found = null;
	setup.data.events.some(function (event) {{
		return event.choices.some(function (choice) {{
			if (choice.key === key) {{
				found = choice;
				return true;
			}}
			return false;
		}});
	}});
	return found || {{after: "", learn: ""}};
}};

setup.takePerk = function (id) {{
	var v = State.variables;
	v.perkId = id;
	v.lifespan = setup.data.lifespan + setup.data.perks[id].lifespan;
	v.year = 1;
	v.stage = 1;
}};

setup.takeArt = function (id) {{
	State.variables.artId = id;
	State.variables.artName = setup.data.arts[id].name;
}};

setup.ensureArtOffer = function () {{
	if (!State.variables.artOffer || State.variables.artOffer.length !== 3) {{
		State.variables.artOffer = setup.sample(setup.data.artIds, 3);
	}}
}};

setup.roadOpen = function (stat, minimum) {{
	if (!stat) return true;
	return State.variables[stat] >= minimum;
}};

setup.chooseRoad = function (id) {{
	var invite = setup.data.invitations.filter(function (item) {{ return item.id === id; }})[0];
	var v = State.variables;
	v.factionAfter = invite.after;
	v.factionAnnounce = "";
	v.sealLine = "";
	if (id === "merchant" || id === "sect") {{
		var pool = id === "merchant" ? setup.data.houseIds : setup.data.sectIds;
		v.subOffer = setup.sample(pool, 3);
		v.pendingFaction = id;
		return id === "merchant" ? "HousePick" : "SectPick";
	}}
	setup.commitFaction(id, "");
	return "FactionAfter";
}};

setup.commitFaction = function (factionId, subId) {{
	var v = State.variables;
	var before = setup.factionLabel();
	v.factionId = factionId;
	v.subfactionId = subId || "";
	var after = setup.factionLabel();
	v.factionAnnounce = before === after ? "" : "You are now " + after + ".";
	if (subId) {{
		v.sealLine = setup.data.subs[subId].summary + " The seal they press is still warm.";
	}} else {{
		v.sealLine = "";
	}}
	v.stage = 2;
}};

setup.passageFor = function () {{
	var v = State.variables;
	if (v.year === 8 && v.stage === 1) return "ArtDraft";
	if (v.year === 12 && v.stage === 1) return "FactionGate";
	var key = v.year + "-" + v.stage + "-" + v.factionId;
	var any = v.year + "-" + v.stage + "-any";
	return setup.data.schedule[key] || setup.data.schedule[any];
}};

setup.advance = function () {{
	var v = State.variables;
	if (v.stage < 3) {{
		v.stage += 1;
		v.phase = "play";
		return;
	}}
	var gains = setup.yearlyAmounts(v.perkId, v.artId, v.root);
	v.temperLine = setup.describe(gains);
	setup.apply(gains);
	if (v.year >= 12) {{
		v.phase = "done";
		return;
	}}
	v.year += 1;
	v.stage = 1;
	v.phase = "tempered";
}};

$(document).on(":passageend", function () {{
	if (typeof Save !== "undefined" && Save.autosave) Save.autosave.save();
}});
"""


def _stylesheet() -> str:
    return """:: StoryStylesheet
body {
	background: #f4ecdc;
	color: #2a231b;
}
#story {
	margin-left: 22.5em;
}
#passages {
	max-width: 38em;
	font-size: 1.12rem;
	line-height: 1.55;
}
#ui-bar {
	width: 20.5em;
	background: #241c16;
	border-right: 1px solid #3c3128;
}
#ui-bar-body {
	color: #f6edd9;
}
#story-caption {
	color: #f6edd9;
}
#story-caption .sheet-when {
	letter-spacing: 0.04em;
	text-transform: uppercase;
	font-size: 0.78rem;
	color: #d7c4a4;
	margin-bottom: 0.35em;
}
#story-caption .sheet-name {
	font-size: 1.25rem;
	margin-bottom: 0.7em;
}
#story-caption .sheet-row {
	display: flex;
	justify-content: space-between;
	gap: 1em;
	font-size: 0.92rem;
	padding: 0.12em 0;
	border-bottom: 1px solid rgba(246, 237, 217, 0.12);
}
#story-caption .sheet-gap {
	height: 0.7em;
}
#story-caption .sheet-traits {
	font-size: 0.92rem;
	line-height: 1.4;
	color: #f0d7a2;
}
#ui-bar #story-caption .trait-menu {
	margin-top: 0.45em;
}
#ui-bar #story-caption .trait-menu a {
	color: #f0d7a2;
	font-size: 0.92rem;
}
.learn {
	color: #6f6254;
	font-size: 0.95rem;
	margin-top: 0.2em;
}
.scene-title {
	font-size: 1.35rem;
	margin: 0 0 0.6em;
}
.offer, .choice, .road {
	margin: 1em 0 1.15em;
}
.offer-name, .road-name {
	font-weight: 600;
}
.hint, .shut {
	color: #6f6254;
	font-size: 0.95rem;
}
.shut {
	color: #8a4030;
}
#ui-bar .hint, #ui-bar .shut {
	color: inherit;
}
a.link-internal {
	color: #8a3418;
	font-weight: 600;
}
#passages .choice a, #passages .offer a, #passages .road a {
	display: inline-block;
	margin-top: 0.25em;
}
"""


def _frame_passages() -> str:
    return """:: Start
What name will this life answer to?

<<textbox "$name" "" autofocus>>

<<link "That is the name">>
<<run setup.rollBirth()>>
<<if !$name or !$name.trim()>>
<<set $name to "Nameless">>
<</if>>
<<goto "Birth">>
<</link>>

:: Stage
<<set $phase to "play">>
<<set _next to setup.passageFor()>>
<<goto _next>>

:: Outcome
<<if $afterText>>$afterText

<</if>>The moment itself: $gainLine
<<if $learnedLine>>

$learnedLine<</if>>

[[Continue|Advance]]

:: Advance
<<run setup.advance()>>
<<if $phase is "done">>
<<goto "Epilogue">>
<<elseif $phase is "tempered">>
<<goto "Tempering">>
<<else>>
<<goto "Stage">>
<</if>>

:: Tempering
The year turns. Tempering: $temperLine.

[[Continue|Stage]]

:: Epilogue
The year turns. Tempering: $temperLine.

The prologue closes. What follows is not written yet. The margin keeps the life you made.

:: PerkTaken
You take <<print setup.data.perks[$perkId].name>>. It settles behind the ribs and does not leave.

[[Continue|Stage]]

:: ArtTaken
You accept $artName. The stranger is gone before the tea cools.

[[Continue|Advance]]

:: FactionAfter
<<if $factionAnnounce>>$factionAnnounce

<</if>><<if $sealLine>>$sealLine

<</if>>$factionAfter

[[Continue|Stage]]
"""


def _draft_passages() -> str:
    roads = []
    for invite in INVITATIONS:
        stat = invite.stat or ""
        shut = ""
        if invite.stat:
            shut = f"""<<else>>\\
<div class="shut">Shut. {_html(invite.requirement)}. Yours is ${invite.stat}.</div>\\
"""
        roads.append(
            f"""<div class="road">\\
<div class="road-name">{_html(invite.requirement if invite.stat else "Open")} · {_html(FACTION_NAMES[invite.faction_id])}</div>\\
<div class="offer-text">{_html(invite.pitch)}</div>\\
<<if setup.roadOpen({json.dumps(stat)}, {invite.minimum})>>\\
<<link "Take this road">>\\
<<set _road to setup.chooseRoad({json.dumps(invite.faction_id)})>>\\
<<goto _road>>\\
<</link>>\\
{shut}<</if>>\\
</div>"""
        )
    road_block = "\n".join(roads)
    return f""":: Birth
The midwife says the root aloud. The room goes quiet around it.

$name is born with a $root spiritual root.

Three gifts are in the room. One of them stays.

<<for _i to 0; _i lt $perkOffer.length; _i++>>
<<set _id to $perkOffer[_i]>>
<div class="offer">\\
<<print setup.perkCard(_id)>>\\
<<capture _id>>\\
<<link "Take this gift">>\\
<<run setup.takePerk(_id)>>\\
<<goto "PerkTaken">>\\
<</link>>\\
<</capture>>\\
</div>
<</for>>

:: ArtDraft
<<run setup.ensureArtOffer()>>
Year 8 opens on a stranger in the yard, waiting out the rain.

A wandering cultivator watches $name breathe, then unrolls three manuals. One of them will be this life's art.

<<for _i to 0; _i lt $artOffer.length; _i++>>
<<set _id to $artOffer[_i]>>
<div class="offer">\\
<<print setup.artCard(_id)>>\\
<<capture _id>>\\
<<link "Accept this art">>\\
<<run setup.takeArt(_id)>>\\
<<goto "ArtTaken">>\\
<</link>>\\
<</capture>>\\
</div>
<</for>>

:: FactionGate
Four roads have sent someone to the gate. They have compared notes.

A road with a bar stays shut until your life can meet it.

{road_block}

:: HousePick
The road splits. Three houses will take a name, and only one can have yours.

<<for _i to 0; _i lt $subOffer.length; _i++>>
<<set _id to $subOffer[_i]>>
<div class="offer">\\
<div class="offer-name"><<print setup.data.subs[_id].name>></div>\\
<div class="offer-text"><<print setup.data.subs[_id].summary>></div>\\
<<capture _id>>\\
<<link "Sign with them">>\\
<<run setup.commitFaction("merchant", _id)>>\\
<<goto "FactionAfter">>\\
<</link>>\\
<</capture>>\\
</div>
<</for>>

:: SectPick
The road splits. Three sects will take a name, and only one can have yours.

<<for _i to 0; _i lt $subOffer.length; _i++>>
<<set _id to $subOffer[_i]>>
<div class="offer">\\
<div class="offer-name"><<print setup.data.subs[_id].name>></div>\\
<div class="offer-text"><<print setup.data.subs[_id].summary>></div>\\
<<capture _id>>\\
<<link "Climb with them">>\\
<<run setup.commitFaction("sect", _id)>>\\
<<goto "FactionAfter">>\\
<</link>>\\
<</capture>>\\
</div>
<</for>>
"""


def _event_passages(data: dict) -> str:
    chunks = []
    for event in data["events"]:
        lines = [
            f":: {event['id']}",
            f'<div class="scene-title">{_html(event["title"])}</div>',
            "",
            event["text"],
            "",
        ]
        for index, choice in enumerate(event["choices"]):
            lines.append(_choice_block(index, choice))
        chunks.append("\n".join(lines))
    return "\n".join(chunks)


def _choice_block(index: int, choice: dict) -> str:
    raw = (
        "{qi:"
        f"{choice['qi']}, health:{choice['health']}, body:{choice['body']}, "
        f"sense:{choice['sense']}, alchemy:{choice['alchemy']}, affinity:{choice['affinity']}, "
        f"bonus:{json.dumps(choice['bonus'])}}}"
    )
    key = json.dumps(choice["key"])
    learn = ""
    if choice["learn"]:
        learn = (
            f'<<if setup.line({key}).learn and $traits.indexOf(setup.line({key}).learn) lt 0>>'
            f'<div class="learn">Learn <<print setup.data.traits[setup.line({key}).learn].name>>. '
            f'<<print setup.data.traits[setup.line({key}).learn].summary>></div>'
            f'<</if>>'
        )
    block = f"""<div class="choice">\\
<<set _c{index} to {raw}>>\\
<<set _label{index} to setup.line({key}).label>>\\
<<link _label{index}>>\\
<<run setup.choose(_c{index}, {key})>>\\
<<goto "Outcome">>\\
<</link>> <span class="hint">(<<print setup.preview(_c{index})>>)</span>\\
{learn}
</div>"""
    cond = _condition(choice)
    if not cond:
        return block
    return f"<<if {cond}>>\n{block}\n<</if>>"


def _condition(choice: dict) -> str:
    parts = []
    if choice["perkId"]:
        parts.append(f'$perkId is {json.dumps(choice["perkId"])}')
    if choice["traitId"]:
        parts.append(f'$traits.indexOf({json.dumps(choice["traitId"])}) gte 0')
    if choice["factionId"]:
        parts.append(f'$factionId is {json.dumps(choice["factionId"])}')
    if choice["subfactionId"]:
        parts.append(f'$subfactionId is {json.dumps(choice["subfactionId"])}')
    if choice["requiresJoined"]:
        parts.append('$factionId isnot "civilian"')
    if choice["minAffinity"] is not None:
        parts.append(f'$affinity gte {choice["minAffinity"]}')
    if choice["maxAffinity"] is not None:
        parts.append(f'$affinity lte {choice["maxAffinity"]}')
    return " and ".join(parts)


def _html(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


if __name__ == "__main__":
    written = write_story()
    print(written)
