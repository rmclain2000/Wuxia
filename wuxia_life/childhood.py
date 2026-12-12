"""The prologue scenes that give every year three stops."""

from wuxia_life.event_types import EventChoice, LifeEvent


def _scene(event_id, title, text, age, stage, choices, **kwargs):
    return LifeEvent(
        id=event_id,
        title=title,
        text=text,
        min_age=age,
        max_age=age,
        stage=stage,
        choices=tuple(choices),
        **kwargs,
    )


CHILDHOOD_EVENTS = (
    _scene(
        "naming_day",
        "The Name",
        "They say your name over a bowl of millet. You are expected to answer, somehow.",
        2, 1,
        (
            EventChoice("Repeat it until it fits.", "The bowl is empty. The name is not.", sense=1, qi=1),
            EventChoice("Reach for the bowl instead.", "Grandmother laughs into her sleeve.", health=1, body=1),
            EventChoice(
                "Hold the sound in your chest.",
                "The millet goes cold. The name stays warm.",
                qi=2,
                perk_id="spirit_well",
            ),
        ),
    ),
    _scene(
        "rain_eaves",
        "Under the Eaves",
        "Rain pins the village indoors. The drip off the eaves keeps a count.",
        2, 2,
        (
            EventChoice("Count with it.", "You lose the number and find the rhythm.", sense=2, learn="keen_ear"),
            EventChoice("Run the lane between drops.", "You are wet anyway. Your feet are not sorry.", body=1, learn="sure_foot"),
            EventChoice(
                "Stand in it until you stop shivering.",
                "The cold gives up before you do.",
                health=2,
                perk_id="long_pulse",
            ),
        ),
    ),
    _scene(
        "lullaby",
        "The Old Song",
        "Grandmother's song has a line she never finishes. Tonight she waits to see if you will.",
        2, 3,
        (
            EventChoice("Hum the missing line.", "She nods, as if the song had always ended there.", qi=1, sense=1),
            EventChoice("Fall asleep in her lap.", "You dream of a road and do not tell her.", health=1),
            EventChoice(
                "Ask what the line means.",
                "She says, 'Later,' which is its own kind of answer.",
                sense=2,
                perk_id="clear_mind",
            ),
        ),
    ),
    _scene(
        "mud_cakes",
        "Mud Cakes",
        "The ditch behind the bean rows is a kitchen, if nobody important is watching.",
        3, 3,
        (
            EventChoice("Shape them until they hold.", "One survives the trip home. You eat the evidence.", alchemy=1, body=1, learn="steady_hands"),
            EventChoice("Throw them at the scarecrow.", "It does not dodge. You start to wonder why.", body=2, affinity=-1),
            EventChoice(
                "Smell which mud is sour.",
                "You pour that bucket out. The cakes stop smelling like a mistake.",
                alchemy=2,
                perk_id="cauldron_sense",
            ),
        ),
    ),
    _scene(
        "kite_string",
        "The Kite",
        "A paper kite is caught in the scholar tree. The string runs down into your hands.",
        4, 3,
        (
            EventChoice("Climb for it.", "The kite is torn. The wind in the branches is not.", body=1, sense=1),
            EventChoice("Reel the string in and free the tail.", "It flies ten paces and dives into the beans. Everyone cheers.", sense=2, affinity=2),
            EventChoice(
                "See which branch will hold before you trust it.",
                "You come down with the kite and all your bones.",
                sense=2,
                body=1,
                perk_id="clear_mind",
            ),
        ),
    ),
    _scene(
        "fireflies",
        "Fireflies",
        "The bean flowers are full of lights. Someone says they are spirits. Someone else says they are not.",
        5, 3,
        (
            EventChoice("Cup one and let it go.", "The light stays on your palm a moment longer than it should.", qi=2, affinity=2),
            EventChoice("Follow them to the ditch.", "You learn the dark between the lights.", sense=1, body=1),
            EventChoice(
                "Breathe when one lands on you.",
                "It leaves, and a little of the night stays.",
                qi=2,
                perk_id="spirit_well",
                learn="still_breath",
            ),
        ),
    ),
    _scene(
        "threshing",
        "Threshing",
        "The millet is down. Every child is a pair of hands, whether or not the hands are ready.",
        6, 1,
        (
            EventChoice("Swing until your shoulders burn.", "Your bundle is the messy one. It is also done.", body=2, health=-1),
            EventChoice("Watch the rhythm and join it.", "The flail stops fighting you on the twentieth swing.", sense=1, body=1, learn="still_breath"),
            EventChoice(
                "Work the row nobody wanted.",
                "They notice when it is finished, not while you are in it.",
                body=1,
                affinity=3,
                perk_id="fate_thread",
            ),
        ),
    ),
    _scene(
        "ghost_lantern",
        "The Lantern",
        "A paper lantern walks the grave path with nobody holding it. The other children have already run.",
        6, 2,
        (
            EventChoice("Go see.", "A string of spider silk, and a draft. Your heart takes longer to agree.", sense=2, qi=1),
            EventChoice("Walk someone smaller home first.", "The lantern is gone when you look back. The child is not.", affinity=4, sense=1),
            EventChoice(
                "Listen for the feet that are not there.",
                "There are none. You trust that, and go closer.",
                sense=2,
                trait_id="keen_ear",
            ),
        ),
    ),
    _scene(
        "lost_shoe",
        "One Shoe",
        "You come home with one shoe. The other is a story you will have to tell.",
        6, 3,
        (
            EventChoice("Go back for it before dark.", "It is in the ditch, full of tadpoles and dignity.", body=1, sense=1),
            EventChoice("Tell the truth.", "Father looks at your foot, then at the sky, and lets it pass.", affinity=2, sense=1),
            EventChoice(
                "Make the walk barefoot on purpose.",
                "By the gate, the ground has started to make sense.",
                body=2,
                trait_id="sure_foot",
            ),
        ),
    ),
    _scene(
        "school_ink",
        "The Borrowed Brush",
        "The village teacher lets the loud children leave. He leaves the ink open.",
        7, 1,
        (
            EventChoice("Copy the character until it looks like his.", "Yours is uglier and, he says, alive.", sense=2, qi=1),
            EventChoice("Draw the ox in the margin.", "He does not scold the ox.", sense=1, affinity=1),
            EventChoice(
                "Ask why this stroke is heavier.",
                "He makes you answer. You almost can.",
                sense=2,
                qi=1,
                perk_id="clear_mind",
            ),
        ),
    ),
    _scene(
        "ox_cart",
        "The Ox Cart",
        "A cart loses a crate on the hill. The ox does not stop. The crate is still rolling.",
        7, 2,
        (
            EventChoice("Catch the crate.", "Melons, mostly. Your shoulder keeps one.", body=2, health=-1),
            EventChoice("Turn the ox before the bridge.", "It snorts in your face and, grudgingly, turns.", body=1, sense=1, affinity=3),
            EventChoice(
                "Take the hit on the bone.",
                "The crate breaks. You do not.",
                body=2,
                health=1,
                perk_id="bone_forging",
            ),
        ),
    ),
    _scene(
        "storm_cellar",
        "The Cellar",
        "Hail drives the village underground. Someone left a lamp and a crack in the door.",
        7, 3,
        (
            EventChoice("Keep the lamp between the drafts.", "The flame ducks and stays. So does everyone else.", qi=1, sense=1, learn="still_breath"),
            EventChoice("Watch the hail and count.", "The largest stones are the last. You were right.", sense=2),
            EventChoice(
                "Sort the stored roots while you wait.",
                "Two are soft. You set them aside before they teach the rest.",
                alchemy=2,
                trait_id="steady_hands",
            ),
        ),
    ),
    _scene(
        "festival_drum",
        "The Festival Drum",
        "The year-gate festival needs hands on the drum. The militia drummer is late.",
        9, 2,
        (
            EventChoice("Keep the beat they already know.", "The dance survives you. That is the compliment.", body=1, sense=1),
            EventChoice("Add the rhythm from the eaves.", "People stumble, then find it. Auntie cries, which she denies.", sense=2, qi=1, trait_id="keen_ear"),
            EventChoice(
                "Hit it like the iron dummy.",
                "The drum complains. The crowd does not.",
                body=2,
                perk_id="bone_forging",
            ),
        ),
    ),
    _scene(
        "night_copy",
        "By the Lamp",
        "Sleep is losing. {art} is not. The lamp smokes if you forget it.",
        9, 3,
        (
            EventChoice("Copy one page cleanly.", "Your characters lean. The meaning does not.", qi=1, sense=1),
            EventChoice("Practice the stance until the lamp gutters.", "Ash in the bowl. Heat in the legs.", qi=1, body=1, health=-1),
            EventChoice(
                "Let the breath run under the words.",
                "You finish the page without relighting the lamp.",
                qi=2,
                trait_id="still_breath",
            ),
        ),
        requires_art=True,
    ),
    _scene(
        "sparring_post",
        "The Post",
        "Behind the mill, someone has padded a post and told the youths it is a teacher.",
        10, 2,
        (
            EventChoice("Trade ten blows with it.", "It wins nine. The tenth is yours.", body=2, health=-1),
            EventChoice("Watch a stronger youth and steal one step.", "He notices, and shows you the step again, slower.", sense=2, body=1),
            EventChoice(
                "Answer from the art, not from pride.",
                "The padding splits. You apologize to it.",
                qi=2,
                body=1,
            ),
        ),
    ),
    _scene(
        "herb_slope",
        "The High Slope",
        "A bitter flower the physician wants grows where the goats will not walk.",
        10, 3,
        (
            EventChoice("Climb and cut three stems.", "Your knees file a complaint. The basket does not.", body=1, alchemy=2),
            EventChoice("Leave the patch and mark the path.", "She can find it tomorrow. So can you.", sense=2, affinity=2),
            EventChoice(
                "Take only the stems that smell right.",
                "The physician weighs them and raises a brow.",
                alchemy=3,
                trait_id="steady_hands",
            ),
        ),
    ),
    _scene(
        "bridge_market",
        "Market on the Bridge",
        "A downriver trader spreads blades, thread, and rumors on the bridge planks.",
        11, 2,
        (
            EventChoice("Listen to the prices.", "A lie has a different weight than a number. You hear both.", sense=2, alchemy=1),
            EventChoice("Help a porter with the last crate.", "He tells you which road floods, and which sergeant looks away.", body=1, sense=1, affinity=2),
            EventChoice(
                "Catch the short weight before he closes the lid.",
                "He smiles like a man who hoped someone would.",
                alchemy=1,
                sense=2,
                trait_id="steady_hands",
            ),
        ),
    ),
    _scene(
        "ancestor_cough",
        "The Long Cough",
        "Grandfather's cough fills the ancestral hall. The incense is not helping.",
        11, 3,
        (
            EventChoice("Kneel and finish the rite.", "He waves you up before the incense is ash.", qi=1, sense=1, affinity=3),
            EventChoice("Fetch the physician's bitter packet.", "He drinks it and insults it, which means it is working.", alchemy=2, health=1, affinity=3),
            EventChoice(
                "Sit the cough out with him.",
                "Neither of you speaks. The hall gets smaller, and kinder.",
                health=1,
                sense=1,
                perk_id="long_pulse",
            ),
        ),
    ),
    _scene(
        "civilian_road",
        "The Field Road",
        "You stayed. The village pretends not to be relieved, and feeds you anyway.",
        12, 2,
        (
            EventChoice("Take the dawn irrigation.", "The fields answer a steady hand better than a famous one.", body=1, affinity=3),
            EventChoice("Keep a night class for the small children.", "They leave with ink on their noses and your name said correctly.", sense=2, affinity=4),
            EventChoice("Walk the boundary and remember who owns what.", "The markers have not moved. You have.", sense=1, qi=1),
        ),
        faction_id="civilian",
    ),
    _scene(
        "merchant_road",
        "The First Ledger",
        "The house gives you a route, a wrap of samples, and a warning about smiling too early.",
        12, 2,
        (
            EventChoice("Count the samples twice.", "The second count saves you a lie you did not mean to tell.", alchemy=1, sense=1, affinity=3),
            EventChoice("Learn the driver's names before the goods.", "The road is shorter when someone on it likes you.", sense=2, affinity=2),
            EventChoice(
                "Hear which crate is light.",
                "You flag it before the gate. The clerk owes you a quiet favor.",
                sense=2,
                trait_id="keen_ear",
            ),
        ),
        faction_id="merchant",
    ),
    _scene(
        "military_road",
        "The First Watch",
        "The wall is colder than it looked from the lane. Your name is on a slate now.",
        12, 2,
        (
            EventChoice("Walk the full watch.", "Dawn finds you hoarse and still standing.", body=1, sense=1, affinity=2),
            EventChoice("Drill until the sergeant stops correcting your feet.", "He stops. That is the whole praise.", body=2),
            EventChoice(
                "Hold the post in the wind.",
                "The others rotate. You find you do not need to.",
                body=1,
                health=1,
                trait_id="sure_foot",
            ),
        ),
        faction_id="military",
    ),
    _scene(
        "sect_road",
        "The Outer Court",
        "The mountain takes your old shoes at the gate and issues you silence.",
        12, 2,
        (
            EventChoice("Sweep the court before anyone asks.", "A senior steps over the wet stones and says nothing, which is permission.", qi=1, affinity=3),
            EventChoice("Copy the first posture until the bell.", "Your legs shake. The posture does not.", qi=1, body=1),
            EventChoice(
                "Set your old breath under the new one.",
                "The instructor pauses, then moves on. You were not wrong.",
                qi=2,
                trait_id="still_breath",
            ),
        ),
        faction_id="sect",
    ),
    _scene(
        "farewell",
        "The Last Morning",
        "Twelve years fit in one bundle. The road past the gate is finally for you.",
        12, 3,
        (
            EventChoice("Bow to the house and go.", "Grandmother ties the bundle twice. The second knot is the one that matters.", sense=1, affinity=2),
            EventChoice("Leave a practice page on the altar.", "The ink is still wet when you reach the gate.", qi=2, affinity=2),
            EventChoice(
                "Touch the shrine dog's head on the way out.",
                "It lets you. That is new.",
                qi=1,
                affinity=3,
                trait_id="keen_ear",
            ),
            EventChoice(
                "Run the lane once, for the feet that grew up on it.",
                "You do not fall. You do not look back until the turn.",
                body=1,
                trait_id="sure_foot",
            ),
        ),
    ),
)
