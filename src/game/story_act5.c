/* Act V - Galahad Fortress, Prison Island, Mechonis Core, Memory Space: Egil, Fiora and Zanza. */
#include "story_scenes.h"

const Cmd sc_m35_galahad[] = {
    S_MUSIC(MUS_PRISON),
    STILL_IN(&still_galahad),
    S_SAY(CH_REYN, 3, "Galahad Fortress. This place is crawling with Mechon."),
    S_SAY(CH_DICKSON, 0, "It is the last bulwark before the Mechonis. Stay close, and I will get us through."),
    S_SAY(CH_SHULK, 2, "Dickson, you know this fortress?"),
    S_SAY(CH_DICKSON, 1, "I know enough. The Defense Force has scouted it for years."),
    STILL_OUT(),
    S_SAY(CH_DUNBAN, 2, "Keep your eyes open. A man who knows this much about the enemy is either a good scout or a bad liar."),
    S_END()
};

const Cmd sc_m37_egil[] = {
    S_MUSIC(MUS_TENSION),
    S_SFX(SFX_ALARM), S_SHAKE(4, 30), S_WAIT(30),
    S_SAY(CH_SHULK, 3, "Dickson, behind you!"),
    S_SAY(CH_DICKSON, 0, "Hm? Ah. There is no need to shout, Shulk."),
    S_SAY(CH_SHULK, 3, "The Mechon are surrounding us, and you're... smiling."),
    S_SAY(CH_DICKSON, 2, "I am. You see, I have been waiting for this moment for a very long time."),
    S_SFX(SFX_FLASH), S_FLASH(24),
    STILL_IN(&still_egil),
    S_SAY(CH_EGIL, 2, "Dickson was a name I wore among your kind. My real name is Egil."),
    S_SAY(CH_REYN, 3, "Egil?! The Egil?!"),
    S_SAY(CH_EGIL, 0, "The Mechon answer to me, and so does Metal Face. It was I who sent the Faced Mechon to Colony 9."),
    S_SAY(CH_SHULK, 3, "You... You killed Fiora!"),
    S_SAY(CH_EGIL, 1, "Killed? Dear boy, I gave her a second life. You will see. Come to the Core, and you will see."),
    STILL_OUT(),
    S_SAY(CH_DUNBAN, 2, "Shulk, go. I will hold the gate. You cannot beat him here, not with Mechon at our back."),
    S_SAY(CH_SHULK, 3, "Dunban! I can't leave you!"),
    S_SAY(CH_DUNBAN, 1, "You can. You will. Somebody has to finish this. Go!"),
    S_SAY(CH_EGIL, 0, "Touching. Do try to keep up."),
    BOSS(12),
    S_MUSIC(MUS_SAD),
    S_SAY(CH_DUNBAN, 2, "Go. I'll buy you time. Do not waste it."),
    S_SAY(CH_SHULK, 2, "I won't. I swear it on the Monado."),
    S_CAPTION("DUNBAN HOLDS THE GATE", 90),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_m38_prison[] = {
    S_MUSIC(MUS_PRISON),
    STILL_IN(&still_prison),
    S_SAY(CH_MELIA, 3, "Prison Island. The Mechon locked the Bionis' prisoners here, High Entia and Homs alike."),
    S_SAY(CH_REYN, 2, "Egil kept people locked up in here?"),
    S_SAY(CH_SHULK, 2, "And he said Fiora is waiting. Somewhere in this place."),
    S_SAY(CH_MELIA, 2, "Shulk. Be careful with that hope. I would not want you hurt."),
    S_SAY(CH_SHULK, 0, "It's not hope, Melia. The Monado has never lied to me. And it's been showing me her face."),
    STILL_OUT(),
    S_SAY(CH_REYN, 0, "Then we tear this place apart until we find her."),
    S_END()
};

const Cmd sc_m40_fiora[] = {
    S_MUSIC(MUS_TENSION),
    S_SFX(SFX_DOOR), S_SHAKE(4, 24), S_WAIT(30),
    S_SAY(CH_SHULK, 3, "The Faced Mechon! The one that spoke my name!"),
    S_SAY(CH_REYN, 3, "It's blocking the cell door!"),
    S_SAY(CH_MELIA, 2, "It will not let us pass. Shulk, we must fight it."),
    S_SAY(CH_SHULK, 2, "...I will not hurt her. But I will not let it hurt you, either."),
    BOSS(2),
    S_MUSIC(MUS_HOPE),
    S_SFX(SFX_FLASH), S_FLASH(30),
    STILL_IN(&still_fiora),
    S_SAY(CH_FIORA, 3, "Shulk...? Is that really you?"),
    S_SAY(CH_SHULK, 3, "Fiora! You're alive!"),
    S_SAY(CH_FIORA, 1, "I think so. I remember a bright flash, and cold metal, and your voice. Always your voice."),
    STILL_OUT(),
    S_SAY(CH_REYN, 1, "FIORA! Hah! You're okay! You're really okay!"),
    S_SAY(CH_FIORA, 0, "Reyn. You've gotten louder, if that's even possible."),
    S_SAY(CH_MELIA, 0, "I am Melia. Welcome back, Fiora. We have much to tell you."),
    S_SAY(CH_FIORA, 2, "Egil did this to me, didn't he? Then I will help you finish this. I owe him a long overdue conversation."),
    S_SFX(SFX_AFFINITY),
    S_CAPTION("FIORA JOINED THE PARTY", 90),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_m41_core[] = {
    S_MUSIC(MUS_CORE),
    STILL_IN(&still_core),
    S_SAY(CH_FIORA, 0, "The Mechonis Core. It's hard to believe it was built by people, not gods."),
    S_SAY(CH_REYN, 2, "It feels like walking around inside a stomach."),
    S_SAY(CH_SHULK, 2, "That hum. It's the same hum as the Monado. The Core and the Monado are one and the same."),
    S_SAY(CH_MELIA, 0, "Egil is somewhere beyond the circuits. Let us clear them out, one by one."),
    STILL_OUT(),
    S_END()
};

const Cmd sc_m43_duel[] = {
    S_MUSIC(MUS_TENSION),
    S_SAY(CH_EGIL, 0, "At last. I had begun to wonder if you would ever arrive."),
    S_SAY(CH_SHULK, 2, "Egil. It ends here."),
    S_SAY(CH_EGIL, 1, "Oh, Shulk. It began here. Do you think the Monado chose you by accident?"),
    S_SAY(CH_FIORA, 2, "Stop talking in riddles. What did you do to me?"),
    S_SAY(CH_EGIL, 0, "I did nothing. I merely opened a door. Zanza will explain, once you have proven yourselves."),
    S_FLASH(24),
    S_SAY(CH_EGIL, 2, "But first, prove yourselves to me!"),
    S_MUSIC(MUS_BOSS),
    BOSS(17),
    S_MUSIC(MUS_SAD),
    S_SAY(CH_EGIL, 3, "Impossible. Zanza promised me..."),
    S_SAY(CH_EGIL, 2, "Take the Monado, boy. Go to the Memory Space and learn what it truly is."),
    S_SAY(CH_SHULK, 2, "Egil..."),
    S_FLASH(30),
    S_SAY(CH_REYN, 3, "He's gone. Just like that."),
    S_SAY(CH_MELIA, 2, "He gave us the way, though. Look: the Core's inner door."),
    S_END()
};

const Cmd sc_m44_memory[] = {
    S_MUSIC(MUS_VISION),
    S_FLASH(20),
    STILL_IN(&still_memory),
    S_SAY(CH_SHULK, 3, "Where are we? The sky is... white."),
    S_SAY(CH_MELIA, 3, "I cannot feel the ether. I cannot feel anything."),
    S_SAY(CH_FIORA, 3, "Shulk, my hands. They are glowing."),
    S_SAY(CH_REYN, 3, "Everybody's glowing! Is this some kind of heaven?"),
    S_SAY(CH_SHULK, 2, "No. These are memories. Memories of the people who lived before the titans."),
    S_SAY(CH_SHULK, 0, "They were fighting the same fight. And they lost, every time, because they stood alone."),
    S_SAY(CH_FIORA, 0, "We won't lose. We are not alone."),
    STILL_OUT(),
    S_END()
};

const Cmd sc_m46_zanza[] = {
    S_MUSIC(MUS_FACED_BOSS),
    STILL_IN(&still_zanza),
    S_SAY(CH_ZANZA, 0, "Little spark. You stand before the god of this world and dare to hope?"),
    S_SAY(CH_SHULK, 2, "You are Zanza. The one who has been hiding behind the Mechon all this time."),
    S_SAY(CH_ZANZA, 1, "Hiding? I am the world. When I wish, the Bionis rises. When I wish, it falls."),
    S_SAY(CH_REYN, 2, "Pompous, isn't he?"),
    S_SAY(CH_ZANZA, 2, "Silence, human. Your lives are a flicker, and your light is fleeting."),
    S_SAY(CH_MELIA, 2, "Our light is not fleeting. It is shared. That is what you never understood."),
    S_SAY(CH_FIORA, 2, "You took everything from us. We are taking it back."),
    S_SAY(CH_SHULK, 2, "Everyone. Lend me your strength. We are going to change this future together."),
    S_SFX(SFX_MONADO), S_FLASH(30),
    STILL_OUT(),
    S_MUSIC(MUS_FINAL),
    BOSS(18),
    S_MUSIC(MUS_ENDING),
    STILL_IN(&still_final),
    S_SAY(CH_ZANZA, 3, "A mortal... a mere... mortal... How?"),
    S_SAY(CH_SHULK, 2, "You were never the only one who could choose a future. You just stopped believing anyone else could."),
    S_SFX(SFX_FLASH), S_FLASH(40),
    STILL_OUT(),
    S_END()
};

const Cmd sc_m47_epilogue[] = {
    S_MUSIC(MUS_ENDING),
    S_FADEOUTW(24),
    S_CAPTION("SOME TIME LATER...", 120),
    S_STILL(&still_sunrise),
    S_FADEINW(24),
    S_SAY(CH_SHULK, 0, "The Bionis still stands. And so does the Mechonis. Neither of them is a god, just the cradle of everything we know."),
    S_SAY(CH_REYN, 1, "And Colony 9's rebuilt! Better than before! Bigger market, too."),
    S_SAY(CH_FIORA, 1, "You're only saying that because of the food."),
    S_SAY(CH_MELIA, 1, "Alcamoth is mending, too. My brother has even asked me to bring Homs delegates to the city."),
    S_SAY(CH_SHULK, 0, "Dunban was right. Someone had to finish it. Together."),
    S_SAY(CH_FIORA, 0, "And we did. All of us."),
    S_FADEOUTW(24),
    S_STILL(&still_epilogue),
    S_FADEINW(24),
    S_CAPTION("XENOBLADE GBA", 120),
    S_CAPTION("THANK YOU FOR PLAYING", 160),
    S_FADEOUTW(24),
    S_STILLOFF(),
    S_FADEINW(24),
    BACKMUSIC(),
    S_END()
};
