/* Act IV - Eryth Sea, Alcamoth, Fallen Arm, Mechon Field: the fall of Alcamoth and the way to Mechonis. */
#include "story_scenes.h"

const Cmd sc_m24_sea[] = {
    S_MUSIC(MUS_ERYTH),
    STILL_IN(&still_eryth),
    S_SAY(CH_REYN, 3, "Hold on. That's not a lake. That's an ocean!"),
    S_SAY(CH_MELIA, 0, "The Eryth Sea. It runs along the Bionis' shoulder, all the way to Alcamoth's roots."),
    S_SAY(CH_SHULK, 0, "It's beautiful. Fiora would have loved to see this."),
    S_SAY(CH_DUNBAN, 0, "Then see it for her. Seeing it is part of what we are fighting for."),
    S_SAY(CH_REYN, 1, "Cheesy, but yeah. I second that."),
    STILL_OUT(),
    S_SAY(CH_MELIA, 2, "The reef path to Alcamoth is guarded by sea creatures and the occasional Mechon scout. Let us cut a way through."),
    S_END()
};

const Cmd sc_m26_alcamoth[] = {
    S_MUSIC(MUS_ALCAMOTH),
    STILL_IN(&still_alcamoth),
    S_SAY(CH_REYN, 3, "A city made of gold!"),
    S_SAY(CH_MELIA, 0, "Alcamoth, capital of the High Entia. My home."),
    S_SAY(CH_SHULK, 0, "I have seen it in my visions, but never like this. The towers almost sing."),
    STILL_OUT(),
    S_SAY(CH_REYN, 2, "Why is everyone staring at us?"),
    S_SAY(CH_MELIA, 2, "Because you are Homs. The High Entia have not welcomed Homs to Alcamoth in a very long time."),
    S_SAY(CH_DUNBAN, 2, "Keep your weapons sheathed. I would rather be called rude than start a war."),
    S_SAY(CH_MELIA, 0, "Come. My brother will see us in the Audience Hall. I would rather get this over with."),
    S_END()
};

const Cmd sc_m27_audience[] = {
    STILL_IN(&still_entia),
    S_MUSIC(MUS_TENSION),
    SAYK(0, "Melia. You return after a year, with three Homs in tow. Do you wish to explain?"),
    S_SAY(CH_MELIA, 2, "Brother, I bring the Monado's bearer. Shulk of Colony 9. He is the one from the prophecy."),
    SAYK(0, "The Monado. A child's tale. We have a thousand Mechon scouts and no time for fairy stories."),
    S_SAY(CH_SHULK, 2, "Your Majesty, I have seen your city burning. I saw it with the Monado. Please, listen."),
    SAYK(1, "Burning? You speak treason in my hall, boy."),
    S_SAY(CH_DUNBAN, 2, "He speaks truth. I wielded the Monado before him. It has never shown me a false future."),
    SAYK(0, "Dunban of Colony 9. The Hero. ...And yet, still a Homs. Guards, escort them out."),
    S_SAY(CH_MELIA, 3, "Brother, listen to me! Mechon are in Alcamoth's own streets! I have seen them from the roofs!"),
    S_SFX(SFX_ALARM), S_SHAKE(5, 40), S_WAIT(30),
    SAYK(1, "...That sound. The outer wall?"),
    S_SAY(CH_REYN, 3, "Told you!"),
    STILL_OUT(),
    S_END()
};

const Cmd sc_m28_metalface[] = {
    S_MUSIC(MUS_TENSION),
    S_PALALT(1),
    S_SFX(SFX_EXPLODE), S_SHAKE(6, 50), S_WAIT(40),
    STILL_IN(&still_fall),
    S_SAY(CH_MELIA, 3, "The Mechon! They are everywhere, and the towers are falling!"),
    S_SAY(CH_REYN, 3, "Where do they keep coming from?!"),
    STILL_OUT(),
    SAYM(0, "Hello, Dunban. Still alive? How terribly inconvenient."),
    S_SAY(CH_DUNBAN, 3, "That voice. ...Mumkhar?"),
    SAYM(1, "Mumkhar died years ago. I am Metal Face now, and the Mechon answer to me."),
    S_SAY(CH_DUNBAN, 2, "You were my friend. You fought beside me, and you stabbed me in the back for the Mechon."),
    SAYM(0, "I stabbed you in the arm. Do not exaggerate. I tried to kill you properly."),
    S_SAY(CH_SHULK, 2, "He is the one who sent the Faced Mechon at Colony 9. He killed Fiora."),
    S_SAY(CH_SHULK, 3, "I will not let you take anyone else."),
    SAYM(1, "Pretty words from a child holding a stolen toy. Come, then. Let us see if the Monado can pierce my plate."),
    BOSS(16),
    S_PALALT(0),
    S_MUSIC(MUS_SAD),
    SAYM(0, "Hmph. I did not expect the boy to last. Remember this, Dunban. The Mechon will still be waiting at the end."),
    S_FLASH(24),
    S_SAY(CH_DUNBAN, 2, "He retreated. The coward always did know when to run."),
    S_SAY(CH_MELIA, 3, "Alcamoth... my home. My people..."),
    S_SAY(CH_SHULK, 2, "We saved some of them, Melia. Look. The Emperor is alive."),
    S_SAY(CH_MELIA, 2, "Yes. And he will blame us. ...Perhaps he is right to."),
    S_CAPTION("THE FALL OF ALCAMOTH", 90),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_m29_arm[] = {
    S_MUSIC(MUS_MECHONIS),
    STILL_IN(&still_arm),
    S_SAY(CH_REYN, 3, "Is that... the Mechonis' arm?"),
    S_SAY(CH_MELIA, 0, "The Fallen Arm. It was severed at the moment the two titans clashed, ages ago."),
    S_SAY(CH_SHULK, 3, "The Mechonis fought the Bionis? Then the Monado, the Mechon... everything started here."),
    S_SAY(CH_DUNBAN, 2, "Quiet. Listen. Machinery. The arm is still breathing."),
    STILL_OUT(),
    S_SAY(CH_REYN, 2, "Great. A haunted robot arm. I love my life."),
    S_END()
};

const Cmd sc_m31_face[] = {
    S_MUSIC(MUS_TENSION),
    S_SFX(SFX_ALARM), S_SHAKE(3, 30), S_WAIT(30),
    S_SAY(CH_DUNBAN, 2, "Faced Mechon. Hold the line."),
    S_SAY(CH_SHULK, 3, "Wait. It is not attacking. It's... looking at me."),
    S_SAY(CH_SHULK, 3, "That voice. That's impossible. 'Shulk...'"),
    S_SAY(CH_REYN, 3, "Did that thing just say your name?!"),
    S_SAY(CH_SHULK, 2, "I heard it. I heard Fiora."),
    S_SAY(CH_MELIA, 2, "Shulk, you are mistaken. The Mechon mimic voices. It is a trap!"),
    BOSS(2),
    S_MUSIC(MUS_SAD),
    S_SAY(CH_SHULK, 3, "It fled. It didn't want to fight, I could feel it. It sounded like her."),
    S_SAY(CH_DUNBAN, 0, "Then we follow, and we find out. Whatever is wearing her voice, we will make it explain."),
    S_SAY(CH_REYN, 2, "Not alone, Shulk. We're with you on this one."),
    BACKMUSIC(),
    S_END()
};

const Cmd sc_m32_field[] = {
    S_MUSIC(MUS_MECHONIS),
    STILL_IN(&still_mechonis),
    S_SAY(CH_MELIA, 3, "I have never seen it this close. The Mechonis. It's so enormous."),
    S_SAY(CH_REYN, 3, "It's staring right at us!"),
    S_SAY(CH_SHULK, 2, "That's where the Mechon come from. And somewhere inside, whoever commands them."),
    S_SAY(CH_DUNBAN, 2, "Galahad Fortress guards the way in. We must pass through it."),
    STILL_OUT(),
    S_SAY(CH_REYN, 0, "Then let's break every Mechon in the way."),
    S_END()
};

const Cmd sc_m34_gate[] = {
    S_MUSIC(MUS_TENSION),
    S_SFX(SFX_ALARM),
    S_SAY(CH_SHULK, 3, "The gate! It's guarded by a Mechon M82!"),
    S_SAY(CH_REYN, 2, "Get ready."),
    BOSS(12),
    S_MUSIC(MUS_QUIET),
    S_SAY(CH_SHULK, 0, "The gate's open. Galahad Fortress is just beyond it."),
    S_SAY(CH_DICKSON, 0, "Well done, all of you. I couldn't have cracked that gate myself."),
    S_SAY(CH_REYN, 3, "Dickson?! What are you doing out here?"),
    S_SAY(CH_DICKSON, 1, "The Defense Force followed your trail, Shulk. I came to see you through."),
    S_SAY(CH_DUNBAN, 2, "...You came a long way for a man who hates the field."),
    S_SAY(CH_DICKSON, 0, "A commander goes where he is needed. Now, Galahad is just through the gate. Shall we?"),
    S_SAY(CH_MELIA, 2, "Something about him unsettles me. I cannot say what."),
    S_CAPTION("END OF ACT IV", 90),
    BACKMUSIC(),
    S_END()
};
