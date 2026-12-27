/* Act III - Frontier Village, Makna Forest, Satorl Marsh: Sharla, Melia and the first Xord. */
#include "story_scenes.h"

const Cmd sc_m14_sharla[] = {
    S_MUSIC(MUS_QUIET),
    S_SAY(CH_SHARLA, 0, "You must be the boy with the Monado. The whole village has been talking about you."),
    S_SAY(CH_SHULK, 0, "You know about the Monado?"),
    S_SAY(CH_SHARLA, 2, "I know what it did to the Mechon at Colony 9. I'm Sharla. I nurse the wounded who limp in here."),
    S_SAY(CH_REYN, 1, "A nurse with a rifle? I like her already."),
    S_SAY(CH_SHARLA, 1, "Somebody has to keep the monsters off the patients. Don't tease, big guy."),
    S_SAY(CH_DUNBAN, 0, "Sharla. Where have the Mechon been striking from? Colony 9 was only the beginning."),
    S_SAY(CH_SHARLA, 2, "North and east, through Makna Forest. Villagers go in for herbs and never come back."),
    S_SAY(CH_SHARLA, 2, "A few survivors said they saw a girl in the trees. Pale hair, fighting something she couldn't beat."),
    S_SAY(CH_SHULK, 3, "A girl, alone in a forest full of Mechon?"),
    S_SAY(CH_SHARLA, 0, "Please. If she's real, she needs help. I'd go myself, but I can't leave my patients."),
    S_SAY(CH_SHULK, 0, "We'll find her. And we'll look for answers about the Mechon while we're at it."),
    S_SAY(CH_SHARLA, 1, "Thank you. Take these supplies. Come back safe, all of you."),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_m15_makna[] = {
    S_FLASH(10),
    STILL_IN(&still_makna),
    S_SAY(CH_REYN, 3, "Whoa. The trees are huge! Like, stupidly huge!"),
    S_SAY(CH_SHULK, 0, "Makna Forest. The Bionis' ether runs thick here, so everything grows big."),
    S_SAY(CH_DUNBAN, 2, "Everything that lives here has grown teeth to match. Stay in formation."),
    S_SAY(CH_REYN, 0, "Forest, ether, teeth. Got it. Where's the girl?"),
    S_SAY(CH_SHULK, 2, "Further in. Listen. Something is fighting up ahead."),
    STILL_OUT(),
    S_SAY(CH_REYN, 2, "That's it. We clear out the trouble, then we find her."),
    S_END()
};

const Cmd sc_m17_scream[] = {
    S_MUSIC(MUS_TENSION),
    S_SAY(CH_SHULK, 3, "Over there! Someone is surrounded!"),
    S_SFX(SFX_ALARM), S_SHAKE(3, 24), S_WAIT(24),
    STILL_IN(&still_melia),
    S_SAY(CH_MELIA, 2, "Stay back, creature! I am Melia of the High Entia, and I will not be devoured by a beast!"),
    S_SFX(SFX_HIT), S_SHAKE(4, 16), S_WAIT(30),
    S_SAY(CH_MELIA, 3, "My ether is spent... no. I will not fall here."),
    STILL_OUT(),
    S_SAY(CH_SHULK, 2, "Reyn, Dunban, now!"),
    S_SAY(CH_REYN, 1, "Hang on, lady! The cavalry's here!"),
    BOSS(14),
    S_MUSIC(MUS_QUIET),
    S_SAY(CH_DUNBAN, 0, "That Telethia is down. It was fed ether until it turned on its own forest."),
    S_SAY(CH_SHULK, 2, "Something is feeding it. Something that wants this forest to suffer."),
    S_END()
};

const Cmd sc_m19_melia[] = {
    S_MUSIC(MUS_QUIET),
    S_SAY(CH_MELIA, 2, "...You have my thanks, humans. I did not need your help, but I will not pretend it was unwelcome."),
    S_SAY(CH_REYN, 1, "Not needed? You were about two seconds from being lunch!"),
    S_SAY(CH_MELIA, 2, "Humans are always so loud. I was gathering my strength."),
    S_SAY(CH_SHULK, 0, "I'm Shulk. This is Reyn, and that's Dunban. A nurse in Frontier sent us to look for you."),
    S_SAY(CH_MELIA, 0, "Sharla? She is kind. Kinder than your friend, at least."),
    S_SAY(CH_REYN, 3, "Hey!"),
    S_SAY(CH_DUNBAN, 0, "Princess. Why is a daughter of the High Entia alone in Makna Forest?"),
    S_SAY(CH_MELIA, 3, "You know who I am? ...Then you will understand why I cannot go home yet."),
    S_SAY(CH_MELIA, 2, "The Mechon are not acting alone. Something in Alcamoth has been listening to them. Selling us out."),
    S_SAY(CH_SHULK, 3, "The Monado. It showed me a city in the sky, burning. Is that Alcamoth?"),
    S_SAY(CH_MELIA, 3, "You have seen it? Then the Monado is real. The prophecy is real."),
    S_MUSIC(MUS_HOPE),
    S_SAY(CH_MELIA, 0, "I will travel with you, Shulk. My home is not far, and I can show you the way through Satorl and across the Eryth Sea."),
    S_SAY(CH_REYN, 1, "A princess in the party! Dunban, we're moving up in the world!"),
    S_SAY(CH_DUNBAN, 1, "Hmph. Another mouth to feed. Welcome, Melia."),
    S_SAY(CH_MELIA, 1, "I shall try not to slow you down. Try, humans, to keep up."),
    S_SFX(SFX_AFFINITY),
    S_CAPTION("MELIA JOINED THE PARTY", 90),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_m20_marsh[] = {
    S_FLASH(10),
    S_SAY(CH_REYN, 2, "Ugh. It smells like wet socks in here."),
    S_SAY(CH_MELIA, 0, "Satorl Marsh. The mist is ether vapour. Breathe too much of it and you will hear the Bionis whisper."),
    S_SAY(CH_REYN, 3, "Whisper what?!"),
    S_SAY(CH_MELIA, 2, "Nothing sensible. Keep your wits about you."),
    S_SAY(CH_SHULK, 2, "The Monado hums. There is a strong presence ahead, something wrong."),
    S_SAY(CH_DUNBAN, 2, "Then we clear the fog beasts first. We will not fight a giant blind."),
    S_END()
};

const Cmd sc_m22_xord[] = {
    S_MUSIC(MUS_TENSION),
    S_SFX(SFX_EXPLODE), S_SHAKE(5, 40), S_WAIT(30),
    S_SAY(CH_REYN, 3, "Was that thunder?!"),
    S_SAY(CH_MELIA, 3, "No. Footsteps. Something enormous is coming through the marsh."),
    STILL_IN(&still_satorl),
    S_SAY(CH_SHULK, 3, "Monado, show me!"),
    S_SFX(SFX_VISION), S_FLASH(20),
    S_SAY(CH_SHULK, 3, "A Xord! It's charging, and it's going to swing that hammer left!"),
    STILL_OUT(),
    S_SAY(CH_DUNBAN, 2, "Spread out! Reyn, you hold it. Melia, support from range."),
    S_SAY(CH_REYN, 0, "Finally, something big enough to hit properly!"),
    BOSS(15),
    S_MUSIC(MUS_QUIET),
    S_SAY(CH_REYN, 1, "That's how it's done! Did you see that? Did everyone see that?"),
    S_SAY(CH_MELIA, 2, "We saw. Please do not do it again. I was nearly deafened."),
    S_SAY(CH_SHULK, 2, "Look at the hammer. Mechon plating bolted to its arm. Someone armed this Xord."),
    S_END()
};

const Cmd sc_m23_edge[] = {
    S_MUSIC(MUS_QUIET),
    S_SAY(CH_MELIA, 0, "That is the last of the marsh. Beyond that ridge lies the Eryth Sea, and Alcamoth above it."),
    S_SAY(CH_SHULK, 0, "Then we cross it. Mechon on one side, your people on the other."),
    S_SAY(CH_MELIA, 2, "You should know, Shulk. My people do not welcome strangers. My brother, the Emperor, least of all."),
    S_SAY(CH_REYN, 0, "We're not strangers. We're the party that saves everyone's bacon."),
    S_SAY(CH_DUNBAN, 0, "He has a point. Terrible phrasing, but a point."),
    S_SAY(CH_MELIA, 1, "...I will speak for you. Try not to embarrass me."),
    S_CAPTION("END OF ACT III", 90),
    BACKMUSIC(),
    S_END()
};
