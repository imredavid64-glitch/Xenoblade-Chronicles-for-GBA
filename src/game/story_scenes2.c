/* Additional cutscenes: Tess/Pip recruitment + 6 new Heart-to-Hearts (13+ total). */
#include "story_scenes.h"
#include "party.h"

/* ---- Tess Recruitment (Colony 6, Act I area) ----------------------------------- */
const Cmd sc_tess_recruit[] = {
    S_MUSIC(MUS_QUIET),
    S_SAY(CH_SHULK, 0, "This place... it's being rebuilt. Who's doing all this work?"),
    S_SAY(CH_REYN, 0, "Look at that! Someone's actually fixing up the old colony!"),
    S_SFX(SFX_STEP), S_WAIT(15),
    S_SAY(CH_TESS, 0, "You're blocking the supply route. Move along unless you're here to help."),
    S_SAY(CH_SHULK, 2, "We're not here to cause trouble. We're looking for answers about the Mechon."),
    S_SAY(CH_TESS, 2, "Answers... everyone wants answers. Nobody wants to do the work to earn them."),
    S_SAY(CH_REYN, 1, "Work? We've fought our way through Tephra Cave, the Leg, Gaur Plain..."),
    S_SAY(CH_TESS, 1, "Fighting's easy. Building takes patience. Something you loud types lack."),
    S_SAY(CH_DUNBAN, 0, "You speak from experience. Who are you?"),
    S_SAY(CH_TESS, 0, "Tess. I was a machinist in Colony 6 before the attack. Now I'm just... keeping it standing."),
    S_SAY(CH_SHULK, 2, "Colony 6 fell. We heard the stories. You stayed?"),
    S_SAY(CH_TESS, 3, "Someone had to. The refugees need shelter. The rubble needs clearing."),
    S_SAY(CH_TESS, 2, "And I'm not doing it alone. There's a boy, Pip. He finds things in the ruins."),
    S_SAY(CH_REYN, 0, "A kid? Out here?"),
    S_SAY(CH_TESS, 1, "He's resourceful. More than most adults. ...He's also currently stuck in a ventilation shaft."),
    S_SAY(CH_SHULK, 0, "Then let's help."),
    S_SAY(CH_TESS, 2, "...Fine. The shaft's near the east rubble pile. But if you break anything, you're paying for it."),
    BACKMUSIC(),
    S_SFX(SFX_AFFINITY),
    S_CAPTION("TESS MET - SHE WILL JOIN AFTER COLONY 6 REBUILDS", 90),
    S_END()
};

/* ---- Pip Recruitment (Colony 6, after Tess) ----------------------------------- */
const Cmd sc_pip_recruit[] = {
    S_MUSIC(MUS_NIGHT),
    S_SAY(CH_REYN, 3, "Hey! Kid! You alive in there?!"),
    S_SFX(SFX_STEP), S_WAIT(10),
    S_SAY(CH_PIP, 0, "*cough* ...Who's there? Are you Mechon? ...No, Mechon don't yell that loud."),
    S_SAY(CH_SHULK, 0, "We're not Mechon. Tess sent us. She said you were stuck?"),
    S_SAY(CH_PIP, 2, "Tess? She's gonna kill me. I was just... looking for the ether converter."),
    S_SAY(CH_REYN, 1, "Ether converter? In a vent?"),
    S_SAY(CH_PIP, 1, "It fell in when the floor collapsed! I can fix the colony's power if I get it!"),
    S_SAY(CH_DUNBAN, 2, "A child who understands ether converters..."),
    S_SAY(CH_PIP, 3, "I'm not a child! I'm eleven! And I've kept this colony's lights on for six months!"),
    S_SAY(CH_SHULK, 1, "Six months... alone?"),
    S_SAY(CH_PIP, 2, "Not alone. Tess checks on me. The others... they don't come down here much."),
    S_SAY(CH_MELIA, 0, "Your knowledge of ether machinery is remarkable. The High Entia would value such skill."),
    S_SAY(CH_PIP, 1, "High Entia? Is that the sky city? I found a map fragment once... showed a city in the clouds."),
    S_SAY(CH_SHULK, 2, "Then you've seen more than you know. We could use someone who finds things."),
    S_SAY(CH_PIP, 3, "You... you'd take me with you? Away from here?"),
    S_SAY(CH_REYN, 1, "Sure! Party's getting crowded anyway. What's one more?"),
    S_SAY(CH_TESS, 0, "Pip. If you go... you come back. This colony still needs you."),
    S_SAY(CH_PIP, 0, "I'll come back. I promise. ...Can I keep the converter? I fixed it."),
    S_SAY(CH_SHULK, 1, "It's yours. Welcome to the team, Pip."),
    S_SFX(SFX_AFFINITY),
    S_CAPTION("PIP JOINED THE PARTY", 90),
    BACKMUSIC(),
    S_END()
};

/* ---- Heart-to-Heart: Shulk & Tess (Colony 6) ---------------------------------- */
const Cmd sc_h08[] = {
    S_MFADE(30), S_WAIT(30), S_CAPTION("HEART-TO-HEART", 70), S_MUSIC(MUS_NIGHT), STILL_IN(&still_h2h),
    S_SAY(CH_TESS, 2, "You carry that blade like it's a burden. Good."),
    S_SAY(CH_SHULK, 2, "Good? It's heavy. It shows me things I don't want to see."),
    S_SAY(CH_TESS, 0, "Heavy means it's real. Light things break. The Monado didn't break you yet."),
    S_SAY(CH_SHULK, 3, "It almost did. When Fiora fell... I wanted to stop. To go back."),
    S_SAY(CH_TESS, 2, "Going back doesn't fix what's broken. You build on top of it. Make it stronger."),
    S_SAY(CH_SHULK, 0, "Build on top of grief? That sounds like what you're doing with Colony 6."),
    S_SAY(CH_TESS, 1, "Exactly. Every brick I lay is a brick the Mechon didn't take. Pip understands that too."),
    S_SAY(CH_SHULK, 1, "He's remarkable. That converter he fixed..."),
    S_SAY(CH_TESS, 1, "He found the schematics in the wreckage. Taught himself. Kid's got more grit than the Defense Force."),
    S_SAY(CH_SHULK, 0, "Then we'll make sure he gets to use it. For more than just this colony."),
    S_SAY(CH_TESS, 0, "Don't make promises you can't keep, Shulk. Just... keep him safe."),
    S_SFX(SFX_AFFINITY), STILL_OUT(), S_MFADE(20), S_WAIT(24), BACKMUSIC(), S_END()
};

/* ---- Heart-to-Heart: Reyn & Pip (Colony 6) ------------------------------------ */
const Cmd sc_h09[] = {
    S_MFADE(30), S_WAIT(30), S_CAPTION("HEART-TO-HEART", 70), S_MUSIC(MUS_NIGHT), STILL_IN(&still_h2h),
    S_SAY(CH_REYN, 1, "So, Pip. Eleven years old, fixing ether converters, living in vents."),
    S_SAY(CH_PIP, 0, "Twelve in three months. And it's not a vent, it's a maintenance access corridor."),
    S_SAY(CH_REYN, 0, "Right, right. Twelve. When I was twelve, I was stealing Sylo fruit from the market."),
    S_SAY(CH_PIP, 2, "That sounds... inefficient. Sylo fruit rots in two days."),
    S_SAY(CH_REYN, 3, "It's not about efficiency! It's about the thrill! ...And the sugar."),
    S_SAY(CH_PIP, 1, "I prefer protein bars. Long shelf life. High calorie density."),
    S_SAY(CH_REYN, 2, "Kid, you need to live a little! Where's the fun in protein bars?"),
    S_SAY(CH_PIP, 3, "Fun is when the colony's generator doesn't explode. Fun is Tess smiling."),
    S_SAY(CH_REYN, 0, "...Tess smiles?"),
    S_SAY(CH_PIP, 1, "Sometimes. When the water purifier works. Or when I bring her coffee from the traders."),
    S_SAY(CH_REYN, 1, "Coffee. Right. That's... actually pretty cool. You take care of her."),
    S_SAY(CH_PIP, 0, "She takes care of me. We take care of each other. That's how it works."),
    S_SAY(CH_REYN, 1, "Yeah... that's how it works. Hey, Pip? You ever want a hammer lesson?"),
    S_SAY(CH_PIP, 1, "Only if you let me reinforce the handle. The vibration dampening on yours is terrible."),
    S_SAY(CH_REYN, 3, "MY HAMMER IS FINE!"),
    S_SFX(SFX_AFFINITY), STILL_OUT(), S_MFADE(20), S_WAIT(24), BACKMUSIC(), S_END()
};

/* ---- Heart-to-Heart: Melia & Tess (Colony 6) ---------------------------------- */
const Cmd sc_h10[] = {
    S_MFADE(30), S_WAIT(30), S_CAPTION("HEART-TO-HEART", 70), S_MUSIC(MUS_NIGHT), STILL_IN(&still_h2h),
    S_SAY(CH_MELIA, 0, "You rebuild with your hands. The High Entia would call that... menial."),
    S_SAY(CH_TESS, 2, "And the High Entia would sit in their city of gold while the world burns below."),
    S_SAY(CH_MELIA, 3, "We watch. We record. We preserve what matters."),
    S_SAY(CH_TESS, 0, "What matters is what's still standing. What matters is Pip having a roof that doesn't leak."),
    S_SAY(CH_MELIA, 2, "Preservation... reconstruction. Perhaps they are not so different."),
    S_SAY(CH_TESS, 1, "Your people fled the surface. My people were left on it. We both lost things."),
    S_SAY(CH_MELIA, 3, "I lost my mother to the Telethia. My brother... lost his way."),
    S_SAY(CH_TESS, 2, "I lost my workshop. My tools. My friends who didn't make it out of the colony."),
    S_SAY(CH_MELIA, 1, "And yet you stay. You build."),
    S_SAY(CH_TESS, 0, "Someone has to. The Bionis doesn't heal itself. Neither do we."),
    S_SAY(CH_MELIA, 0, "Then perhaps... we have more in common than I thought. Tess."),
    S_SAY(CH_TESS, 1, "Melia. ...Your ether arts. Could they help stabilize the colony's reactor?"),
    S_SAY(CH_MELIA, 1, "I believe they could. Shall we?"),
    S_SFX(SFX_AFFINITY), STILL_OUT(), S_MFADE(20), S_WAIT(24), BACKMUSIC(), S_END()
};

/* ---- Heart-to-Heart: Dunban & Pip (Colony 6) ---------------------------------- */
const Cmd sc_h11[] = {
    S_MFADE(30), S_WAIT(30), S_CAPTION("HEART-TO-HEART", 70), S_MUSIC(MUS_NIGHT), STILL_IN(&still_h2h),
    S_SAY(CH_DUNBAN, 0, "You remind me of someone. A boy who thought he could fix anything with his hands."),
    S_SAY(CH_PIP, 0, "I can fix anything with my hands. Given the right tools. And time."),
    S_SAY(CH_DUNBAN, 1, "Time. That's what the Monado took from me. My right arm... took years to accept."),
    S_SAY(CH_PIP, 2, "Your arm. The Monado did that? But you're the hero who wielded it."),
    S_SAY(CH_DUNBAN, 2, "Heroes pay prices. The Monado gave me power to protect. It took the arm I protected with."),
    S_SAY(CH_PIP, 3, "That's... a terrible trade."),
    S_SAY(CH_DUNBAN, 0, "Is it? Without that trade, Colony 9 would have fallen. Shulk would not be here."),
    S_SAY(CH_PIP, 1, "Shulk... he's the one with the Monado now. Does he know the price?"),
    S_SAY(CH_DUNBAN, 2, "He's learning. Every vision costs him something. But he keeps walking forward."),
    S_SAY(CH_PIP, 0, "Forward. That's the only direction that matters. Even in a vent, you only go forward."),
    S_SAY(CH_DUNBAN, 1, "Hmph. Wise words from a boy in a maintenance corridor."),
    S_SAY(CH_PIP, 1, "Access corridor. And thank you. For the compliment. ...And for not treating me like a kid."),
    S_SAY(CH_DUNBAN, 0, "You're not a kid, Pip. You're an engineer. Engineers don't need coddling. They need respect."),
    S_SFX(SFX_AFFINITY), STILL_OUT(), S_MFADE(20), S_WAIT(24), BACKMUSIC(), S_END()
};

/* ---- Heart-to-Heart: Fiora & Tess (Colony 6) ---------------------------------- */
const Cmd sc_h12[] = {
    S_MFADE(30), S_WAIT(30), S_CAPTION("HEART-TO-HEART", 70), S_MUSIC(MUS_NIGHT), STILL_IN(&still_h2h),
    S_SAY(CH_FIORA, 0, "You've been here since the attack. Alone, mostly. How?"),
    S_SAY(CH_TESS, 2, "You don't survive by asking 'how.' You survive by doing. One bolt at a time."),
    S_SAY(CH_FIORA, 2, "I was inside a Mechon. For months. I did what I was told. I didn't have choices."),
    S_SAY(CH_TESS, 0, "And now? Do you have choices?"),
    S_SAY(CH_FIORA, 3, "Now I have too many. Stay with Shulk? Go back to Colony 9? Help rebuild here?"),
    S_SAY(CH_TESS, 1, "Choices are a luxury. Make one. The rest will follow."),
    S_SAY(CH_FIORA, 2, "You make it sound simple."),
    S_SAY(CH_TESS, 0, "It is simple. Not easy. Simple."),
    S_SAY(CH_FIORA, 1, "You're a lot like Dunban. Blunt. Practical. ...Caring, underneath."),
    S_SAY(CH_TESS, 3, "Don't compare me to that idiot. He waved a sword around. I use a wrench."),
    S_SAY(CH_FIORA, 1, "A wrench can build. A sword only breaks. ...I think I like your tool better."),
    S_SAY(CH_TESS, 1, "Good. Because if you stay, there's a generator coupling that needs realigning."),
    S_SAY(CH_FIORA, 0, "Then hand me the wrench. Let's build something."),
    S_SFX(SFX_AFFINITY), STILL_OUT(), S_MFADE(20), S_WAIT(24), BACKMUSIC(), S_END()
};

/* ---- Heart-to-Heart: Shulk & Pip (Colony 6) ----------------------------------- */
const Cmd sc_h13[] = {
    S_MFADE(30), S_WAIT(30), S_CAPTION("HEART-TO-HEART", 70), S_MUSIC(MUS_NIGHT), STILL_IN(&still_h2h),
    S_SAY(CH_SHULK, 0, "The ether converter you fixed... the schematics were in Ancient. How did you read them?"),
    S_SAY(CH_PIP, 1, "Pattern recognition. The symbols repeat. Voltage, current, resistance... it's math. Math doesn't change."),
    S_SAY(CH_SHULK, 2, "The Monado's symbols... they're math too. Equations I can't solve yet."),
    S_SAY(CH_PIP, 0, "Everything's solvable. You just need enough variables. The Monado... it's a calculator, right?"),
    S_SAY(CH_SHULK, 3, "A calculator that sees the future. That shows me people dying."),
    S_SAY(CH_PIP, 2, "Then change the variables. If the equation says 'Fiora falls,' change the input. Move her. Warn her."),
    S_SAY(CH_SHULK, 2, "It's not that simple. The visions... they're fragments. I don't see the whole equation."),
    S_SAY(CH_PIP, 1, "Then gather more data. Every vision is a data point. You're the only one who gets them."),
    S_SAY(CH_SHULK, 0, "Data points... I never thought of it that way."),
    S_SAY(CH_PIP, 0, "Scientists don't guess. They measure. You're measuring the future. That's incredible."),
    S_SAY(CH_SHULK, 1, "Incredible. And terrifying."),
    S_SAY(CH_PIP, 1, "Fear just means the stakes are high. High stakes mean the answer matters."),
    S_SAY(CH_SHULK, 0, "...You're going to be a brilliant researcher someday, Pip."),
    S_SAY(CH_PIP, 1, "I already am. Now, about that Monado shielding frequency... I have a theory."),
    S_SFX(SFX_AFFINITY), STILL_OUT(), S_MFADE(20), S_WAIT(24), BACKMUSIC(), S_END()
};
