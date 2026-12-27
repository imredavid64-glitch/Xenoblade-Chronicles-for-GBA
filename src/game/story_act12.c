/* Acts I-II - Colony 9 farewell, Tephra Cave, the Bionis' Leg, Gaur Plain, the Faced Mechon. */
#include "story_scenes.h"

/* Dunban, Residential: the Monado's burden */
const Cmd sc_dunban[] = {
    S_MUSIC(MUS_QUIET),
    S_SAY(CH_DUNBAN, 0, "Shulk. The Monado answered your will in the square. I saw it."),
    S_SAY(CH_SHULK, 2, "I don't understand it, Dunban. I only wanted to stop them."),
    S_SAY(CH_DUNBAN, 2, "I carried that blade for years. It cost me my right arm, and it will ask more of you."),
    S_SAY(CH_DUNBAN, 0, "It does not choose the strong. It chooses the one who will not look away."),
    S_SAY(CH_SHULK, 3, "Fiora is gone, and I saw it coming. I saw it, and I was still too late."),
    S_SAY(CH_DUNBAN, 2, "The Monado showed you a moment. Not a promise. A vision is a warning, not a verdict."),
    S_SAY(CH_SHULK, 2, "Then I can change what it shows me?"),
    S_SAY(CH_DUNBAN, 0, "That is the only thing worth doing with it. The Mechon crossed the Bionis' leg to reach us. Follow their trail."),
    S_SAY(CH_REYN, 1, "We're coming too! Don't even try to talk us out of it."),
    S_SAY(CH_DUNBAN, 1, "Hmph. I wouldn't dream of it. Somebody has to keep you two alive."),
    S_SAY(CH_SHULK, 0, "Thank you, Dunban. Let's say goodbye to Colony 9 properly first."),
    BACKMUSIC(),
    S_END()
};

/* Outlook Park: Fiora's place */
const Cmd sc_outlook[] = {
    S_MUSIC(MUS_SAD),
    S_SAY(CH_SHULK, 3, "Fiora used to come up here every evening, just to watch the Bionis breathe."),
    S_SAY(CH_REYN, 3, "...Yeah. She'd drag us along, remember? Complained the whole way."),
    S_SAY(CH_SHULK, 2, "She called it the only quiet place in Colony 9. I never listened."),
    S_SAY(CH_REYN, 2, "She'd have laughed at us, standing here all long-faced."),
    S_SAY(CH_DUNBAN, 2, "Grief is a weight. Carry it. Do not let it carry you."),
    S_SAY(CH_SHULK, 2, "I'm not going to stop. The Monado showed me what's coming, and I won't let it happen again."),
    S_SAY(CH_REYN, 0, "Then it's settled. We take the fight to the Mechon!"),
    S_MUSIC(MUS_HOPE),
    S_SAY(CH_DUNBAN, 1, "Good. Speak with Dickson at the gate before we leave. He has been waiting."),
    BACKMUSIC(),
    S_END()
};

/* Colony 9 gate: Dickson's orders, the departure */
const Cmd sc_dickson[] = {
    S_SAY(CH_DICKSON, 0, "Shulk. I've read the reports. Colony 9 owes you a debt we can never repay."),
    S_SAY(CH_DICKSON, 2, "The Mechon will return. The Defense Force can't hold them forever. Find where they come from."),
    S_SAY(CH_SHULK, 0, "We'll follow their trail south, through the Tephra Cave."),
    S_SAY(CH_DICKSON, 0, "Tephra Cave leads out to the Bionis' leg. Few Homs have walked it in my lifetime."),
    S_SAY(CH_REYN, 0, "Then we'll be the first. Sounds like an adventure!"),
    S_SAY(CH_DICKSON, 1, "Take this for supplies. And Shulk, watch Dunban's back. He'll never admit he needs it."),
    S_SAY(CH_DUNBAN, 2, "...I heard that."),
    S_MUSIC(MUS_HOPE),
    STILL_IN(&still_departure),
    S_SAY(CH_SHULK, 0, "Colony 9. I never thought I'd leave it."),
    S_SAY(CH_REYN, 1, "We'll be back. And it'll be better than before. You'll see."),
    S_SAY(CH_DUNBAN, 0, "Walk with your head up, boys. Let the Mechon remember who came out of the gate."),
    S_CAPTION("END OF ACT I", 90),
    STILL_OUT(),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_tephra1[] = {
    S_MUSIC(MUS_TEPHRA),
    STILL_IN(&still_tephra),
    S_SAY(CH_REYN, 0, "So this is Tephra Cave. Dark. Damp. I already hate it."),
    S_SAY(CH_SHULK, 0, "Stay close. Creatures nest wherever the ether pools."),
    S_SAY(CH_DUNBAN, 0, "Fight with discipline. The Monado is no toy, and neither are Bunnits."),
    S_SAY(CH_REYN, 1, "Bunnits? Those fluffy things?!"),
    S_SAY(CH_SHULK, 2, "Reyn."),
    S_SAY(CH_REYN, 0, "Right, right. Eyes up. Hammer ready."),
    STILL_OUT(),
    S_SAY(CH_DUNBAN, 0, "Creatures stalk the paths. Fight when they find you, and use the Monado's vision when it flashes."),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_tephra2[] = {
    S_SFX(SFX_VISION), S_FLASH(10),
    S_SAY(CH_SHULK, 3, "Do you hear that? A hum, like the Monado, but deeper."),
    S_SAY(CH_REYN, 0, "I hear my stomach. That's about it."),
    S_SAY(CH_DUNBAN, 2, "Ether veins feed this cave. The Monado resonates with them."),
    S_SAY(CH_SHULK, 2, "It's as if the whole cave is breathing. Slowly."),
    S_SAY(CH_REYN, 3, "...Okay, that's creepy. Can we go back to the part where it's just damp?"),
    S_SAY(CH_DUNBAN, 1, "The Bionis is alive, Reyn. We are walking inside it."),
    S_SAY(CH_REYN, 3, "INSIDE it?!"),
    S_SAY(CH_SHULK, 0, "Then the way out is east, where the vein runs strongest."),
    S_END()
};

const Cmd sc_leg[] = {
    S_FLASH(16),
    S_MUSIC(MUS_HOPE),
    S_SAY(CH_REYN, 1, "Sunlight! Real sunlight! I never thought I'd be this happy to see grass!"),
    S_SAY(CH_SHULK, 0, "We're standing on the Bionis itself. Its leg, to be exact."),
    S_SAY(CH_DUNBAN, 0, "Look across the sea. That is the Mechonis. The Mechon were born there."),
    S_SAY(CH_REYN, 2, "It looks like the Bionis, doesn't it? Just... colder."),
    S_SAY(CH_SHULK, 2, "Two titans, locked in a duel that ended before anyone can remember."),
    S_SAY(CH_DUNBAN, 0, "The Mechon came this way. Their trail runs east, to the Gaur Plain."),
    S_SAY(CH_SHULK, 2, "Spiders have nested along the path. We'll have to clear them out."),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_gaur_n[] = {
    S_MUSIC(MUS_GAUR),
    STILL_IN(&still_gaur),
    S_SAY(CH_REYN, 0, "Wow... Gaur Plain. It goes on forever."),
    S_SAY(CH_DUNBAN, 0, "I fought here once, with the Monado. Hundreds of Mechon, and I held the line."),
    S_SAY(CH_SHULK, 3, "The Monado hums louder here. Something has changed."),
    S_SAY(CH_REYN, 2, "Wait. Is that a... pile of Mechon armour in the grass? Out there?"),
    S_SAY(CH_DUNBAN, 2, "The remains of that battle. Colony 6 fell not far from here. We have been walking its grave."),
    S_SAY(CH_SHULK, 2, "Colony 6. The ones who never came home."),
    STILL_OUT(),
    S_SAY(CH_DUNBAN, 2, "Keep your guard up. Beasts roam these grasslands, and worse."),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_faced[] = {
    S_MUSIC(MUS_TENSION),
    S_SAY(CH_DUNBAN, 2, "Stop. Do you feel that? Something is watching us."),
    S_SFX(SFX_ALARM), S_SHAKE(3, 30), S_WAIT(30),
    S_SAY(CH_REYN, 2, "A Faced Mechon! Out here?!"),
    S_SAY(CH_SHULK, 3, "The Monado shows me everything. It's coming straight for us!"),
    S_SAY(CH_DUNBAN, 2, "Shulk, it is the same type that struck Colony 9. Fight it as one."),
    S_FLASH(20),
    S_MUSIC(MUS_FACED_BOSS),
    S_GAME(GC_BATTLE, 2, 0),
    S_MUSIC(MUS_SAD),
    S_SAY(CH_DUNBAN, 0, "...It's down. But that was no ordinary Mechon. Something is driving them."),
    S_SAY(CH_SHULK, 2, "One of those killed Fiora. I'll find whoever commands them."),
    S_SAY(CH_REYN, 2, "I keep hearing it. The thing said something as it fell. Did you hear it?"),
    S_SAY(CH_SHULK, 3, "...Yes. It said my name."),
    S_SAY(CH_DUNBAN, 2, "Then we have more questions than answers. Let us find answers."),
    S_SAY(CH_REYN, 1, "Then we start at Frontier Village. Dunban says there's an old outpost there."),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_frontier[] = {
    S_MUSIC(MUS_FRONTIER),
    STILL_IN(&still_frontier),
    S_SAY(CH_REYN, 0, "So this is Frontier Village! Houses on stilts?"),
    S_SAY(CH_DUNBAN, 0, "An old Defense Force outpost, now a refuge for those who fled the Mechon."),
    S_SAY(CH_SHULK, 0, "Someone here must know what the Mechon want from the Bionis."),
    S_SAY(CH_REYN, 1, "And a bed. Please let someone here have a bed."),
    S_SAY(CH_DUNBAN, 2, "Ask your questions. But watch for those who'd rather you stayed silent."),
    S_CAPTION("END OF ACT II", 90),
    STILL_OUT(),
    BACKMUSIC(),
    S_END()
};
