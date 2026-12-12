"""Events from age 21 onward.

Open events can move affinity either way. Faction events require that
membership. Hostility events appear only at an extreme, when a faction that
rejects that extreme is your own people or an outsider.
"""

from wuxia_life.event_types import EventChoice, LifeEvent


ADULT_EVENTS = (
    LifeEvent(
        id="beggar_gate",
        title="The Beggar at the Gate",
        text="A hungry man sits where {name} must pass, and he does not look away.",
        min_age=21,
        max_age=80,
        choices=(
            EventChoice("Give him the meal you were saving.", qi=1, affinity=8),
            EventChoice("Drive him off the step.", body=1, affinity=-8),
            EventChoice(
                "Find him a day's work instead of a coin.",
                sense=1,
                affinity=6,
                min_affinity=20,
            ),
            EventChoice(
                "Have the patrol move him along.",
                sense=1,
                affinity=-4,
                faction_id="military",
            ),
        ),
    ),
    LifeEvent(
        id="burning_storehouse",
        title="The Burning Storehouse",
        text="A storehouse is on fire. People are shouting, and the door is still open.",
        min_age=21,
        max_age=80,
        choices=(
            EventChoice("Help put the fire out.", body=1, affinity=10),
            EventChoice("Take what the fire has not claimed.", qi=1, affinity=-12),
            EventChoice(
                "The compact's cargo comes out before the neighbors' grain.",
                qi=2,
                affinity=-6,
                subfaction_id="salt_cart",
            ),
        ),
    ),
    LifeEvent(
        id="duel_to_end",
        title="A Duel You Could End",
        text="Two fighters are down to one of them still standing. The crowd wants a corpse.",
        min_age=21,
        max_age=80,
        choices=(
            EventChoice("Step in and spare the loser.", sense=1, affinity=10),
            EventChoice("Kill him and take the weapon.", body=2, affinity=-12),
            EventChoice(
                "Make the loser swear an oath and live.",
                qi=1,
                affinity=6,
                min_affinity=20,
            ),
        ),
    ),
    LifeEvent(
        id="tax_year",
        title="The Tax Year",
        text="The count of grain and coin has come due, and the clerk is watching the scales.",
        min_age=21,
        max_age=80,
        choices=(
            EventChoice("Pay what is written.", sense=1, affinity=6),
            EventChoice("Hide a portion of the grain.", qi=1, affinity=-8),
            EventChoice(
                "Settle it with the house chop, and a gift.",
                alchemy=1,
                affinity=2,
                faction_id="merchant",
            ),
        ),
    ),
    LifeEvent(
        id="garrison_tribunal",
        title="The Garrison Tribunal",
        text="A thief is dragged before the garrison. They look to {name} for the word.",
        min_age=21,
        max_age=80,
        faction_id="military",
        choices=(
            EventChoice("Judge him by what he stole.", sense=1, affinity=8),
            EventChoice("Take the family's coin and let him walk.", qi=1, affinity=-10),
        ),
    ),
    LifeEvent(
        id="night_patrol",
        title="Night Patrol",
        text="The walls are yours until dawn. The wineshop on the corner is still lit.",
        min_age=21,
        max_age=80,
        faction_id="military",
        choices=(
            EventChoice("Walk the full watch.", body=1, sense=1, affinity=2),
            EventChoice("Shake the wineshop down for a purse.", qi=1, affinity=-8),
        ),
    ),
    LifeEvent(
        id="honest_margin",
        title="The Margin",
        text="The house books balance if one line is left alone. They also balance if it is not.",
        min_age=21,
        max_age=80,
        faction_id="merchant",
        choices=(
            EventChoice("Record the debt as it is.", alchemy=1, affinity=6),
            EventChoice("Skim the margin.", alchemy=2, affinity=-8),
        ),
    ),
    LifeEvent(
        id="caravan_ambush",
        title="The Caravan Ambush",
        text="Bandits have the drivers on their knees. The cargo is still on the animals.",
        min_age=21,
        max_age=80,
        faction_id="merchant",
        choices=(
            EventChoice("Defend the drivers.", body=2, affinity=8, encounter_id="caravan_bandits"),
            EventChoice("Offer the bandits a share and keep the road.", qi=1, affinity=-6),
        ),
    ),
    LifeEvent(
        id="sect_contribution",
        title="The Contribution",
        text="{faction} has a task no one wants. A junior is waiting to see if you will take it.",
        min_age=21,
        max_age=80,
        faction_id="sect",
        choices=(
            EventChoice("Take the dangerous assignment.", qi=2, body=1, affinity=4),
            EventChoice("Send the junior in your place.", sense=1, affinity=-8),
        ),
    ),
    LifeEvent(
        id="sword_hall",
        title="The Sword Hall",
        text="A rival wants the hall cleared. The match can end when someone yields, or when someone cannot.",
        min_age=21,
        max_age=80,
        faction_id="sect",
        choices=(
            EventChoice("Spar until the lesson is learned.", body=1, affinity=6, encounter_id="sword_rival"),
            EventChoice("Cripple him so the hall remembers.", body=2, affinity=-12, encounter_id="sword_rival"),
        ),
    ),
    LifeEvent(
        id="azure_edict",
        title="The Edict",
        text="Azure Cloud Sect names a demon in the hills and asks who will bring back proof.",
        min_age=21,
        max_age=80,
        subfaction_id="azure_cloud",
        choices=(
            EventChoice("Hunt what the edict names.", qi=2, affinity=8, encounter_id="azure_demon"),
            EventChoice("Let it go, and take the technique it offers.", qi=2, affinity=-10),
        ),
    ),
    LifeEvent(
        id="furnace_batch",
        title="The Poison Batch",
        text="A furnace batch would sell for a fortune. It would also sicken the town that drinks it.",
        min_age=21,
        max_age=80,
        subfaction_id="crimson_furnace",
        choices=(
            EventChoice("Destroy the batch.", alchemy=1, affinity=10),
            EventChoice("Sell it downriver.", alchemy=2, qi=1, affinity=-12),
        ),
    ),
    LifeEvent(
        id="false_weights",
        title="False Weights",
        text="Gold Abacus House's scales have been filed. The difference is small, and it is every sale.",
        min_age=21,
        max_age=80,
        subfaction_id="gold_abacus",
        choices=(
            EventChoice("Expose the false weights.", sense=2, affinity=8),
            EventChoice("Keep the difference.", alchemy=2, affinity=-8),
        ),
    ),
    LifeEvent(
        id="marsh_beast",
        title="The Beast at the Edge",
        text="A spirit beast is killing goats at the marsh. White Marsh Sect will ask what you did with it.",
        min_age=21,
        max_age=80,
        subfaction_id="white_marsh",
        choices=(
            EventChoice("Drive it off without killing it.", sense=2, affinity=8, encounter_id="marsh_beast"),
            EventChoice("Kill it and sell the core.", qi=2, affinity=-8, encounter_id="marsh_beast"),
        ),
    ),
    LifeEvent(
        id="own_people_evil",
        title="Your Name on the Roll",
        text="{faction} has posted your name. They will not shelter an affinity this dark.",
        min_age=21,
        max_age=80,
        hostility="low",
        hostility_scope="own",
        choices=(
            EventChoice("Accept the punishment and leave.", sense=1, affinity=12, join_faction="civilian"),
            EventChoice("Kill the messenger and stay.", body=2, affinity=-8, encounter_id="messenger"),
        ),
    ),
    LifeEvent(
        id="own_people_good",
        title="Too Bright for Them",
        text="{faction} says your righteousness threatens the work. They want you dimmed, or gone.",
        min_age=21,
        max_age=80,
        hostility="high",
        hostility_scope="own",
        choices=(
            EventChoice("Leave before they strike.", sense=1, affinity=4, join_faction="civilian"),
            EventChoice("Do the cruel thing they ask.", qi=1, affinity=-15),
            EventChoice("Stand, and fight your own.", body=2, affinity=6, encounter_id="own_people"),
        ),
    ),
    LifeEvent(
        id="righteous_hunt",
        title="Righteous Blades",
        text="Soldiers and sword sects have heard what you are. They are done asking.",
        min_age=21,
        max_age=80,
        hostility="low",
        hostility_scope="other",
        choices=(
            EventChoice("Hide, and do not answer the door.", sense=2),
            EventChoice("Fight them in the street.", body=2, health=-1, affinity=-4, encounter_id="righteous_blades"),
            EventChoice("Return what you took and repent.", qi=1, affinity=14),
        ),
    ),
    LifeEvent(
        id="salt_road",
        title="The Salt Road",
        text="Smugglers and furnace agents want the saint removed. They offer coin, or a knife.",
        min_age=21,
        max_age=80,
        hostility="high",
        hostility_scope="other",
        choices=(
            EventChoice("Refuse their road.", sense=1, affinity=6),
            EventChoice("Take the coin and look away.", qi=2, affinity=-12),
            EventChoice("Break the convoy.", body=2, affinity=4, encounter_id="salt_convoy"),
        ),
    ),
    LifeEvent(
        id="shrine_restoration",
        title="The Shrine Restoration",
        text="The village shrine is falling in. People look at {name} as if the work already has a patron.",
        min_age=21,
        max_age=80,
        min_affinity=20,
        choices=(
            EventChoice("Pay for the beams and stay to raise them.", qi=1, affinity=8),
            EventChoice("Leave a coin and keep walking.", sense=1),
        ),
    ),
    LifeEvent(
        id="stolen_qi",
        title="The Night Market",
        text="A broker is selling qi taken from a captive. The price is low because the captive is still alive.",
        min_age=21,
        max_age=80,
        max_affinity=-20,
        choices=(
            EventChoice("Buy it.", qi=3, affinity=-10),
            EventChoice("Cut the captive free.", sense=1, affinity=12),
        ),
    ),
)
