/* Heart-to-Hearts: quiet two-person scenes that play when the party reaches a landmark.  Each one ends with an
 * affinity chime; the dialogue is the reward. */
#include "story_scenes.h"

#define H2H_OPEN() S_MFADE(30), S_WAIT(30), S_CAPTION("HEART-TO-HEART", 70), S_MUSIC(MUS_NIGHT), STILL_IN(&still_h2h)
#define H2H_CLOSE() S_SFX(SFX_AFFINITY), STILL_OUT(), S_MFADE(20), S_WAIT(24), BACKMUSIC(), S_END()

/* Shulk and Reyn, Frontier Village */
const Cmd sc_h01[] = {
    H2H_OPEN(),
    S_SAY(CH_REYN, 2, "Hey, Shulk. You haven't talked much since Gaur Plain."),
    S_SAY(CH_SHULK, 2, "I keep seeing it. The Faced Mechon, Fiora falling. Every time I close my eyes."),
    S_SAY(CH_REYN, 0, "Yeah. Me too. I keep thinking I should've been faster. Should've been there."),
    S_SAY(CH_SHULK, 3, "Reyn, you were holding the line at the gate. You saved dozens of people."),
    S_SAY(CH_REYN, 2, "Didn't save her, though."),
    S_SAY(CH_SHULK, 0, "No. But we can still save the next person. Isn't that what she'd tell us?"),
    S_SAY(CH_REYN, 1, "...She'd tell us to stop moping and go beat something up."),
    S_SAY(CH_SHULK, 1, "That sounds exactly like Fiora."),
    S_SAY(CH_REYN, 1, "Together, then. Whatever's out there, we're both going to see it through."),
    H2H_CLOSE()
};

/* Shulk and Melia, Makna Forest */
const Cmd sc_h02[] = {
    H2H_OPEN(),
    S_SAY(CH_MELIA, 0, "You look at the forest the way my people look at the sky. As if it were a promise."),
    S_SAY(CH_SHULK, 0, "I grew up in a colony. Walls, mostly. The Bionis was a story I'd never seen."),
    S_SAY(CH_MELIA, 2, "And I grew up in a city of gold. Walls too, in their way. I thought Homs were barbarians."),
    S_SAY(CH_SHULK, 1, "And now?"),
    S_SAY(CH_MELIA, 1, "Now I think Homs are loud barbarians who sometimes save forests. It is an improvement."),
    S_SAY(CH_SHULK, 1, "I'll take it."),
    S_SAY(CH_MELIA, 0, "Shulk. When this is over. Whatever happens in Alcamoth. Thank you for listening."),
    H2H_CLOSE()
};

/* Reyn and Melia, Satorl Marsh */
const Cmd sc_h03[] = {
    H2H_OPEN(),
    S_SAY(CH_REYN, 0, "Princess! Quick question. Do the High Entia eat?"),
    S_SAY(CH_MELIA, 2, "Of course we eat. What kind of question is that?"),
    S_SAY(CH_REYN, 1, "What do you eat? Is it fancy? Is it tiny and fancy?"),
    S_SAY(CH_MELIA, 2, "Roasted sky fruit. Glazed ether leaf. Honey cakes on feast days."),
    S_SAY(CH_REYN, 3, "Honey cakes?!"),
    S_SAY(CH_MELIA, 1, "I suppose I could arrange for some, if you promise to stop shouting every time you are hungry."),
    S_SAY(CH_REYN, 1, "Deal! ...Can I shout a little?"),
    S_SAY(CH_MELIA, 0, "No."),
    H2H_CLOSE()
};

/* Shulk and Melia, Alcamoth */
const Cmd sc_h04[] = {
    H2H_OPEN(),
    S_SAY(CH_MELIA, 2, "That was my brother's voice. And yet it was not."),
    S_SAY(CH_SHULK, 2, "He was scared. Scared people say hard things."),
    S_SAY(CH_MELIA, 3, "He is the Emperor. He should be braver than the rest."),
    S_SAY(CH_SHULK, 0, "Being brave isn't never being afraid. It's doing the right thing anyway. You taught me that."),
    S_SAY(CH_MELIA, 3, "I taught you? When?"),
    S_SAY(CH_SHULK, 1, "Every time you stood in front of Telethia to protect us. Not that you needed to."),
    S_SAY(CH_MELIA, 1, "Hmph. That is the most diplomatic insult I have ever received."),
    H2H_CLOSE()
};

/* Reyn and Dunban, Fallen Arm */
const Cmd sc_h05[] = {
    H2H_OPEN(),
    S_SAY(CH_REYN, 0, "Dunban. How did you do it? Hold the line against hundreds, with one arm?"),
    S_SAY(CH_DUNBAN, 0, "I did not hold alone. Mumkhar fought beside me, and Fiora's father too. The Monado did the rest."),
    S_SAY(CH_REYN, 2, "That's not what the stories say."),
    S_SAY(CH_DUNBAN, 1, "Stories like heroes. Heroes are simpler to remember than friends."),
    S_SAY(CH_REYN, 0, "Then I'll remember the friend."),
    S_SAY(CH_DUNBAN, 1, "...Do that. And keep swinging that hammer, big man. Shulk needs a wall."),
    S_SAY(CH_REYN, 1, "A wall! I like that. Yeah, I'm the wall."),
    H2H_CLOSE()
};

/* Shulk and Fiora, Prison Island */
const Cmd sc_h06[] = {
    H2H_OPEN(),
    S_SAY(CH_FIORA, 0, "Everything looks so strange. As if I am seeing the world through someone else's eyes."),
    S_SAY(CH_SHULK, 2, "Does it hurt? The... change?"),
    S_SAY(CH_FIORA, 2, "Not anymore. Only the memories. Metal, and cold, and so many voices."),
    S_SAY(CH_SHULK, 3, "I'm so sorry I wasn't there."),
    S_SAY(CH_FIORA, 1, "You are here now. And you came all this way. That is the part I will remember."),
    S_SAY(CH_SHULK, 1, "I heard you. In the Mechon. I heard you say my name."),
    S_SAY(CH_FIORA, 1, "I know. I felt you hear me."),
    H2H_CLOSE()
};

/* Fiora and Melia, Mechonis Core */
const Cmd sc_h07[] = {
    H2H_OPEN(),
    S_SAY(CH_MELIA, 0, "Fiora. May I ask you something? How do you stay so calm?"),
    S_SAY(CH_FIORA, 0, "Calm? I am terrified. I just try not to let it stop me."),
    S_SAY(CH_MELIA, 2, "Shulk looks at you the way I wish someone had looked at me, once."),
    S_SAY(CH_FIORA, 1, "Melia. He looks at you like that too, you know. Just differently."),
    S_SAY(CH_MELIA, 3, "I... do not know what to say to that."),
    S_SAY(CH_FIORA, 1, "Then say nothing. Friends do not have to."),
    S_SAY(CH_MELIA, 1, "...Friends. Yes. I think I would like that very much."),
    H2H_CLOSE()
};
